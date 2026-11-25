import { Link, Outlet } from 'react-router-dom'
import { Repeat } from 'lucide-react'

export default function AuthLayout() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-brand-50 to-slate-100 p-4 dark:from-slate-950 dark:to-slate-900">
      <div className="w-full max-w-md">
        <div className="mb-8 flex flex-col items-center">
          <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-brand-600 text-white">
            <Repeat size={24} />
          </div>
          <h1 className="text-2xl font-bold text-brand-900 dark:text-brand-200">
            SubManager
          </h1>
          <p className="text-sm text-slate-500">Smart Subscription Management</p>
        </div>
        <div className="card p-6">
          <Outlet />
        </div>
      </div>
    </div>
  )
}
