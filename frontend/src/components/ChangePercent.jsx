export default function ChangePercent({ value, suffix = '%' }) {
  if (value == null) return <span className="text-gray-400">-</span>

  const num = Number(value)
  let colorClass = 'text-gray-600'
  if (num > 0) colorClass = 'text-red-600'
  else if (num < 0) colorClass = 'text-green-600'

  const prefix = num > 0 ? '+' : ''

  return (
    <span className={`font-medium ${colorClass}`}>
      {prefix}{num.toFixed(2)}{suffix}
    </span>
  )
}
