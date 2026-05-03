import { Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Watchlist from './pages/Watchlist'
import FundDetail from './pages/FundDetail'
import StockReverse from './pages/StockReverse'
import DataTasks from './pages/DataTasks'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/watchlist" element={<Watchlist />} />
        <Route path="/fund/:fundCode" element={<FundDetail />} />
        <Route path="/stock-reverse" element={<StockReverse />} />
        <Route path="/tasks" element={<DataTasks />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  )
}

export default App
