import { useCallback, useEffect, useState } from 'react'
import { Plus, Receipt } from 'lucide-react'
import { paymentApi } from '../services/payments'
import { subscriptionApi } from '../services/subscriptions'
import Badge from '../components/common/Badge'
import PaymentForm from '../components/payments/PaymentForm'

export default function PaymentHistory() {
  const [data, setData] = useState({ items: [], total: 0 })
  const [subscriptions, setSubscriptions] = useState([])
  const [subscriptionId, setSubscriptionId] = useState('')
  const [status, setStatus] = useState('')
  const [fromDate, setFromDate] = useState('')
  const [toDate, setToDate] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const fetchPayments = useCallback(async () => {
    setLoading(true)
    try {
      const params = { limit: 200 }
      if (subscriptionId) params.subscription_id = subscriptionId
      if (status) params.status = status
      if (fromDate) params.from_date = fromDate
      if (toDate) params.to_date = toDate
      setData(await paymentApi.list(params))
      setError('')
    } catch {
      setError('Failed to load payments')
    } finally {
      setLoading(false)
    }
  }, [subscriptionId, status, fromDate, toDate])

  useEffect(() => {
    subscriptionApi.list({ limit: 200 }).then((d) => setSubscriptions(d.items)).catch(() => {})
  }, [])
  useEffect(() => { fetchPayments() }, [fetchPayments])

  const handleCreate = async (payload) => {
    setSaving(true)
    try {
      await paymentApi.create(payload)
      setShowForm(false)
      setSuccess('Payment recorded successfully')
      setTimeout(() => setSuccess(''), 3000)
      fetchPayments()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to record payment')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Payment History</h1>
          <p className="text-sm text-slate-500">{data.total} payment{data.total === 1 ? '' : 's'} recorded</p>
        </div>
        <button className="btn-primary" onClick={() => setShowForm((v) => !v)}>
          <Plus size={16} /> Record Payment
        </button>
      </div>

      {showForm && (
        <div className="card p-6">
          <h2 className="mb-4 text-lg font-semibold">Record a payment</h2>
          <PaymentForm onSubmit={handleCreate} loading={saving} />
        </div>
      )}

      {success && <div className="rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300">{success}</div>}
      {error && <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600 dark:bg-red-900/30 dark:text-red-400">{error}</div>}

      <div className="card flex flex-wrap items-center gap-3 p-4">
        <select className="input w-auto" value={subscriptionId} onChange={(e) => setSubscriptionId(e.target.value)}>
          <option value="">All subscriptions</option>
          {subscriptions.map((s) => <option key={s.id} value={s.id}>{s.service_name}</option>)}
        </select>
        <select className="input w-auto" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All statuses</option>
          <option value="paid">Paid</option>
          <option value="pending">Pending</option>
          <option value="failed">Failed</option>
        </select>
        <input type="date" className="input w-auto" value={fromDate} onChange={(e) => setFromDate(e.target.value)} title="From date" />
        <span className="text-slate-400">to</span>
        <input type="date" className="input w-auto" value={toDate} onChange={(e) => setToDate(e.target.value)} title="To date" />
      </div>

      <div className="card overflow-hidden">
        {loading ? (
          <div className="flex justify-center py-16"><div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" /></div>
        ) : data.items.length === 0 ? (
          <div className="py-16 text-center text-slate-500">
            <Receipt size={40} className="mx-auto mb-3 text-slate-300" />
            <p className="font-medium">No payments yet</p>
            <p className="mt-1 text-sm">Record your first subscription payment.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-left text-xs uppercase text-slate-500 dark:border-slate-800">
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3">Subscription</th>
                  <th className="px-4 py-3">Amount</th>
                  <th className="px-4 py-3">Method</th>
                  <th className="px-4 py-3">Reference</th>
                  <th className="px-4 py-3">Status</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((p) => (
                  <tr key={p.id} className="border-b border-slate-100 transition hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/50">
                    <td className="px-4 py-3 text-slate-500">{p.payment_date}</td>
                    <td className="px-4 py-3 font-medium">{p.subscription?.service_name || `#${p.subscription_id}`}</td>
                    <td className="px-4 py-3 font-medium">{p.amount} {p.subscription?.currency || ''}</td>
                    <td className="px-4 py-3 text-slate-500">{p.payment_method || '—'}</td>
                    <td className="px-4 py-3 text-slate-500">{p.transaction_reference || '—'}</td>
                    <td className="px-4 py-3"><Badge status={p.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
