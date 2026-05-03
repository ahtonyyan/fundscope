export default function StatCard({ label, value, color, sub }) {
  const colorClasses = {
    blue: 'text-blue-600',
    red: 'text-red-600',
    green: 'text-green-600',
    gray: 'text-gray-600',
    yellow: 'text-yellow-600',
  }

  return (
    <div className="card">
      <div className="text-sm text-gray-500 mb-1">{label}</div>
      <div className={`text-2xl font-bold ${colorClasses[color] || 'text-gray-900'}`}>
        {value ?? '-'}
      </div>
      {sub && <div className="text-xs text-gray-400 mt-1">{sub}</div>}
    </div>
  )
}
