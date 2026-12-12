export const CONTRACT_VERSION='1.1.0';
export const START_DATE='2016-03-28', END_DATE='2016-04-24';
export const RELEASE='vietretail_research_v1_20261202';
export const DATES=Array.from({length:28},(_,i)=>new Date(Date.UTC(2016,2,28+i)).toISOString().slice(0,10));
export const MODEL_NAMES=['Mean28','LightGBM_B_Price'];
export const SCENARIOS=['Base','Lead_0','Lead_14','Safety_0','Safety_4','Penalty_2','Penalty_10'];
export const number=(value,digits=2)=>value==null?'Không xác định':new Intl.NumberFormat('vi-VN',{maximumFractionDigits:digits}).format(value);
export const percent=(value)=>value==null?'Không xác định':`${number(value)}%`;
export const displayDate=(value)=>value?value.split('-').reverse().join('/'):'—';
export function initialSelection(){return {store_id:'',item_id:'',date:START_DATE,scenario_id:'Base'};}
export function selectionReducer(state, action){
 switch(action.type){
  case 'store': return state.store_id===action.value?state:{...state,store_id:action.value,item_id:'',date:START_DATE};
  case 'item': return action.store_id!==state.store_id||state.item_id===action.value?state:{...state,item_id:action.value,date:START_DATE};
  case 'date': return DATES.includes(action.value)?{...state,date:action.value}:state;
  case 'scenario': return SCENARIOS.includes(action.value)?{...state,scenario_id:action.value}:state;
  default: return state;
 }
}
export const pairReady=({store_id,item_id})=>Boolean(store_id&&item_id);
export function comparisonParams(scope,selection){
 if(scope==='all')return {};
 if(scope==='store')return selection.store_id?{store_id:selection.store_id}:null;
 if(scope==='sku')return pairReady(selection)?{store_id:selection.store_id,item_id:selection.item_id}:null;
 throw new Error('Invalid scope');
}
// A result is usable only when its identity matches the current request.
export function visibleResult(snapshot,key,enabled=true){
 if(!enabled)return {status:'idle',data:null,error:null};
 return snapshot.key===key?snapshot:{status:'loading',data:null,error:null};
}
