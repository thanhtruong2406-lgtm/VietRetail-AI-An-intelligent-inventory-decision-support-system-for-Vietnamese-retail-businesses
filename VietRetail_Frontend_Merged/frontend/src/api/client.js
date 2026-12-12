import {CONTRACT_VERSION,RELEASE,START_DATE,END_DATE} from '../utils/contract.js';
export class ApiError extends Error{
 constructor(code,message,status=null){super(message);this.name='ApiError';this.code=code;this.status=status;}
}
const mismatch=()=>new ApiError('CONTRACT_MISMATCH','Dữ liệu trả về không đúng API Contract hoặc chế độ dữ liệu. Hãy tải lại trang sau khi kiểm tra server.');
export function createApiClient({baseUrl='http://localhost:8000/api/v1',fetchImpl=globalThis.fetch,timeoutMs=15000,expectedMode=null}={}){
 const base=baseUrl.replace(/\/+$/,'');
 async function request(path,{query={},body,signal}={}){
  const params=new URLSearchParams();
  for(const [key,value] of Object.entries(query))if(value!==undefined&&value!==null)params.set(key,String(value));
  const controller=new AbortController(); let timedOut=false;
  const abort=()=>controller.abort();
  if(signal?.aborted)abort();else signal?.addEventListener('abort',abort,{once:true});
  const timer=setTimeout(()=>{timedOut=true;controller.abort();},timeoutMs);
  try{
   const res=await fetchImpl(`${base}${path}${params.size?'?'+params:''}`,{method:body===undefined?'GET':'POST',headers:body===undefined?{Accept:'application/json'}:{Accept:'application/json','Content-Type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)}),signal:controller.signal});
   let data; try{data=await res.json();}catch(error){if(controller.signal.aborted)throw error;if(!res.ok)throw new ApiError('HTTP_ERROR',`Máy chủ trả lỗi HTTP ${res.status}.`,res.status);throw mismatch();}
   if(!res.ok)throw new ApiError(data?.detail?.code||'HTTP_ERROR',data?.detail?.message||`Máy chủ trả lỗi HTTP ${res.status}.`,res.status);
   if(!data||!['mock','historical_replay'].includes(data.data_mode)||(expectedMode&&data.data_mode!==expectedMode))throw mismatch();
   if(path==='/health') {if(data.status!=='ok'||data.contract_version!==CONTRACT_VERSION)throw mismatch();}
   else if(data.research_release!==RELEASE||data.origin!==1885||data.horizon!==28||data.start_date!==START_DATE||data.end_date!==END_DATE)throw mismatch();
   return data;
  }catch(error){
   if(signal?.aborted)throw new DOMException('Request cancelled','AbortError');
   if(timedOut)throw new ApiError('TIMEOUT','Máy chủ phản hồi quá chậm. Hãy thử lại.');
   if(error instanceof ApiError)throw error;
   throw new ApiError('NETWORK_ERROR','Không kết nối được API. Kiểm tra server và địa chỉ kết nối.');
  }finally{clearTimeout(timer);signal?.removeEventListener('abort',abort);}
 }
 return {
  health:(signal)=>request('/health',{signal}),overview:(signal)=>request('/overview',{signal}),stores:(signal)=>request('/stores',{signal}),
  products:(store_id,signal)=>request('/products',{query:{store_id},signal}),
  forecast:(store_id,item_id,signal)=>request('/forecast',{query:{store_id,item_id},signal}),
  comparison:(query={},signal)=>request('/models/comparison',{query,signal}),
  globalExplanation:(signal)=>request('/explain/global',{signal}),
  localExplanation:(store_id,item_id,date,signal)=>request('/explain/local',{query:{store_id,item_id,date},signal}),
  scenarios:(signal)=>request('/inventory/scenarios',{signal}),
  simulate:(store_id,item_id,scenario_id,signal)=>request('/inventory/simulate',{body:{store_id,item_id,scenario_id},signal})
 };
}
export const API_BASE_URL=import.meta.env?.VITE_API_BASE_URL||'http://localhost:8000/api/v1';
