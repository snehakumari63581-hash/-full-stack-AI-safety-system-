import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Shield, Image, Video, FileText, LayoutDashboard, LogOut, Zap } from 'lucide-react'
import clsx from 'clsx'

const NAV = [
  { to: '/',        icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/image',   icon: Image,           label: 'Image Moderation' },
  { to: '/video',   icon: Video,           label: 'Video Moderation' },
  { to: '/reports', icon: FileText,        label: 'Reports' },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => { logout(); navigate('/login') }

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="w-64 flex-shrink-0 bg-dark-800 border-r border-dark-600 flex flex-col">
        {/* Logo */}
        <div className="flex items-center gap-3 px-6 py-5 border-b border-dark-600">
          <div className="p-2 rounded-lg bg-accent-purple bg-opacity-20 glow-purple">
            <Shield className="w-6 h-6 text-accent-purple" />
          </div>
          <div>
            <p className="text-sm font-bold text-white leading-tight">AI Safety</p>
            <p className="text-xs text-gray-500">Platform v1.0</p>
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-4 py-6 space-y-1">
          {NAV.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) => clsx(
                'flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-150',
                isActive
                  ? 'bg-accent-purple bg-opacity-20 text-accent-purple border border-accent-purple border-opacity-30'
                  : 'text-gray-400 hover:text-white hover:bg-dark-600'
              )}
            >
              <Icon className="w-4 h-4" />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* User */}
        <div className="px-4 py-4 border-t border-dark-600">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-full bg-accent-purple bg-opacity-30 flex items-center justify-center text-sm font-bold text-accent-purple">
                {user?.username?.[0]?.toUpperCase()}
              </div>
              <span className="text-sm text-gray-300 truncate max-w-[100px]">{user?.username}</span>
            </div>
            <button onClick={handleLogout} className="p-2 text-gray-500 hover:text-red-400 transition-colors">
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 overflow-y-auto bg-dark-900">
        <div className="max-w-6xl mx-auto px-8 py-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
