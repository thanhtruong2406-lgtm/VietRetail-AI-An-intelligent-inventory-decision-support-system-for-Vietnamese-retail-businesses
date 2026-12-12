"""VietRetail synthetic UI server. No M5 data, training or production inference."""
from __future__ import annotations
import json
import logging
import math
import os
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from jsonschema import Draft202012Validator, FormatChecker
from pydantic import BaseModel, ConfigDict, StringConstraints

PREFIX = '/api/v1'
START = date(2016, 3, 28)
END = START + timedelta(days=27)
META = dict(data_mode='mock', research_release='vietretail_research_v1_20261202',
            origin=1885, horizon=28, start_date=START.isoformat(), end_date=END.isoformat())
MODELS = (('Mean28', 'mean28'), ('LightGBM_B_Price', 'lightgbm'))
PARAMS = {'Base': (7, 2, 5), 'Lead_0': (0, 2, 5), 'Lead_14': (14, 2, 5),
          'Safety_0': (7, 0, 5), 'Safety_4': (7, 4, 5), 'Penalty_2': (7, 2, 2), 'Penalty_10': (7, 2, 10)}
Scenario = Literal['Base','Lead_0','Lead_14','Safety_0','Safety_4','Penalty_2','Penalty_10']
Id = Annotated[str, StringConstraints(min_length=1, strict=True)]
SPEC = json.loads((Path(__file__).resolve().parent.parent / 'docs' / 'openapi.json').read_text(encoding='utf-8'))
FEATURES = tuple(SPEC['components']['schemas']['Contribution']['properties']['feature']['enum'])
# Same item may appear at two stores: a SKU is the composite key, not item_id alone.
CATALOG = {'DEMO_STORE_1': ('DEMO_SKU_1','DEMO_SKU_2'),
           'DEMO_STORE_2': ('DEMO_SKU_1','DEMO_SKU_3')}
PAIRS = tuple((s,i) for s,items in CATALOG.items() for i in items)

class SimRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    store_id: Id
    item_id: Id
    scenario_id: Scenario = 'Base'


def error(code, message, status=404):
    raise HTTPException(status_code=status, detail={'code': code, 'message': message})


def error_response(status, code, message):
    return JSONResponse(status_code=status, content={'detail': {'code':code, 'message':message}})


def check_id(value):
    if value is not None and not value.strip():
        error('VALIDATION_ERROR','ID không được rỗng hoặc chỉ có khoảng trắng.',422)


def check_store(store):
    check_id(store)
    if store not in CATALOG:
        error('STORE_NOT_FOUND','Không tìm thấy cửa hàng.')


def check_pair(store, item):
    check_id(item)
    check_store(store)
    if item not in CATALOG[store]:
        error('SKU_NOT_FOUND','Không tìm thấy SKU tại cửa hàng.')


def scenario_params(scenario):
    lead, safety, penalty = PARAMS[scenario]
    return dict(scenario_id=scenario, lead_time=lead, safety_days=safety,
                holding_cost=0.1, shortage_cost=penalty)


def history(store,item):
    # Synthetic 56 days (d1830–d1885); no holdout used for Mean28.
    k = PAIRS.index((store,item))
    if k == 0: return [2]*56
    if k == 1: return [0]*56
    if k == 2: return [10]*56
    return [1 + j%3 for j in range(56)]


def raw_prediction(store,item,j):
    k=PAIRS.index((store,item))
    if k==0: return 1.5+j%2
    if k==1: return -0.5 if j%2==0 else 0.25
    if k==2: return 14.0+j%3
    return 0.5+(j%5)*0.5


def forecast_points(store,item,profile='normal'):
    check_pair(store,item)
    k=PAIRS.index((store,item))
    mean=math.fsum(history(store,item)[-28:])/28
    pts=[]
    for j in range(28):
        actual = j%4 if k==0 else 0 if k==1 else (10+(j*3)%12) if k==2 else j%5
        if profile=='edge' and k==3 and j==4: actual=None
        pts.append(dict(date=(START+timedelta(days=j)).isoformat(),day_number=1886+j,
                        actual_sales=actual, mean28=mean, lightgbm=max(0.0,raw_prediction(store,item,j))))
    return pts


def require_actual(points):
    if any(p['actual_sales'] is None for p in points):
        error('DATA_UNAVAILABLE','Thiếu doanh số quan sát; không thể đánh giá hoặc mô phỏng.')


def calculate_metrics(points):
    require_actual(points)
    actual=[p['actual_sales'] for p in points]
    total=math.fsum(actual)
    result=[]
    for model,field in MODELS:
        errors=[p[field]-p['actual_sales'] for p in points]
        ae=math.fsum(abs(e) for e in errors)
        result.append(dict(model=model,mae=ae/len(errors),rmse=math.sqrt(math.fsum(e*e for e in errors)/len(errors)),
                           wape_pct=100*ae/total if total else None,bias=math.fsum(errors)/len(errors)))
    return result


def local_values(store,item,j):
    # Fabricated input/contribution pairs, not SHAP computed by an AI model.
    d=START+timedelta(days=j)
    h=history(store,item)
    lag=lambda n: h[56+j-n] if 0<=56+j-n<56 else None
    # Index of d1886+j relative to first history day is 56+j.
    past=h[:29+j] # through d_(1886+j-28), inclusive
    mean7=math.fsum(past[-7:])/7
    mean28=math.fsum(past[-28:])/28
    std=math.sqrt(math.fsum((v-mean28)**2 for v in past[-28:])/27)
    missing=(j%4==0)
    inputs=dict(lag_28=lag(28),lag_35=lag(35),lag_56=lag(56),rolling_mean_7=mean7,
                rolling_mean_28=mean28,rolling_std_28=std,day_of_week=d.weekday(),month=d.month,
                is_weekend=int(d.weekday()>=5),event_flag_1=0,event_flag_2=0,snap=0,
                item_id=item,dept_id='DEMO_DEPT',cat_id='DEMO_CATEGORY',store_id=store,state_id='DEMO_STATE',
                price_lag_28=2.5,price_lag_56=None if missing else 2.0,
                price_change_28_56=None if missing else 0.25,price_lag_28_missing=0,price_lag_56_missing=int(missing))
    base=1.0
    raw=raw_prediction(store,item,j)
    contributions={f:0.0 for f in FEATURES}
    contributions['lag_28']=-0.2
    contributions['day_of_week']=0.1 if j%2 else -0.1
    contributions['rolling_mean_28']=raw-base-math.fsum(contributions.values())
    rows=[dict(feature=f,input_value=inputs[f],shap_value=contributions[f]) for f in FEATURES]
    rows.sort(key=lambda x:(-abs(x['shap_value']),x['feature']))
    return dict(model='LightGBM_B_Price',store_id=store,item_id=item,date=d.isoformat(),base_value=base,
                raw_prediction=raw,prediction=max(0.0,raw),contributions=rows)


def global_values(profile):
    # Compute a consistent global fixture from the first 7 days of each mock series.
    cases=[local_values(s,i,j) for s,i in PAIRS for j in range(7)
           if not (profile=='edge' and (s,i)==PAIRS[-1] and j==4)]
    by_feature={f:[] for f in FEATURES}
    for case in cases:
        for c in case['contributions']: by_feature[c['feature']].append(c['shap_value'])
    features=[dict(feature=f,mean_abs_shap=math.fsum(abs(x) for x in a)/len(a),
                   mean_signed_shap=math.fsum(a)/len(a)) for f,a in by_feature.items()]
    features.sort(key=lambda x:(-x['mean_abs_shap'],x['feature']))
    return dict(model='LightGBM_B_Price',scope='all',sample_size=len(cases),features=features)


def simulate_one(model,forecast,actual,initial,params):
    # Contract 4.5: lost sales during lead time are NOT backordered.
    f=[max(0,v) for v in forecast]
    L=params['lead_time']
    safety=params['safety_days']*math.fsum(f)/28
    expected=max(initial-math.fsum(f[:L]),0)
    order=math.ceil(max(math.fsum(f[L:])+safety-expected,0))
    inv=initial
    fulfilled=unmet=days=0
    stocks=[]
    for j,a in enumerate(actual):
        if j==L: inv+=order
        served=min(inv,a)
        missing=a-served
        fulfilled+=served; unmet+=missing; inv-=served
        days+=int(missing>0); stocks.append(inv)
    holding=math.fsum(stocks)*params['holding_cost']
    shortage=unmet*params['shortage_cost']
    demand=math.fsum(actual)
    return dict(model=model,initial_inventory=initial,order_qty=order,demand_proxy=demand,fulfilled=fulfilled,
                unmet=unmet,end_stock=inv,stockout_days=days,fill_rate_pct=100*fulfilled/demand if demand else None,
                holding_cost_total=holding,shortage_cost_total=shortage,total_cost=holding+shortage)


def create_app(profile=None):
    profile=profile or os.environ.get('VIETRETAIL_MOCK_PROFILE','normal')
    if profile not in ('normal','edge','offline'): raise ValueError('Unknown mock profile: '+profile)
    app=FastAPI(title='VietRetail AI — MOCK ONLY',version='1.1.0',debug=False)
    app.state.profile=profile
    app.state.ready=profile!='offline'
    # Use the approved OpenAPI document verbatim. Runtime responses are validated
    # against this same schema, and tests independently inspect route declarations.
    native_openapi=app.openapi
    app.state.native_openapi=native_openapi
    app.openapi=lambda: SPEC

    def respond(schema, payload, meta=True):
        data={**META,**payload} if meta else payload
        Draft202012Validator({'$ref':f'#/components/schemas/{schema}','components':SPEC['components']},
                             format_checker=FormatChecker()).validate(data)
        return data

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request, exc):
        return error_response(422,'VALIDATION_ERROR','Tham số yêu cầu không hợp lệ.')

    @app.exception_handler(HTTPException)
    async def business_handler(request, exc):
        if isinstance(exc.detail,dict) and 'code' in exc.detail:
            return JSONResponse(status_code=exc.status_code,content={'detail':exc.detail})
        return JSONResponse(status_code=exc.status_code,content={'detail':exc.detail})

    @app.middleware('http')
    async def guard(request:Request,call_next):
        try:
            if request.url.path.startswith(PREFIX+'/') and request.method in ('GET','POST') and not app.state.ready:
                return error_response(503,'SERVICE_UNAVAILABLE','Mock API chưa sẵn sàng (chế độ kiểm thử).')
            return await call_next(request)
        except Exception:
            logging.getLogger(__name__).exception('Mock request failed')
            return error_response(500,'INTERNAL_ERROR','Lỗi xử lý nội bộ.')

    @app.get(PREFIX+'/health')
    def health(): return respond('Health',dict(status='ok',data_mode='mock',contract_version='1.1.0'),False)

    @app.get(PREFIX+'/overview')
    def overview():
        return respond('Overview',dict(dataset='SYNTHETIC_UI_FIXTURE',series_count=len(PAIRS),store_count=len(CATALOG),
                                       product_count=len({i for _,i in PAIRS})))

    @app.get(PREFIX+'/stores')
    def stores(): return respond('StoresResponse',dict(stores=[dict(store_id=s) for s in sorted(CATALOG)]))

    @app.get(PREFIX+'/products')
    def products(store_id:Annotated[str,Query(min_length=1)]):
        check_store(store_id)
        return respond('ProductsResponse',dict(products=[dict(store_id=store_id,item_id=i,cat_id='DEMO_CATEGORY',dept_id='DEMO_DEPT') for i in sorted(CATALOG[store_id])]))

    @app.get(PREFIX+'/forecast')
    def forecast(store_id:Annotated[str,Query(min_length=1)],item_id:Annotated[str,Query(min_length=1)]):
        return respond('Forecast',dict(store_id=store_id,item_id=item_id,points=forecast_points(store_id,item_id,profile)))

    @app.get(PREFIX+'/models/comparison')
    def comparison(store_id:Annotated[str|None,Query(min_length=1)]=None,item_id:Annotated[str|None,Query(min_length=1)]=None):
        check_id(store_id); check_id(item_id)
        if item_id is not None and store_id is None: error('INVALID_SCOPE','Cần store_id khi truyền item_id.',422)
        if store_id is not None: check_store(store_id)
        if item_id is not None: check_pair(store_id,item_id)
        pairs=[(s,i) for s,i in PAIRS if (store_id is None or s==store_id) and (item_id is None or i==item_id)]
        pts=[p for s,i in pairs for p in forecast_points(s,i,profile)]
        return respond('Comparison',dict(scope='sku' if item_id is not None else 'store' if store_id is not None else 'all',
                                         store_id=store_id,item_id=item_id,metrics=calculate_metrics(pts)))

    @app.get(PREFIX+'/explain/global')
    def explain_global(): return respond('GlobalExplanation',global_values(profile))

    @app.get(PREFIX+'/explain/local')
    def explain_local(store_id:Annotated[str,Query(min_length=1)],item_id:Annotated[str,Query(min_length=1)],
                      date:Annotated[str,Query(pattern=r'^\d{4}-\d{2}-\d{2}$')]):
        check_pair(store_id,item_id)
        from datetime import date as iso_date
        try: d=iso_date.fromisoformat(date)
        except ValueError: error('VALIDATION_ERROR','Ngày không hợp lệ.',422)
        if not START<=d<=END: error('DATE_NOT_SUPPORTED','Ngày nằm ngoài khoảng tái hiện.')
        j=(d-START).days
        if profile=='edge' and (store_id,item_id)==PAIRS[-1] and j==4:
            error('EXPLANATION_UNAVAILABLE','Chưa có giải thích đúng lựa chọn.')
        return respond('LocalExplanation',local_values(store_id,item_id,j))

    @app.get(PREFIX+'/inventory/scenarios')
    def scenarios(): return respond('Scenarios',dict(scenarios=[scenario_params(s) for s in PARAMS]))

    @app.post(PREFIX+'/inventory/simulate')
    def simulate(req:SimRequest):
        pts=forecast_points(req.store_id,req.item_id,profile)
        require_actual(pts)
        initial=math.ceil(7*math.fsum(history(req.store_id,req.item_id)[-28:])/28)
        params=scenario_params(req.scenario_id)
        results=[simulate_one(model,[p[field] for p in pts],[p['actual_sales'] for p in pts],initial,params) for model,field in MODELS]
        return respond('Simulation',dict(store_id=req.store_id,item_id=req.item_id,parameters=params,cost_unit='assumed_cost_unit',
                                         policy='single_order',results=results))
    app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],
                       allow_methods=['GET','POST'],allow_headers=['*'])
    return app

app=create_app()
