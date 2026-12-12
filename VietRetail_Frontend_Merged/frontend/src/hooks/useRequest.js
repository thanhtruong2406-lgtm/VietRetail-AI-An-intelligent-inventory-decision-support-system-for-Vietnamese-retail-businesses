import {useEffect,useState} from 'react';
import {visibleResult} from '../utils/contract.js';
// key must contain every dependency that changes the meaning of the response.
// loader should be memoized with useCallback. No automatic retry or mock fallback.
export function useRequest(key,loader,enabled=true){
 const [attempt,setAttempt]=useState(0);
 const identity=JSON.stringify([key,attempt]);
 const [snapshot,setSnapshot]=useState({key:null,status:'idle',data:null,error:null});
 useEffect(()=>{
  if(!enabled)return;
  const controller=new AbortController();let active=true;
  setSnapshot({key:identity,status:'loading',data:null,error:null});
  Promise.resolve().then(()=>loader(controller.signal)).then(data=>{if(active&&!controller.signal.aborted)setSnapshot({key:identity,status:'success',data,error:null});}).catch(error=>{if(active&&!controller.signal.aborted)setSnapshot({key:identity,status:'error',data:null,error});});
  return()=>{active=false;controller.abort();};
 },[identity,loader,enabled]);
 return {...visibleResult(snapshot,identity,enabled),retry:()=>setAttempt(n=>n+1)};
}
