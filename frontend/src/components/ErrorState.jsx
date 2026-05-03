export default function ErrorState({ message, onRetry }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-gray-400">
      <div className="text-4xl mb-3">⚠️</div>
      <div className="text-sm mb-3">{message || '加载失败'}</div>
      {onRetry && (
        <button onClick={onRetry} className="btn-secondary text-sm">
          重试
        </button>
      )}
    </div>
  )
}
