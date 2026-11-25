import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Download } from 'lucide-react'
import { analyticsApi } from '../services/dashboard'

const COLORS = ['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe', '#1e40af', '#1d4ed8', '#0f172a']

export default function Analytics() {
  const [monthly, setMonthly] = useState(null)
  const [yearly, setYearly] = useState([])
  const [categories, setCategories] = useState([])
  const [topSubs, setTopSubs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [exporting, setExporting] = useState(false)

  useEffect(() => {
    Promise.all([
      analyticsApi.monthly(12),
      analyticsApi.yearly(5),
      analyticsApi.categories(),
      analyticsApi.subscriptions(),
    ])
      .then(([m, y, c, s]) => {
        setMonthly(m)
        setYearly(y)
        setCategories(c)
        setTopSubs(s)
      })
      .catch(() => setError('Failed to load analytics'))
      .finally(() => setLoading(false))
  }, [])

  const handleExport = async () => {
    setExporting(true)
    try {
      const blob = await analyticsApi.exportCsv()
      const url = URL.createObjectURL(new Blob([blob], { type: 'text/csv' }))
      const a = document.createElement('a')
      a.href = url
      a.download = 'subscription_payments.csv'
      a.click()
      URL.revokeObjectURL(url)
    } catch {
      setError('Export failed')
    } finally {
      setExporting(false)
    }
  }

  if (loading) {
    return <div className="flex justify-center py-24"><div className="h-10 w-10 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" /></div>
  }
  if (error) return <div className="rounded-lg bg-red-50 px-4 py-3 text-red-600 dark:bg-red-900/30 dark:text-red-400">{error}</div>

  const paymentData = monthly?.payments || []

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Analytics & Reports</h1>
          <p className="text-sm text-slate-500">Spending insights from your data</p>
        </div>
        <button className="btn-primary" onClick={handleExport} disabled={exporting}>
          <Download size={16} /> {exporting ? 'Exporting…' : 'Export CSV'}
        </button>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="card p-5">
          <h2 className="mb-1 font-semibold">Monthly expenses</h2>
          <p className="mb-4 text-xs text-slate-400">Projected active cost: {monthly?.projected_monthly_cost}</p>
          {paymentData.length === 0 ? (
            <p className="py-10 text-center text-sm text-slate-400">No payment data yet</p>
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={paymentData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="total" fill="#2563eb" radius={[6, 6, 0, 0]} name="Spent" />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="card p-5">
          <h2 className="mb-4 font-semibold">Yearly expenses</h2>
          {yearly.length === 0 ? (
            <p className="py-10 text-center text-sm text-slate-400">No payment data yet</p>
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={yearly}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="year" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="total" fill="#1d4ed8" radius={[6, 6, 0, 0]} name="Spent" />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="card p-5">
          <h2 className="mb-4 font-semibold">Category-wise monthly cost</h2>
          {categories.length === 0 ? (
            <p className="py-10 text-center text-sm text-slate-400">No active subscriptions</p>
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie data={categories} dataKey="monthly_cost" nameKey="category" innerRadius={50} outerRadius={90} paddingAngle={2}>
                  {categories.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="card overflow-hidden">
          <h2 className="border-b border-slate-200 p-5 font-semibold dark:border-slate-800">Most expensive subscriptions</h2>
          {topSubs.length === 0 ? (
            <p className="py-10 text-center text-sm text-slate-400">No active subscriptions</p>
          ) : (
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-left text-xs uppercase text-slate-500 dark:border-slate-800">
                  <th className="px-5 py-3">Service</th>
                  <th className="px-5 py-3">Category</th>
                  <th className="px-5 py-3">Monthly cost</th>
                  <th className="px-5 py-3">Renewal</th>
                </tr>
              </thead>
              <tbody>
                {topSubs.map((s) => (
                  <tr key={s.id} className="border-b border-slate-100 last:border-0 dark:border-slate-800">
                    <td className="px-5 py-3 font-medium">{s.service_name}</td>
                    <td className="px-5 py-3 text-slate-500">{s.category || '—'}</td>
                    <td className="px-5 py-3 font-semibold">{s.monthly_cost} {s.currency}</td>
                    <td className="px-5 py-3 text-slate-500">{s.renewal_date}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
