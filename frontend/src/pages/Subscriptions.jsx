import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Eye, Pencil, Plus, Search, Trash2 } from 'lucide-react'
import { categoryApi, subscriptionApi } from '../services/subscriptions'
import Badge from '../components/common/Badge'
import ConfirmDialog from '../components/common/ConfirmDialog'

const CYCLE_LABELS = {
  weekly: 'Weekly', monthly: 'Monthly', quarterly: 'Quarterly',
  half_yearly: 'Half-yearly', yearly: 'Yearly',
}

export default function Subscriptions() {
  const [data, setData] = useState({ items: [], total: 0 })
  const [categories, setCategories] = useState([])
  const [search, setSearch] = useState('')
  const [categoryId, setCategoryId] = useState('')
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [deleting, setDeleting] = useState(null)

  const fetchSubs = useCallback(async () => {
    setLoading(true)
    try {
      const params = {}
      if (search) params.search = search
      if (categoryId) params.category_id = categoryId
      if (status) params.status = status
      setData(await subscriptionApi.list(params))
      setError('')
    } catch {
      setError('Failed to load subscriptions')
    } finally {
      setLoading(false)
    }
  }, [search, categoryId, status])

  useEffect(() => { categoryApi.list().then(setCategories).catch(() => {}) }, [])
  useEffect(() => {
    const t = setTimeout(fetchSubs, 300)
    return () => clearTimeout(t)
  }, [fetchSubs])

  const handleDelete = async () => {
    try {
      await subscriptionApi.remove(deleting.id)
      setDeleting(null)
      fetchSubs()
    } catch {
      setError('Failed to delete subscription')
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">My Subscriptions</h1>
        <Link to="/subscriptions/new" className="btn-primary">
          <Plus size={16} /> Add Subscription
        </Link>
      </div>

      <div className="card flex flex-wrap items-center gap-3 p-4">
        <div className="relative flex-1 min-w-48">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            className="input pl-9" placeholder="Search subscriptions…"
            value={search} onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <select className="input w-auto" value={categoryId} onChange={(e) => setCategoryId(e.target.value)}>
          <option value="">All categories</option>
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <select className="input w-auto" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All statuses</option>
          <option value="active">Active</option>
          <option value="paused">Paused</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      {error && <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600 dark:bg-red-900/30 dark:text-red-400">{error}</div>}

      <div className="card overflow-hidden">
        {loading ? (
          <div className="flex justify-center py-16">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" />
          </div>
        ) : data.items.length === 0 ? (
          <div className="py-16 text-center text-slate-500">
            <p className="font-medium">No subscriptions found</p>
            <p className="mt-1 text-sm">Add your first subscription to start tracking expenses.</p>
            <Link to="/subscriptions/new" className="btn-primary mt-4 inline-flex">Add Subscription</Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-left text-xs uppercase text-slate-500 dark:border-slate-800">
                  <th className="px-4 py-3">Service</th>
                  <th className="px-4 py-3">Category</th>
                  <th className="px-4 py-3">Amount</th>
                  <th className="px-4 py-3">Cycle</th>
                  <th className="px-4 py-3">Renewal</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((s) => (
                  <tr key={s.id} className="border-b border-slate-100 transition hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/50">
                    <td className="px-4 py-3">
                      <Link to={`/subscriptions/${s.id}`} className="font-medium text-brand-700 hover:underline dark:text-brand-300">
                        {s.service_name}
                      </Link>
                      {s.payment_method && <p className="text-xs text-slate-400">{s.payment_method}</p>}
                    </td>
                    <td className="px-4 py-3 text-slate-500">{s.category?.name || '—'}</td>
                    <td className="px-4 py-3 font-medium">{s.amount} {s.currency}</td>
                    <td className="px-4 py-3 capitalize text-slate-500">{CYCLE_LABELS[s.billing_cycle]}</td>
                    <td className="px-4 py-3 text-slate-500">{s.renewal_date}</td>
                    <td className="px-4 py-3"><Badge status={s.status} /></td>
                    <td className="px-4 py-3">
                      <div className="flex justify-end gap-1">
                        <Link to={`/subscriptions/${s.id}`} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 hover:text-brand-600 dark:hover:bg-slate-700" title="View">
                          <Eye size={16} />
                        </Link>
                        <Link to={`/subscriptions/${s.id}/edit`} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 hover:text-brand-600 dark:hover:bg-slate-700" title="Edit">
                          <Pencil size={16} />
                        </Link>
                        <button onClick={() => setDeleting(s)} className="rounded-lg p-2 text-slate-500 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-900/30" title="Delete">
                          <Trash2 size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <ConfirmDialog
        open={!!deleting}
        title="Delete subscription?"
        message={`This will permanently delete "${deleting?.service_name}" and its payment history.`}
        onConfirm={handleDelete}
        onCancel={() => setDeleting(null)}
      />
    </div>
  )
}
