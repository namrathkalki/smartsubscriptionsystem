import { Link } from 'react-router-dom'

export default function StatCard({ icon: Icon, label, value, sub, to, accent = 'text-brand-600 bg-brand-50 dark:bg-brand-900/30' }) {
  return (
    <Link to={to || '#'} className="card flex items-center gap-4 p-5 transition hover:shadow-md">
      <div className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-xl ${accent}`}>
        <Icon size={22} />
      </div>
      <div className="min-w-0">
        <p className="truncate text-sm text-slate-500">{label}</p>
        <p className="truncate text-xl font-bold">{value}</p>
        {sub && <p className="truncate text-xs text-slate-400">{sub}</p>}
      </div>
    </Link>
  )
}
