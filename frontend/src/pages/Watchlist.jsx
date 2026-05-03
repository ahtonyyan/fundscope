import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { getWatchlist, addFund, removeFund, refreshFund } from '../api/client'
import ChangePercent from '../components/ChangePercent'
import LoadingState from '../components/LoadingState'
import ErrorState from '../components/ErrorState'

export default function Watchlist() {
  const [funds, setFunds] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [inputCode, setInputCode] = useState('')
  const [adding, setAdding] = useState(false)
  const [refreshingCode, setRefreshingCode] = useState(null)

  const loadFunds = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await getWatchlist()
      setFunds(res)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadFunds() }, [])

  const handleAdd = async () => {
    const code = inputCode.trim()
    if (!code) return
    setAdding(true)
    try {
      await addFund(code)
      setInputCode('')
      await loadFunds()
    } catch (e) {
      alert(e.message)
    } finally {
      setAdding(false)
    }
  }

  const handleRemove = async (code) => {
    if (!confirm(`确认删除基金 ${code}？`)) return
    try {
      await removeFund(code)
      await loadFunds()
    } catch (e) {
      alert(e.message)
    }
  }

  const handleRefresh = async (code) => {
    setRefreshingCode(code)
    try {
      await refreshFund(code)
      await loadFunds()
    } catch (e) {
      alert(e.message)
    } finally {
      setRefreshingCode(null)
    }
  }

  if (loading) return <LoadingState />
  if (error) return <ErrorState message={error} onRetry={loadFunds} />

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-gray-900">自选基金</h2>

      <div className="card">
        <div className="flex gap-2">
          <input
            type="text"
            value={inputCode}
            onChange={(e) => setInputCode(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAdd()}
            placeholder="输入基金代码，如 161725"
            className="input-field flex-1"
          />
          <button onClick={handleAdd} disabled={adding} className="btn-primary">
            {adding ? '添加中...' : '添加基金'}
          </button>
        </div>
      </div>

      {funds.length === 0 ? (
        <div className="card text-center py-12 text-gray-400">
          <div className="text-4xl mb-3">⭐</div>
          <div>还没有自选基金，请输入基金代码添加</div>
        </div>
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 border-b">
                <th className="pb-2 font-medium">基金代码</th>
                <th className="pb-2 font-medium">基金名称</th>
                <th className="pb-2 font-medium text-right">最新净值</th>
                <th className="pb-2 font-medium text-right">估算净值</th>
                <th className="pb-2 font-medium text-right">估算涨跌</th>
                <th className="pb-2 font-medium text-right">持仓覆盖率</th>
                <th className="pb-2 font-medium text-right">可信度</th>
                <th className="pb-2 font-medium text-right">估值时间</th>
                <th className="pb-2 font-medium text-right">操作</th>
              </tr>
            </thead>
            <tbody>
              {funds.map((f) => (
                <tr key={f.fund_code} className="border-b last:border-0 hover:bg-gray-50">
                  <td className="py-3">
                    <Link to={`/fund/${f.fund_code}`} className="text-blue-600 hover:underline font-medium">
                      {f.fund_code}
                    </Link>
                  </td>
                  <td className="py-3 text-gray-700 max-w-[160px] truncate">{f.fund_name || '-'}</td>
                  <td className="py-3 text-right text-gray-700">{f.latest_nav?.toFixed(4) || '-'}</td>
                  <td className="py-3 text-right text-gray-700">{f.estimated_nav_by_platform?.toFixed(4) || '-'}</td>
                  <td className="py-3 text-right">
                    <ChangePercent value={f.estimated_change_percent_by_platform} />
                  </td>
                  <td className="py-3 text-right text-gray-600">
                    {f.top10_coverage_ratio != null ? `${f.top10_coverage_ratio.toFixed(1)}%` : '-'}
                  </td>
                  <td className="py-3 text-right">
                    <ConfidenceTag level={f.confidence_level} />
                  </td>
                  <td className="py-3 text-right text-xs text-gray-400">
                    {f.estimate_time?.slice(11, 19) || '-'}
                  </td>
                  <td className="py-3 text-right">
                    <div className="flex items-center justify-end gap-1">
                      <button
                        onClick={() => handleRefresh(f.fund_code)}
                        disabled={refreshingCode === f.fund_code}
                        className="text-blue-500 hover:text-blue-700 text-xs px-2 py-1"
                      >
                        {refreshingCode === f.fund_code ? '...' : '刷新'}
                      </button>
                      <button
                        onClick={() => handleRemove(f.fund_code)}
                        className="text-red-400 hover:text-red-600 text-xs px-2 py-1"
                      >
                        删除
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="text-xs text-gray-400 text-center">
        共 {funds.length} 只自选基金 · 添加后自动抓取估值、净值和持仓数据
      </div>
    </div>
  )
}

function ConfidenceTag({ level }) {
  const styles = {
    '高': 'bg-green-100 text-green-700',
    '中': 'bg-yellow-100 text-yellow-700',
    '低': 'bg-gray-100 text-gray-500',
    '无': 'bg-gray-50 text-gray-400',
  }
  return (
    <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${styles[level] || styles['无']}`}>
      {level || '无'}
    </span>
  )
}
