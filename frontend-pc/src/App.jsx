import { Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from './components/MainLayout';
import Dashboard from './pages/Dashboard';
import ChildrenManage from './pages/ChildrenManage';
import Ledger from './pages/Ledger';
import HanziLibrary from './pages/HanziLibrary';
import LearningReports from './pages/LearningReports';
import Login from './pages/Login';

function PrivateRoute({ children }) {
  const token = localStorage.getItem('access_token');
  return token ? children : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<PrivateRoute><MainLayout /></PrivateRoute>}>
        <Route index element={<Dashboard />} />
        <Route path="children" element={<ChildrenManage />} />
        <Route path="ledger" element={<Ledger />} />
        <Route path="hanzi" element={<HanziLibrary />} />
        <Route path="reports" element={<LearningReports />} />
      </Route>
    </Routes>
  );
}
