import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const msg = err.response?.data?.detail || err.message || '请求失败'
    return Promise.reject(new Error(msg))
  }
)

export const getDashboard = () => api.get('/dashboard')
export const getWatchlist = () => api.get('/watchlist')
export const addFund = (fund_code) => api.post('/watchlist', { fund_code })
export const removeFund = (fund_code) => api.delete(`/watchlist/${fund_code}`)
export const getFundDetail = (fund_code) => api.get(`/funds/${fund_code}`)
export const refreshFund = (fund_code) => api.post(`/funds/${fund_code}/refresh`)
export const stockReverse = (keyword) => api.get('/stocks/reverse', { params: { keyword } })

export const taskRefreshRealtime = () => api.post('/tasks/refresh-fund-realtime')
export const taskRefreshNavHistory = () => api.post('/tasks/refresh-fund-nav-history')
export const taskRefreshHoldings = () => api.post('/tasks/refresh-fund-holdings')
export const taskRefreshStockQuotes = () => api.post('/tasks/refresh-stock-quotes')
export const taskRecalculate = () => api.post('/tasks/recalculate-estimates')
export const getTaskLogs = (limit = 20) => api.get('/task-logs', { params: { limit } })

export default api
