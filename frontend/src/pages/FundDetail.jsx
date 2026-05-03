import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { getFundDetail, refreshFund } from '../api/client'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import ChangePercent from '../components/ChangePercent'
import RiskNotice from '../components/RiskNotice'
import LoadingState from '../components/LoadingState'
import ErrorState from '../components/ErrorState'

export default function FundDetail() {
  const { fundCode } = useParams()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [refreshing, setRefreshing] = useState(false)

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await getFundDetail(fundCode)
      setData(res)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadData() }, [fundCode])

  const handleRefresh = async () => {
    setRefreshing(true)
    try {
      await refreshFund(fundCode)
      await loadData()
    } catch (e) {
      alert(e.message)
    } finally {
      setRefreshing(false)
    }
  }

  if (loading) return <LoadingState />
  if (error) return <ErrorState message={error} onRetry={loadData} />

  const { realtime, nav_history, holdings, stock_details, estimate } = data

  const chartData = (nav_history || []).slice().reverse().map((n) => ({
    date: n.nav_date?.slice(5),
    nav: n.unit_nav,
    growth: parseFloat(n.daily_growth_rate) || 0,
  }))

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Link to="/watchlist" className="text-gray-400 hover:text-gray-600">
            ← 返回
          </Link>
          <h2 className="text-xl font-bold text-gray-900">
            {fundCode} {realtime?.fund_name && <span className="text-gray-400 font-normal text-base ml-2">{realtime.fund_name}</span>}
          </h2>
        </div>
        <button onClick={handleRefresh} disabled={refreshing} className="btn-primary">
          {refreshing ? '刷新中...' : '刷新数据'}
        </button>
      </div>

      {/* A. 实时估值卡片 */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <InfoCard label="最新单位净值" value={realtime?.latest_nav?.toFixed(4)} sub={realtime?.nav_date} />
        <InfoCard label="平台估算净值" value={realtime?.estimated_nav_by_platform?.toFixed(4)} />
        <InfoCard label="平台估算涨跌" valueNode={<ChangePercent value={realtime?.estimated_change_percent_by_platform} />} />
        <InfoCard label="估值时间" value={realtime?.estimate_time?.slice(11, 19)} sub={realtime?.estimate_time?.slice(0, 10)} />
      </div>

      {/* 持仓估算结果 */}
      {estimate && (
        <div className="card">
          <h3 className="text-base font-semibold text-gray-800 mb-3">基于前十大持仓估算</h3>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <InfoCard label="估算涨跌幅" valueNode={<ChangePercent value={estimate.estimated_change_percent_by_holdings} />} />
            <InfoCard label="估算净值" value={estimate.estimated_nav_by_holdings?.toFixed(4)} />
            <InfoCard label="持仓覆盖率" value={estimate.top10_coverage_ratio != null ? `${estimate.top10_coverage_ratio.toFixed(1)}%` : '-'} />
            <InfoCard label="估算可信度" valueNode={<ConfidenceTag level={estimate.confidence_level} />} />
          </div>
          <div className="mt-3 text-xs text-gray-400">
            估算时间：{estimate.estimate_time} · 估算公式：Σ(持仓占比 × 股票涨跌幅)
          </div>
        </div>
      )}

      <RiskNotice />

      {/* B. 历史净值图表 */}
      {chartData.length > 0 && (
        <div className="card">
          <h3 className="text-base font-semibold text-gray-800 mb-3">历史净值走势</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis domain={['dataMin - 0.01', 'dataMax + 0.01']} tick={{ fontSize: 11 }} />
              <Tooltip
                formatter={(val, name) => [val?.toFixed(4), name === 'nav' ? '单位净值' : '日增长率']}
                labelFormatter={(label) => `日期：${label}`}
              />
              <Line type="monotone" dataKey="nav" stroke="#3b82f6" strokeWidth={2} dot={false} name="nav" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* C & D. 前十大持仓表格 */}
      {stock_details && stock_details.length > 0 && (
        <div className="card">
          <h3 className="text-base font-semibold text-gray-800 mb-3">
            前十大持仓
            {holdings?.[0]?.report_period && (
              <span className="text-xs text-gray-400 font-normal ml-2">报告期：{holdings[0].report_period}</span>
            )}
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 border-b">
                  <th className="pb-2 font-medium">排名</th>
                  <th className="pb-2 font-medium">股票代码</th>
                  <th className="pb-2 font-medium">股票名称</th>
                  <th className="pb-2 font-medium text-right">占净值比</th>
                  <th className="pb-2 font-medium text-right">最新价</th>
                  <th className="pb-2 font-medium text-right">今日涨跌</th>
                  <th className="pb-2 font-medium text-right">净值贡献</th>
                </tr>
              </thead>
              <tbody>
                {stock_details.map((s) => (
                  <tr key={s.stock_code} className="border-b last:border-0 hover:bg-gray-50">
                    <td className="py-2 text-gray-500">{s.holding_rank}</td>
                    <td className="py-2 text-gray-700 font-mono">{s.stock_code}</td>
                    <td className="py-2 text-gray-700">{s.stock_name}</td>
                    <td className="py-2 text-right text-gray-600">{s.nav_ratio?.toFixed(2)}%</td>
                    <td className="py-2 text-right text-gray-700">{s.latest_price?.toFixed(2) || '-'}</td>
                    <td className="py-2 text-right"><ChangePercent value={s.change_percent} /></td>
                    <td className="py-2 text-right">
                      <Contribution value={s.contribution} />
                    </td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr className="border-t-2 font-medium">
                  <td colSpan={3} className="py-2 text-gray-600">合计</td>
                  <td className="py-2 text-right text-gray-600">
                    {estimate?.top10_coverage_ratio?.toFixed(2) || '-'}%
                  </td>
                  <td colSpan={2}></td>
                  <td className="py-2 text-right">
                    <ChangePercent value={estimate?.estimated_change_percent_by_holdings} />
                  </td>
                </tr>
              </tfoot>
            </table>
          </div>
        </div>
      )}

      <RiskNotice />
    </div>
  )
}

function InfoCard({ label, value, sub, valueNode }) {
  return (
    <div className="bg-gray-50 rounded-lg p-3">
      <div className="text-xs text-gray-500 mb-1">{label}</div>
      <div className="text-lg font-bold text-gray-900">
        {valueNode || value || '-'}
      </div>
      {sub && <div className="text-xs text-gray-400 mt-0.5">{sub}</div>}
    </div>
  )
}

function ConfidenceTag({ level }) {
  const styles = {
    '高': 'bg-green-100 text-green-700',
    '中': 'bg-yellow-100 text-yellow-700',
    '低': 'bg-gray-100 text-gray-500',
  }
  return (
    <span className={`inline-block px-2 py-1 rounded text-sm font-medium ${styles[level] || styles['低']}`}>
      {level || '低'}
    </span>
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
