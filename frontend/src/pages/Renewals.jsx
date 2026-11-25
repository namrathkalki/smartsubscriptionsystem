import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { CalendarClock } from 'lucide-react'
import { dashboardApi } from '../services/dashboard'
import Badge from '../components/common/Badge'

function daysBadge(days) {
  if (days <= 3) return 'bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300'
  if (days <= 7) return 'bg-amber-100 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300'
  return 'bg-brand-100 text-brand-700 dark:bg-brand-900/40 dark:text-brand-300'
}

export default function Renewals() {
  const [data, setData] = useState({ items: [], total_amount: '0' })
  const [days, setDays] = useState(30)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true)
    dashboardApi.upcomingRenewals(days)
      .then(setData)
      .catch(() => setError('Failed to load renewals'))
      .finally(() => setLoading(false))
  }, [days])

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Upcoming Renewals</h1>
          <p className="text-sm text-slate-500">Total due: {data.total_amount}</p>
        </div>
        <select className="input w-auto" value={days} onChange={(e) => setDays(Number(e.target.value))}>
          <option value={7}>Next 7 days</option>
          <option value={14}>Next 14 days</option>
          <option value={30}>Next 30 days</option>
          <option value={60}>Next 60 days</option>
          <option value={90}>Next 90 days</option>
        </select>
      </div>

      {error && <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600 dark:bg-red-900/30 dark:text-red-400">{error}</div>}

      <div className="card overflow-hidden">
        {loading ? (
          <div className="flex justify-center py-16"><div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" /></div>
        ) : data.items.length === 0 ? (
          <div className="py-16 text-center text-slate-500">
            <CalendarClock size={40} className="mx-auto mb-3 text-slate-300" />
            <p className="font-medium">No upcoming renewals</p>
            <p className="mt-1 text-sm">Nothing renews in the selected period.</p>
          </div>
        ) : (
          <ul className="divide-y divide-slate-100 dark:divide-slate-800">
            {data.items.map((s) => (
              <li key={s.id} className="flex flex-wrap items-center justify-between gap-3 px-5 py-4">
                <div className="flex items-center gap-4">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-brand-50 text-brand-600 dark:bg-brand-900/30">
                    <CalendarClock size={20} />
                  </div>
                  <div>
                    <Link to={`/subscriptions/${s.id}`} className="font-medium text-brand-700 hover:underline dark:text-brand-300">
                      {s.service_name}
                    </Link>
                    <p className="text-xs text-slate-400">{s.category?.name || 'Uncategorized'} · {s.billing_cycle}</p>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <Badge status={s.status} />
                  <span className={`rounded-full px-3 py-1 text-xs font-semibold ${daysBadge(s.days_until_renewal)}`}>
                    {s.days_until_renewal === 0 ? 'Today' : `in ${s.days_until_renewal}d`}
                  </span>
                  <div className="text-right">
                    <p className="text-sm font-semibold">{s.amount} {s.currency}</p>
                    <p className="text-xs text-slate-400">{s.renewal_date}</p>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
