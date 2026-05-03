import { NavLink } from 'react-router-dom'

const navItems = [
  { to: '/', label: '首页', icon: '📊' },
  { to: '/watchlist', label: '自选基金', icon: '⭐' },
  { to: '/stock-reverse', label: '股票反查', icon: '🔍' },
  { to: '/tasks', label: '数据任务', icon: '⚙️' },
]

export default function Layout({ children }) {
  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-14">
            <div className="flex items-center gap-2">
              <span className="text-xl">📊</span>
              <h1 className="text-lg font-bold text-gray-900">FundScope</h1>
              <span className="text-xs text-gray-400 hidden sm:inline">基金透镜</span>
            </div>
            <nav className="flex items-center gap-1">
              {navItems.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === '/'}
                  className={({ isActive }) =>
                    `px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                      isActive
                        ? 'bg-blue-50 text-blue-700'
                        : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                    }`
                  }
                >
                  <span className="mr-1">{item.icon}</span>
                  {item.label}
                </NavLink>
              ))}
            </nav>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {children}
      </main>

      <footer className="text-center text-xs text-gray-400 py-4 border-t border-gray-100">
        <p>FundScope 基金透镜 · 数据来源：天天基金 / 东方财富 / 腾讯财经 · 仅供参考，不构成投资建议</p>
      </footer>
    </div>
  )
}
