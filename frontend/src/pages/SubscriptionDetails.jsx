import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, Pencil, Trash2 } from 'lucide-react'
import { subscriptionApi } from '../services/subscriptions'
import Badge from '../components/common/Badge'
import ConfirmDialog from '../components/common/ConfirmDialog'

const CYCLE_LABELS = {
  weekly: 'Weekly', monthly: 'Monthly', quarterly: 'Quarterly',
  half_yearly: 'Half-yearly', yearly: 'Yearly',
}

function Row({ label, value }) {
  return (
    <div className="flex justify-between border-b border-slate-100 py-2.5 last:border-0 dark:border-slate-800">
      <span className="text-sm text-slate-500">{label}</span>
      <span className="text-sm font-medium">{value || '—'}</span>
    </div>
  )
}

export default function SubscriptionDetails() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [sub, setSub] = useState(null)
  const [loading, setLoading] = useState(true)
  const [confirmDelete, setConfirmDelete] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    subscriptionApi.get(id)
      .then(setSub)
      .catch(() => setError('Subscription not found'))
      .finally(() => setLoading(false))
  }, [id])

  const handleDelete = async () => {
    try {
      await subscriptionApi.remove(id)
      navigate('/subscriptions')
    } catch {
      setError('Failed to delete subscription')
      setConfirmDelete(false)
    }
  }

  if (loading) {
    return <div className="flex justify-center py-20"><div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" /></div>
  }
  if (!sub) return <div className="py-20 text-center text-red-500">{error || 'Subscription not found'}</div>

  const daysUntil = Math.ceil((new Date(sub.renewal_date) - new Date()) / 86400000)

  return (
    <div className="mx-auto max-w-2xl space-y-4">
      <Link to="/subscriptions" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-brand-600">
        <ArrowLeft size={16} /> Back to subscriptions
      </Link>

      <div className="card p-6">
        <div className="mb-4 flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold">{sub.service_name}</h1>
            <div className="mt-1 flex items-center gap-2">
              <Badge status={sub.status} />
              {sub.category && <span className="text-sm text-slate-500">{sub.category.name}</span>}
            </div>
          </div>
          <div className="flex gap-2">
            <Link to={`/subscriptions/${id}/edit`} className="btn-secondary"><Pencil size={16} /> Edit</Link>
            <button onClick={() => setConfirmDelete(true)} className="btn-danger"><Trash2 size={16} /></button>
          </div>
        </div>

        {daysUntil <= 7 && sub.status === 'active' && (
          <div className="mb-4 rounded-lg bg-amber-50 px-4 py-3 text-sm text-amber-700 dark:bg-amber-900/30 dark:text-amber-300">
            Renews in {daysUntil} day{daysUntil === 1 ? '' : 's'} — {sub.renewal_date}
          </div>
        )}

        <Row label="Amount" value={`${sub.amount} ${sub.currency}`} />
        <Row label="Billing cycle" value={CYCLE_LABELS[sub.billing_cycle]} />
        <Row label="Start date" value={sub.start_date} />
        <Row label="Next renewal" value={sub.renewal_date} />
        <Row label="Payment method" value={sub.payment_method} />
        <Row label="Description" value={sub.description} />
        <Row label="Notes" value={sub.notes} />
        <Row label="Created" value={new Date(sub.created_at).toLocaleDateString()} />
      </div>

      <ConfirmDialog
        open={confirmDelete}
        title="Delete subscription?"
        message={`This will permanently delete "${sub.service_name}" and its payment history.`}
        onConfirm={handleDelete}
        onCancel={() => setConfirmDelete(false)}
      />
    </div>
  )
}
