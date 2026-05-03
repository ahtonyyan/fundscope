import { useState, useEffect } from 'react'
import {
  taskRefreshRealtime, taskRefreshNavHistory, taskRefreshHoldings,
  taskRefreshStockQuotes, taskRecalculate, getTaskLogs
} from '../api/client'

const tasks = [
  { key: 'realtime', name: '刷新实时估值', fn: taskRefreshRealtime, desc: '从天天基金获取全部自选基金的实时估值' },
  { key: 'nav_history', name: '刷新历史净值', fn: taskRefreshNavHistory, desc: '从东方财富获取全部自选基金的历史净值' },
  { key: 'holdings', name: '刷新前十大持仓', fn: taskRefreshHoldings, desc: '从东方财富获取全部自选基金的持仓数据' },
  { key: 'stock_quotes', name: '刷新股票行情', fn: taskRefreshStockQuotes, desc: '从腾讯财经获取全部持仓股票的实时行情' },
  { key: 'recalculate', name: '重新计算估算', fn: taskRecalculate, desc: '基于最新持仓和行情重新计算估算涨跌幅' },
]

export default function DataTasks() {
  const [running, setRunning] = useState(null)
  const [results, setResults] = useState({})
  const [logs, setLogs] = useState([])

  const loadLogs = async () => {
    try {
      const res = await getTaskLogs(15)
      setLogs(res)
    } catch (e) {
      // ignore
    }
  }

  useEffect(() => { loadLogs() }, [])

  const runTask = async (task) => {
    setRunning(task.key)
    try {
      const res = await task.fn()
      setResults((prev) => ({ ...prev, [task.key]: res }))
      await loadLogs()
    } catch (e) {
      setResults((prev) => ({ ...prev, [task.key]: { error: e.message } }))
    } finally {
      setRunning(null)
    }
  }

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-gray-900">数据任务</h2>
      <p className="text-sm text-gray-500">手动触发数据刷新任务，系统将对全部自选基金执行操作</p>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {tasks.map((task) => (
          <div key={task.key} className="card">
            <div className="font-medium text-gray-800 mb-1">{task.name}</div>
            <div className="text-xs text-gray-400 mb-3">{task.desc}</div>
            <button
              onClick={() => runTask(task)}
              disabled={running !== null}
              className="btn-primary w-full"
            >
              {running === task.key ? '执行中...' : '执行'}
            </button>
            {results[task.key] && !results[task.key].error && (
              <div className="mt-3 text-xs space-y-1">
                <div className="flex justify-between">
                  <span className="text-gray-500">状态</span>
                  <StatusTag status={results[task.key].status} />
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">成功</span>
                  <span className="text-green-600 font-medium">{results[task.key].success_count}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">失败</span>
                  <span className="text-red-500 font-medium">{results[task.key].fail_count}</span>
                </div>
                {results[task.key].message && (
                  <div className="text-gray-400 mt-1 truncate" title={results[task.key].message}>
                    {results[task.key].message}
                  </div>
                )}
              </div>
            )}
            {results[task.key]?.error && (
              <div className="mt-3 text-xs text-red-500">{results[task.key].error}</div>
            )}
          </div>
        ))}
      </div>

      {/* 任务日志 */}
      <div className="card">
        <h3 className="text-base font-semibold text-gray-800 mb-3">任务日志</h3>
        {logs.length === 0 ? (
          <div className="text-sm text-gray-400 text-center py-6">暂无任务记录</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 border-b">
                  <th className="pb-2 font-medium">任务名称</th>
                  <th className="pb-2 font-medium">状态</th>
                  <th className="pb-2 font-medium text-right">成功</th>
                  <th className="pb-2 font-medium text-right">失败</th>
                  <th className="pb-2 font-medium">说明</th>
                  <th className="pb-2 font-medium text-right">时间</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id} className="border-b last:border-0 hover:bg-gray-50">
                    <td className="py-2 text-gray-700">{log.task_name}</td>
                    <td className="py-2"><StatusTag status={log.status} /></td>
                    <td className="py-2 text-right text-green-600">{log.success_count}</td>
                    <td className="py-2 text-right text-red-500">{log.fail_count}</td>
                    <td className="py-2 text-gray-400 text-xs max-w-[200px] truncate" title={log.message}>
                      {log.message || '-'}
                    </td>
                    <td className="py-2 text-right text-xs text-gray-400">
                      {log.finished_at?.slice(0, 19) || '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}

function StatusTag({ status }) {
  const styles = {
    completed: 'bg-green-100 text-green-700',
    partial: 'bg-yellow-100 text-yellow-700',
    running: 'bg-blue-100 text-blue-700',
    failed: 'bg-red-100 text-red-700',
  }
  const labels = {
    completed: '完成',
    partial: '部分完成',
    running: '执行中',
    failed: '失败',
  }
  return (
    <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${styles[status] || 'bg-gray-100 text-gray-500'}`}>
      {labels[status] || status}
    </span>
  )
}
