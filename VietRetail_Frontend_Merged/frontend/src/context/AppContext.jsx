import {createContext,useCallback,useContext,useEffect,useMemo,useReducer} from 'react';
import {createApiClient,API_BASE_URL} from '../api/client.js';
import {initialSelection,selectionReducer} from '../utils/contract.js';
import {useRequest} from '../hooks/useRequest.js';
import {RequestState} from '../components/States.jsx';
const Context=createContext(null);
const bootstrap=createApiClient({baseUrl:API_BASE_URL});
export function SessionGate({children}){
 const healthLoader=useCallback(signal=>bootstrap.health(signal),[]);
 const health=useRequest('health',healthLoader);
 return <RequestState result={health}>{data=><AppProvider mode={data.data_mode}>{children}</AppProvider>}</RequestState>;
}
function AppProvider({mode,children}){
 const api=useMemo(()=>createApiClient({baseUrl:API_BASE_URL,expectedMode:mode}),[mode]);
 const [selection,dispatch]=useReducer(selectionReducer,undefined,initialSelection);
 const loadStores=useCallback(signal=>api.stores(signal),[api]);
 const stores=useRequest('stores',loadStores);
 const loadProducts=useCallback(signal=>api.products(selection.store_id,signal),[api,selection.store_id]);
 const products=useRequest(JSON.stringify(['products',selection.store_id]),loadProducts,!!selection.store_id);
 useEffect(()=>{if(stores.status==='success'&&!stores.data.stores.some(s=>s.store_id===selection.store_id))dispatch({type:'store',value:stores.data.stores[0]?.store_id||''});},[stores.status,stores.data,selection.store_id]);
 useEffect(()=>{if(products.status==='success'&&!products.data.products.some(p=>p.item_id===selection.item_id))dispatch({type:'item',store_id:selection.store_id,value:products.data.products[0]?.item_id||''});},[products.status,products.data,selection.store_id,selection.item_id]);
 // Only expose a pair confirmed by the latest store/product catalog.
 const validStore=stores.status==='success'&&stores.data.stores.some(s=>s.store_id===selection.store_id);
 const validItem=validStore&&products.status==='success'&&products.data.products.some(p=>p.item_id===selection.item_id);
 const safeSelection={...selection,store_id:validStore?selection.store_id:'',item_id:validItem?selection.item_id:''};
 return <Context.Provider value={{api,mode,selection:safeSelection,stores,products,setStore:value=>dispatch({type:'store',value}),setItem:value=>dispatch({type:'item',store_id:selection.store_id,value}),setDate:value=>dispatch({type:'date',value}),setScenario:value=>dispatch({type:'scenario',value})}}>{children}</Context.Provider>;
}
export function useApp(){const ctx=useContext(Context);if(!ctx)throw new Error('useApp requires SessionGate');return ctx;}
