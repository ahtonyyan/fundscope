import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { getDashboard } from '../api/client'
import StatCard from '../components/StatCard'
import ChangePercent from '../components/ChangePercent'
import LoadingState from '../components/LoadingState'
import ErrorState from '../components/ErrorState'

export default function Dashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await getDashboard()
      setData(res)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadData() }, [])

  if (loading) return <LoadingState />
  if (error) return <ErrorState message={error} onRetry={loadData} />

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-gray-900">首页概览</h2>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <StatCard label="自选基金" value={data.total_funds} color="blue" />
        <StatCard label="估算上涨" value={data.estimate_up} color="red" />
        <StatCard label="估算下跌" value={data.estimate_down} color="green" />
        <StatCard label="更新时间" value={data.last_update?.slice(11, 16) || '-'} color="gray" sub={data.last_update?.slice(0, 10)} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <RankTable title="涨幅排行" items={data.top_gainers} type="gain" />
        <RankTable title="跌幅排行" items={data.top_losers} type="loss" />
      </div>

      <div className="text-xs text-gray-400 text-center">
        数据来源：天天基金（平台估值）/ 东方财富（持仓）/ 腾讯财经（股票行情）· 仅供参考
      </div>
    </div>
  )
}

function RankTable({ title, items, type }) {
  if (!items || items.length === 0) {
    return (
      <div className="card">
        <h3 className="text-base font-semibold text-gray-800 mb-3">{title}</h3>
        <div className="text-sm text-gray-400 text-center py-6">暂无数据</div>
      </div>
    )
  }

  return (
    <div className="card">
      <h3 className="text-base font-semibold text-gray-800 mb-3">{title}</h3>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-gray-500 border-b">
              <th className="pb-2 font-medium">基金</th>
              <th className="pb-2 font-medium text-right">净值</th>
              <th className="pb-2 font-medium text-right">估算涨跌</th>
              <th className="pb-2 font-medium text-right">可信度</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.fund_code} className="border-b last:border-0 hover:bg-gray-50">
                <td className="py-2">
                  <Link to={`/fund/${item.fund_code}`} className="text-blue-600 hover:underline">
                    {item.fund_code}
                  </Link>
                  <div className="text-xs text-gray-400 truncate max-w-[120px]">{item.fund_name}</div>
                </td>
                <td className="py-2 text-right text-gray-700">
                  {item.latest_nav?.toFixed(4) || '-'}
                </td>
                <td className="py-2 text-right">
                  <ChangePercent value={
                    item.estimated_change_percent_by_holdings ??
                    item.estimated_change_percent_by_platform
                  } />
                </td>
                <td className="py-2 text-right">
                  <ConfidenceTag level={item.confidence_level} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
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
