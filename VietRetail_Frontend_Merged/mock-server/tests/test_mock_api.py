import json
import math
import sys
from pathlib import Path
from datetime import date,timedelta
import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator,FormatChecker
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mock_api as m

P='/api/v1'
A={'store_id':'DEMO_STORE_1','item_id':'DEMO_SKU_1'}
Z={'store_id':'DEMO_STORE_1','item_id':'DEMO_SKU_2'}
B={'store_id':'DEMO_STORE_2','item_id':'DEMO_SKU_1'}
M={'store_id':'DEMO_STORE_2','item_id':'DEMO_SKU_3'}
D='2016-03-28'
DAY=[(date.fromisoformat(D)+timedelta(days=i)).isoformat() for i in range(28)]
SCENARIOS={'Base':(7,2,5),'Lead_0':(0,2,5),'Lead_14':(14,2,5),'Safety_0':(7,0,5),'Safety_4':(7,4,5),'Penalty_2':(7,2,2),'Penalty_10':(7,2,10)}
REQUESTS=[('GET','/health',{}),('GET','/overview',{}),('GET','/stores',{}),('GET','/products',{'store_id':A['store_id']}),('GET','/forecast',A),('GET','/models/comparison',{}),('GET','/explain/global',{}),('GET','/explain/local',{**A,'date':D}),('GET','/inventory/scenarios',{}),('POST','/inventory/simulate',A)]

@pytest.fixture
def client(): return TestClient(m.create_app('normal'),raise_server_exceptions=False)

@pytest.fixture
def edge(): return TestClient(m.create_app('edge'),raise_server_exceptions=False)


def assert_schema(method,path,response,status=200):
    assert response.status_code==status, response.text
    body=response.json()
    schema=m.SPEC['paths'][P+path][method.lower()]['responses'][str(status)]['content']['application/json']['schema']
    Draft202012Validator({**schema,'components':m.SPEC['components']},format_checker=FormatChecker()).validate(body)
    json.dumps(body,allow_nan=False)
    if status==200: assert body['data_mode']=='mock'
    return body


def get(c,path,q=None): return assert_schema('GET',path,c.get(P+path,params=q))


def post(c,q): return assert_schema('POST','/inventory/simulate',c.post(P+'/inventory/simulate',json=q))


def call(c,method,path,params): return c.request(method,P+path,**({'json':params} if method=='POST' else {'params':params}))

@pytest.mark.parametrize('method,path,params',REQUESTS)
def test_each_endpoint(client,method,path,params):
    r=assert_schema(method,path,call(client,method,path,params))
    if path!='/health': assert {k:r[k] for k in m.META}==m.META


def test_frozen_openapi_and_native_routes(client):
    assert client.get('/openapi.json').json()==m.SPEC
    assert client.get('/docs').status_code==200
    native=client.app.state.native_openapi()
    assert set(native['paths'])==set(m.SPEC['paths'])
    for path,ops in m.SPEC['paths'].items():
        assert set(ops)==set(native['paths'][path])
        for method,op in ops.items():
            n=native['paths'][path][method]
            assert [(p['name'],p['in'],p['required']) for p in n.get('parameters',[])]==[(p['name'],p['in'],p['required']) for p in op.get('parameters',[])]
            if method=='post':
                actual=native['components']['schemas']['SimRequest']; expected=m.SPEC['components']['schemas']['SimRequest']
                assert actual['required']==expected['required']
                assert actual['additionalProperties']==expected['additionalProperties']
                for k,v in expected['properties'].items(): assert actual['properties'][k]==v


def test_catalog_counts_order_composite_key(client):
    stores=get(client,'/stores')['stores']; ids=[s['store_id'] for s in stores]
    assert ids==sorted(set(ids)); pairs=[]
    for s in ids:
        rows=get(client,'/products',{'store_id':s})['products']; items=[r['item_id'] for r in rows]
        assert items==sorted(set(items)); assert all(r['store_id']==s for r in rows)
        pairs.extend((s,i) for i in items)
    o=get(client,'/overview'); assert (o['store_count'],o['product_count'],o['series_count'])==(len(ids),len(set(i for _,i in pairs)),len(pairs))
    assert get(client,'/forecast',A)['points']!=get(client,'/forecast',B)['points']

@pytest.mark.parametrize('pair',[A,Z,B,M])
def test_forecast_and_all_local_dates(client,pair):
    pts=get(client,'/forecast',pair)['points']; assert [p['date'] for p in pts]==DAY
    assert [p['day_number'] for p in pts]==list(range(1886,1914))
    assert len(set(p['mean28'] for p in pts))==1
    assert pts[0]['mean28']==pytest.approx(sum(m.history(**{'store':pair['store_id'],'item':pair['item_id']})[-28:])/28)
    for p in pts:
        l=get(client,'/explain/local',{**pair,'date':p['date']}); rows=l['contributions']
        assert len(rows)==22 and {r['feature'] for r in rows}==set(m.FEATURES)
        assert rows==sorted(rows,key=lambda x:(-abs(x['shap_value']),x['feature']))
        assert l['base_value']+sum(r['shap_value'] for r in rows)==pytest.approx(l['raw_prediction'],abs=1e-12)
        assert l['prediction']==max(0,l['raw_prediction'])==p['lightgbm']
        assert (l['store_id'],l['item_id'],l['date'])==(pair['store_id'],pair['item_id'],p['date'])


def test_negative_and_missing_feature(client):
    l=get(client,'/explain/local',{**Z,'date':D}); assert l['raw_prediction']<0 and l['prediction']==0
    features={r['feature']:r for r in l['contributions']}
    assert features['price_lag_56']['input_value'] is None
    assert features['price_lag_56_missing']['input_value']==1
    assert features['item_id']['input_value']==Z['item_id']
    assert any(r['shap_value']<0 for r in l['contributions'])


def test_global_sample_consistency(client):
    g=get(client,'/explain/global'); rows=g['features']
    assert len(rows)==22 and {r['feature'] for r in rows}==set(m.FEATURES)
    assert rows==sorted(rows,key=lambda r:(-r['mean_abs_shap'],r['feature']))
    cases=[get(client,'/explain/local',{**pair,'date':d}) for pair in [A,Z,B,M] for d in DAY[:7]]
    assert g['sample_size']==len(cases)
    for row in rows:
        a=[next(r['shap_value'] for r in c['contributions'] if r['feature']==row['feature']) for c in cases]
        assert row['mean_abs_shap']==pytest.approx(sum(map(abs,a))/len(a))
        assert row['mean_signed_shap']==pytest.approx(sum(a)/len(a))
    assert get(client,'/explain/global')==g

@pytest.mark.parametrize('q,scope,pairs',[({},'all',[A,Z,B,M]),({'store_id':A['store_id']},'store',[A,Z]),(A,'sku',[A]),(Z,'sku',[Z]),(B,'sku',[B])])
def test_metrics_from_forecast(client,q,scope,pairs):
    c=get(client,'/models/comparison',q); assert c['scope']==scope
    assert c['store_id']==q.get('store_id') and c['item_id']==q.get('item_id')
    pts=[p for pair in pairs for p in get(client,'/forecast',pair)['points']]; y=sum(p['actual_sales'] for p in pts)
    for row,(name,field) in zip(c['metrics'],m.MODELS):
        assert row['model']==name
        e=[p[field]-p['actual_sales'] for p in pts]; ae=sum(map(abs,e))
        assert row['mae']==pytest.approx(ae/len(e)); assert row['rmse']==pytest.approx((sum(x*x for x in e)/len(e))**0.5)
        assert row['bias']==pytest.approx(sum(e)/len(e))
        if y: assert row['wape_pct']==pytest.approx(100*ae/y)
        else: assert row['wape_pct'] is None


def test_scenario_parameters(client):
    scenarios=get(client,'/inventory/scenarios')['scenarios']; assert [s['scenario_id'] for s in scenarios]==list(SCENARIOS)
    for s in scenarios:
        assert (s['lead_time'],s['safety_days'],s['shortage_cost'])==SCENARIOS[s['scenario_id']]
        assert s['holding_cost']==.1

@pytest.mark.parametrize('scenario',SCENARIOS)
@pytest.mark.parametrize('pair',[A,Z,B,M])
def test_inventory_against_independent_daily_ledger(client,scenario,pair):
    r=post(client,{**pair,'scenario_id':scenario}); pts=get(client,'/forecast',pair)['points']
    lead,safety,penalty=SCENARIOS[scenario]; initial=math.ceil(7*pts[0]['mean28'])
    for row,(model,field) in zip(r['results'],m.MODELS):
        f=[p[field] for p in pts]; a=[p['actual_sales'] for p in pts]
        expected=max(0,initial-sum(f[:lead])); q=math.ceil(max(0,sum(f[lead:])+safety*sum(f)/28-expected))
        # Build independent accounting ledger with receipts and daily demand.
        onhand=initial; delivered=[]; short=[]; close=[]
        for day,(demand,receipt) in enumerate(zip(a,[q if j==lead else 0 for j in range(28)])):
            available=onhand+receipt; delivered.append(min(demand,available)); short.append(max(demand-available,0)); onhand=max(available-demand,0); close.append(onhand)
        assert row['model']==model and row['order_qty']==q and row['initial_inventory']==initial
        assert row['demand_proxy']==sum(a); assert row['fulfilled']==sum(delivered); assert row['unmet']==sum(short); assert row['end_stock']==close[-1]
        assert initial+q==row['fulfilled']+row['end_stock']; assert sum(a)==row['fulfilled']+row['unmet']
        assert row['stockout_days']==sum(x>0 for x in short)
        assert row['holding_cost_total']==pytest.approx(sum(close)*.1); assert row['shortage_cost_total']==pytest.approx(sum(short)*penalty)
        assert row['total_cost']==pytest.approx(sum(close)*.1+sum(short)*penalty)
        if sum(a): assert row['fill_rate_pct']==pytest.approx(100*sum(delivered)/sum(a))
        else: assert row['fill_rate_pct'] is None


def test_regression_old_order_formula():
    f=[10]*28; a=[10]*28; p=m.scenario_params('Base')
    r=m.simulate_one('Mean28',f,a,30,p)
    assert r['order_qty']==230 and r['unmet']==40
    assert r['order_qty']!=math.ceil(sum(f)+20-30)
    assert m.simulate_one('Mean28',f,[0]*28,30,p)['order_qty']==230 # no holdout leakage


def test_default_base(client): assert post(client,A)==post(client,{**A,'scenario_id':'Base'})

ERRORS=[('GET','/products',{'store_id':'x'},404,'STORE_NOT_FOUND'),('GET','/forecast',{'store_id':'DEMO_STORE_2','item_id':'DEMO_SKU_2'},404,'SKU_NOT_FOUND'),('GET','/forecast',{'store_id':'demo_store_1','item_id':'DEMO_SKU_1'},404,'STORE_NOT_FOUND'),('GET','/forecast',{'store_id':' DEMO_STORE_1','item_id':'DEMO_SKU_1'},404,'STORE_NOT_FOUND'),('GET','/products',{},422,'VALIDATION_ERROR'),('GET','/forecast',{'store_id':A['store_id']},422,'VALIDATION_ERROR'),('GET','/forecast',{**A,'item_id':''},422,'VALIDATION_ERROR'),('GET','/products',{'store_id':'   '},422,'VALIDATION_ERROR'),('GET','/models/comparison',{'item_id':A['item_id']},422,'INVALID_SCOPE'),('GET','/models/comparison',{'store_id':'x'},404,'STORE_NOT_FOUND'),('GET','/models/comparison',{**A,'item_id':'x'},404,'SKU_NOT_FOUND'),('GET','/models/comparison',{'item_id':'  '},422,'VALIDATION_ERROR'),('GET','/explain/local',{**A,'date':'2016-04-25'},404,'DATE_NOT_SUPPORTED'),('GET','/explain/local',{**A,'date':'2016-02-30'},422,'VALIDATION_ERROR'),('GET','/explain/local',{**A,'date':'2016-03-28T00:00:00'},422,'VALIDATION_ERROR'),('GET','/explain/local',A,422,'VALIDATION_ERROR'),('POST','/inventory/simulate',{**A,'scenario_id':'fake'},422,'VALIDATION_ERROR'),('POST','/inventory/simulate',{**A,'lead_time':3},422,'VALIDATION_ERROR'),('POST','/inventory/simulate',{**A,'item_id':1},422,'VALIDATION_ERROR'),('POST','/inventory/simulate',{**A,'item_id':'  '},422,'VALIDATION_ERROR'),('POST','/inventory/simulate',{**A,'item_id':None},422,'VALIDATION_ERROR'),('POST','/inventory/simulate',{**A,'scenario_id':None},422,'VALIDATION_ERROR'),('POST','/inventory/simulate',{'store_id':'x','item_id':'y'},404,'STORE_NOT_FOUND')]
@pytest.mark.parametrize('method,path,params,status,code',ERRORS)
def test_error_contract(client,method,path,params,status,code):
    r=assert_schema(method,path,call(client,method,path,params),status); assert r['detail']['code']==code


def test_invalid_json(client):
    r=client.post(P+'/inventory/simulate',content='{bad',headers={'Content-Type':'application/json'})
    assert assert_schema('POST','/inventory/simulate',r,422)['detail']['code']=='VALIDATION_ERROR'


def test_missing_profile(edge):
    pts=get(edge,'/forecast',M)['points']; assert len(pts)==28 and pts[4]['actual_sales'] is None
    for q in [{}, {'store_id':M['store_id']},M]:
        r=assert_schema('GET','/models/comparison',edge.get(P+'/models/comparison',params=q),404); assert r['detail']['code']=='DATA_UNAVAILABLE'
    assert assert_schema('POST','/inventory/simulate',edge.post(P+'/inventory/simulate',json=M),404)['detail']['code']=='DATA_UNAVAILABLE'
    assert assert_schema('GET','/explain/local',edge.get(P+'/explain/local',params={**M,'date':DAY[4]}),404)['detail']['code']=='EXPLANATION_UNAVAILABLE'
    assert get(edge,'/models/comparison',A)['scope']=='sku'

@pytest.mark.parametrize('method,path,params',REQUESTS)
def test_offline_profile(method,path,params):
    with TestClient(m.create_app('offline'),raise_server_exceptions=False) as c:
        r=assert_schema(method,path,call(c,method,path,params),503); assert r['detail']['code']=='SERVICE_UNAVAILABLE'


def test_internal_error_no_leak_and_cors(client,monkeypatch):
    def broken(*args): raise RuntimeError('secret/path/to/internal')
    monkeypatch.setattr(m,'forecast_points',broken)
    r=client.get(P+'/forecast',params=A,headers={'Origin':'http://localhost:5173'})
    assert assert_schema('GET','/forecast',r,500)['detail']['code']=='INTERNAL_ERROR'; assert 'secret' not in r.text
    assert r.headers['access-control-allow-origin']=='http://localhost:5173'

@pytest.mark.parametrize('origin',['http://localhost:5173','http://127.0.0.1:5173'])
def test_cors(client,origin):
    r=client.options(P+'/inventory/simulate',headers={'Origin':origin,'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'content-type'})
    assert r.status_code==200 and r.headers['access-control-allow-origin']==origin
    assert client.get(P+'/health',headers={'Origin':origin}).headers['access-control-allow-origin']==origin


def test_cors_not_open_to_any_origin(client):
    r=client.options(P+'/inventory/simulate',headers={'Origin':'https://untrusted.example','Access-Control-Request-Method':'POST'})
    assert r.status_code==400 and 'access-control-allow-origin' not in r.headers
