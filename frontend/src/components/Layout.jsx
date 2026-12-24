import React, { useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Activity,
  BarChart3,
  Bell,
  Brain,
  ChevronLeft,
  ChevronRight,
  Database,
  FileText,
  Gauge,
  LayoutDashboard,
  Menu,
  Moon,
  ShieldCheck,
  Sparkles,
  Sun,
  User,
  Users,
  X,
} from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/predict', label: 'Employee Prediction', icon: Sparkles },
  { to: '/employees', label: 'Employee Management', icon: Users },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/model-performance', label: 'Model Performance', icon: Gauge },
  { to: '/explainability', label: 'Explainable AI', icon: Brain },
  { to: '/datasets', label: 'Dataset Management', icon: Database },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/responsible-ai', label: 'Responsible AI', icon: ShieldCheck },
];

export default function Layout({ children }) {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const { theme, toggleTheme } = useTheme();
  const location = useLocation();

  const currentNav = NAV_ITEMS.find((item) => item.to === location.pathname) || NAV_ITEMS[0];

  const SidebarContent = (
    <div className="flex h-full flex-col justify-between">
      <div>
        <div className="flex items-center justify-between px-4 py-5 border-b border-slate-200 dark:border-slate-800/80">
          <div className="flex items-center gap-2.5 overflow-hidden">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white shadow">
              <Activity className="h-4 w-4" />
            </div>
            {!collapsed && (
              <span className="font-semibold tracking-tight text-slate-900 dark:text-white truncate">
                AttritionIQ
              </span>
            )}
          </div>
          <button
            onClick={() => setCollapsed((c) => !c)}
            className="hidden lg:inline-flex rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-white"
            aria-label="Toggle sidebar"
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </button>
          <button
            onClick={() => setMobileOpen(false)}
            className="lg:hidden rounded-lg p-1.5 text-slate-400 hover:text-white"
            aria-label="Close menu"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <nav className="mt-4 space-y-1 px-2.5">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                  isActive
                    ? 'bg-indigo-600/15 text-indigo-600 dark:text-indigo-400 border border-indigo-500/20'
                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800/60 hover:text-slate-900 dark:hover:text-slate-100'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              {!collapsed && <span className="truncate">{label}</span>}
            </NavLink>
          ))}
        </nav>
      </div>

      {!collapsed && (
        <div className="p-4 border-t border-slate-200 dark:border-slate-800/80">
          <div className="rounded-xl bg-slate-100 dark:bg-navy-800/80 p-3 text-xs text-slate-600 dark:text-slate-400">
            <p className="font-medium text-slate-800 dark:text-slate-200">Ethical AI Mode</p>
            <p className="mt-0.5">Human-reviewed decision support only.</p>
          </div>
        </div>
      )}
    </div>
  );

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-navy-900 text-slate-900 dark:text-slate-100">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden lg:flex flex-col shrink-0 border-r border-slate-200 dark:border-slate-800/80 bg-white dark:bg-navy-950 transition-all duration-200 ${
          collapsed ? 'w-16' : 'w-64'
        }`}
      >
        {SidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 flex lg:hidden">
          <div className="fixed inset-0 bg-black/60" onClick={() => setMobileOpen(false)} />
          <aside className="relative z-50 w-64 bg-white dark:bg-navy-950 border-r border-slate-800">
            {SidebarContent}
          </aside>
        </div>
      )}

      {/* Main Column */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-slate-200 dark:border-slate-800/80 bg-white/80 dark:bg-navy-900/80 backdrop-blur-md px-4 lg:px-6 py-3.5">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden rounded-lg p-2 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
              <span>AttritionIQ</span>
              <span>/</span>
              <span className="font-medium text-slate-900 dark:text-white">{currentNav.label}</span>
            </div>
          </div>

          <div className="flex items-center gap-2.5 relative">
            <button
              onClick={toggleTheme}
              className="rounded-xl p-2 text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
              aria-label="Toggle theme"
            >
              {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>

            <button
              onClick={() => setNotifOpen((o) => !o)}
              className="relative rounded-xl p-2 text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
              aria-label="Notifications"
            >
              <Bell className="h-4 w-4" />
              <span className="absolute top-1.5 right-1.5 h-2 w-2 rounded-full bg-indigo-500" />
            </button>

            {notifOpen && (
              <div className="absolute right-0 top-12 w-72 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-navy-850 p-4 shadow-xl text-xs z-50">
                <p className="font-semibold text-slate-900 dark:text-white">System Notifications</p>
                <ul className="mt-2.5 space-y-2 text-slate-600 dark:text-slate-300">
                  <li className="rounded-lg bg-slate-100 dark:bg-navy-800 p-2">
                    ANN Model v1.0.0 loaded and ready for inference.
                  </li>
                  <li className="rounded-lg bg-slate-100 dark:bg-navy-800 p-2">
                    Remember: Predictions require human review.
                  </li>
                </ul>
              </div>
            )}

            <div className="flex items-center gap-2 rounded-xl border border-slate-200 dark:border-slate-800 px-3 py-1.5 text-xs">
              <User className="h-3.5 w-3.5 text-indigo-500" />
              <span className="hidden sm:inline font-medium">HR Analyst</span>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 max-w-7xl w-full mx-auto">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.18 }}
          >
            {children}
          </motion.div>
        </main>
      </div>
    </div>
  );
}
