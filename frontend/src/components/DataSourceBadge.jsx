export default function DataSourceBadge({ source, time }) {
  const sourceNames = {
    tiantian: '天天基金',
    eastmoney: '东方财富',
    tencent: '腾讯财经',
  }

  return (
    <span className="inline-flex items-center gap-1 text-xs text-gray-400">
      <span className="w-1.5 h-1.5 rounded-full bg-green-400"></span>
      {sourceNames[source] || source}
      {time && <span>· {time}</span>}
    </span>
  )
}
