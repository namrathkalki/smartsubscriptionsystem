import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { CalendarClock, CreditCard, Repeat, TrendingUp, Wallet } from 'lucide-react'
import { analyticsApi, dashboardApi } from '../services/dashboard'
import { paymentApi } from '../services/payments'
import StatCard from '../components/dashboard/StatCard'
import Badge from '../components/common/Badge'

const COLORS = ['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe', '#1e40af', '#1d4ed8', '#0f172a']

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [expenses, setExpenses] = useState([])
  const [categoryData, setCategoryData] = useState([])
  const [payments, setPayments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([
      dashboardApi.summary(),
      dashboardApi.expenses(12),
      analyticsApi.categories(),
      paymentApi.list({ limit: 5 }),
    ])
      .then(([sum, exp, cats, pays]) => {
        setSummary(sum)
        setExpenses(exp)
        setCategoryData(cats)
        setPayments(pays.items)
      })
      .catch(() => setError('Failed to load dashboard data'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <div className="flex justify-center py-24"><div className="h-10 w-10 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" /></div>
  }
  if (error) return <div className="rounded-lg bg-red-50 px-4 py-3 text-red-600 dark:bg-red-900/30 dark:text-red-400">{error}</div>

  const cur = summary?.currency || 'USD'

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-sm text-slate-500">Overview of your subscriptions</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard icon={Repeat} label="Active subscriptions" value={summary.active_subscriptions}
          sub={`${summary.total_subscriptions} total`} to="/subscriptions" />
        <StatCard icon={Wallet} label="Monthly expense" value={`${summary.monthly_expense} ${cur}`}
          sub={`~${summary.yearly_expense} ${cur}/year`} to="/analytics" accent="text-emerald-600 bg-emerald-50 dark:bg-emerald-900/30" />
        <StatCard icon={CalendarClock} label="Renewals in 30 days" value={summary.upcoming_renewals_30d}
          sub={`${summary.upcoming_amount_30d} ${cur} due`} to="/renewals" accent="text-amber-600 bg-amber-50 dark:bg-amber-900/30" />
        <StatCard icon={CreditCard} label="Payments recorded" value={payments.length > 0 ? 'See history' : 0}
          sub="View payment history" to="/payments" accent="text-violet-600 bg-violet-50 dark:bg-violet-900/30" />
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <div className="card p-5 lg:col-span-2">
          <h2 className="mb-4 flex items-center gap-2 font-semibold"><TrendingUp size={18} className="text-brand-600" /> Monthly spending</h2>
          {expenses.length === 0 ? (
            <p className="py-10 text-center text-sm text-slate-400">No payments recorded yet</p>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={expenses}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="total" fill="#2563eb" radius={[6, 6, 0, 0]} name="Total" />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="card p-5">
          <h2 className="mb-4 font-semibold">Spending by category</h2>
          {categoryData.length === 0 ? (
            <p className="py-10 text-center text-sm text-slate-400">No active subscriptions</p>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={categoryData} dataKey="monthly_cost" nameKey="category" innerRadius={50} outerRadius={90} paddingAngle={2}>
                  {categoryData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="card p-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold">Upcoming renewals</h2>
            <Link to="/renewals" className="text-sm font-medium text-brand-600 hover:underline">View all</Link>
          </div>
          {summary.recent_subscriptions.length === 0 ? (
            <p className="py-8 text-center text-sm text-slate-400">No subscriptions yet</p>
          ) : (
            <ul className="space-y-3">
              {summary.recent_subscriptions.slice(0, 5).map((s) => (
                <li key={s.id} className="flex items-center justify-between rounded-lg border border-slate-100 px-4 py-3 dark:border-slate-800">
                  <div>
                    <Link to={`/subscriptions/${s.id}`} className="text-sm font-medium text-brand-700 hover:underline dark:text-brand-300">{s.service_name}</Link>
                    <p className="text-xs text-slate-400">{s.category?.name || 'Uncategorized'}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold">{s.amount} {s.currency}</p>
                    <p className="text-xs text-slate-400">{s.renewal_date}</p>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="card p-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold">Recent payments</h2>
            <Link to="/payments" className="text-sm font-medium text-brand-600 hover:underline">View all</Link>
          </div>
          {payments.length === 0 ? (
            <p className="py-8 text-center text-sm text-slate-400">No payments recorded</p>
          ) : (
            <ul className="space-y-3">
              {payments.map((p) => (
                <li key={p.id} className="flex items-center justify-between rounded-lg border border-slate-100 px-4 py-3 dark:border-slate-800">
                  <div>
                    <p className="text-sm font-medium">{p.subscription?.service_name || 'Payment'}</p>
                    <p className="text-xs text-slate-400">{p.payment_date} · {p.payment_method || '—'}</p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-semibold">{p.amount} {p.subscription?.currency || ''}</span>
                    <Badge status={p.status} />
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  )
}
