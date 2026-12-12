import {BrowserRouter,Routes,Route,Navigate} from 'react-router-dom';
import {SessionGate} from './context/AppContext.jsx';
import DashboardLayout from './layouts/DashboardLayout.jsx';
import Overview from './pages/Overview.jsx';
import Forecast from './pages/Forecast.jsx';
import ModelComparison from './pages/ModelComparison.jsx';
import ExplainableAI from './pages/ExplainableAI.jsx';
import Inventory from './pages/Inventory.jsx';
export default function App(){return <BrowserRouter><SessionGate><Routes><Route element={<DashboardLayout/>}><Route index element={<Overview/>}/><Route path="forecast" element={<Forecast/>}/><Route path="comparison" element={<ModelComparison/>}/><Route path="explain" element={<ExplainableAI/>}/><Route path="inventory" element={<Inventory/>}/><Route path="*" element={<Navigate to="/" replace/>}/></Route></Routes></SessionGate></BrowserRouter>}
