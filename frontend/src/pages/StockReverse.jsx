import { useState } from 'react'
import { Link } from 'react-router-dom'
import { stockReverse } from '../api/client'
import ChangePercent from '../components/ChangePercent'

export default function StockReverse() {
  const [keyword, setKeyword] = useState('')
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleSearch = async () => {
    const k = keyword.trim()
    if (!k) return
    setLoading(true)
    setError(null)
    try {
      const res = await stockReverse(k)
      setResults(res)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-gray-900">股票反查</h2>
      <p className="text-sm text-gray-500">在自选基金中查找持有某只股票的基金</p>

      <div className="card">
        <div className="flex gap-2">
          <input
            type="text"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            placeholder="输入股票代码或名称，如 600519 或 贵州茅台"
            className="input-field flex-1"
          />
          <button onClick={handleSearch} disabled={loading} className="btn-primary">
            {loading ? '查询中...' : '查询'}
          </button>
        </div>
      </div>

      {error && (
        <div className="text-sm text-red-500 text-center">{error}</div>
      )}

      {results && (
        <div className="card">
          <div className="text-sm text-gray-500 mb-3">
            查询关键词：<strong>{results.keyword}</strong>
            {results.results.length > 0
              ? ` · 找到 ${results.results.length} 条匹配记录`
              : ' · 未找到匹配记录'}
          </div>

          {results.results.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-500 border-b">
                    <th className="pb-2 font-medium">股票</th>
                    <th className="pb-2 font-medium">持有基金</th>
                    <th className="pb-2 font-medium text-right">持仓排名</th>
                    <th className="pb-2 font-medium text-right">占净值比</th>
                    <th className="pb-2 font-medium text-right">今日涨跌</th>
                    <th className="pb-2 font-medium text-right">净值贡献</th>
                    <th className="pb-2 font-medium text-right">报告期</th>
                  </tr>
                </thead>
                <tbody>
                  {results.results.map((r, i) => (
                    <tr key={i} className="border-b last:border-0 hover:bg-gray-50">
                      <td className="py-2">
                        <div className="font-mono text-gray-700">{r.stock_code}</div>
                        <div className="text-xs text-gray-400">{r.stock_name}</div>
                      </td>
                      <td className="py-2">
                        <Link to={`/fund/${r.fund_code}`} className="text-blue-600 hover:underline">
                          {r.fund_code}
                        </Link>
                        <div className="text-xs text-gray-400 truncate max-w-[120px]">{r.fund_name}</div>
                      </td>
                      <td className="py-2 text-right text-gray-600">{r.holding_rank || '-'}</td>
                      <td className="py-2 text-right text-gray-600">{r.nav_ratio?.toFixed(2) || '-'}%</td>
                      <td className="py-2 text-right"><ChangePercent value={r.change_percent} /></td>
                      <td className="py-2 text-right">
                        <Contribution value={r.contribution} />
                      </td>
                      <td className="py-2 text-right text-xs text-gray-400">{r.report_period || '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <div className="text-xs text-gray-400 text-center">
        仅在自选基金范围内反查 · 添加更多基金可扩大反查范围
      </div>
    </div>
  )
}

function Contribution({ value }) {
  if (value == null) return <span className="text-gray-400">-</span>
  const num = Number(value)
  let colorClass = 'text-gray-600'
  if (num > 0.001) colorClass = 'text-red-600'
  else if (num < -0.001) colorClass = 'text-green-600'

  const prefix = num > 0 ? '+' : ''
  return <span className={`font-medium ${colorClass}`}>{prefix}{num.toFixed(4)}%</span>
}
