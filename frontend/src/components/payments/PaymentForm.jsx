import { useEffect, useState } from 'react'
import { subscriptionApi } from '../../services/subscriptions'

const STATUSES = ['paid', 'pending', 'failed']

export default function PaymentForm({ onSubmit, loading }) {
  const [subscriptions, setSubscriptions] = useState([])
  const [form, setForm] = useState({
    subscription_id: '',
    amount: '',
    payment_date: new Date().toISOString().slice(0, 10),
    payment_method: '',
    status: 'paid',
    transaction_reference: '',
  })
  const [errors, setErrors] = useState({})

  useEffect(() => {
    subscriptionApi.list({ limit: 200 }).then((d) => setSubscriptions(d.items)).catch(() => {})
  }, [])

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }))

  // Auto-fill amount when subscription is picked
  const handleSubChange = (e) => {
    const id = e.target.value
    const sub = subscriptions.find((s) => String(s.id) === id)
    setForm((f) => ({ ...f, subscription_id: id, amount: sub ? String(sub.amount) : f.amount }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    const errs = {}
    if (!form.subscription_id) errs.subscription_id = 'Select a subscription'
    if (!form.amount || Number(form.amount) <= 0) errs.amount = 'Enter a valid amount'
    if (!form.payment_date) errs.payment_date = 'Payment date is required'
    setErrors(errs)
    if (Object.keys(errs).length) return
    onSubmit({
      ...form,
      subscription_id: Number(form.subscription_id),
      amount: Number(form.amount),
      payment_method: form.payment_method || null,
      transaction_reference: form.transaction_reference || null,
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="label" htmlFor="subscription_id">Subscription *</label>
        <select id="subscription_id" className="input" value={form.subscription_id} onChange={handleSubChange}>
          <option value="">Select subscription…</option>
          {subscriptions.map((s) => (
            <option key={s.id} value={s.id}>{s.service_name} — {s.amount} {s.currency}</option>
          ))}
        </select>
        {errors.subscription_id && <p className="mt-1 text-xs text-red-500">{errors.subscription_id}</p>}
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label className="label" htmlFor="amount">Amount *</label>
          <input id="amount" type="number" step="0.01" min="0.01" className="input"
            value={form.amount} onChange={set('amount')} />
          {errors.amount && <p className="mt-1 text-xs text-red-500">{errors.amount}</p>}
        </div>
        <div>
          <label className="label" htmlFor="payment_date">Payment date *</label>
          <input id="payment_date" type="date" className="input"
            value={form.payment_date} onChange={set('payment_date')} />
          {errors.payment_date && <p className="mt-1 text-xs text-red-500">{errors.payment_date}</p>}
        </div>
        <div>
          <label className="label" htmlFor="payment_method">Payment method</label>
          <input id="payment_method" className="input" value={form.payment_method}
            onChange={set('payment_method')} placeholder="Card, UPI, PayPal…" />
        </div>
        <div>
          <label className="label" htmlFor="status">Status</label>
          <select id="status" className="input" value={form.status} onChange={set('status')}>
            {STATUSES.map((s) => <option key={s} value={s} className="capitalize">{s}</option>)}
          </select>
        </div>
        <div className="sm:col-span-2">
          <label className="label" htmlFor="transaction_reference">Transaction reference</label>
          <input id="transaction_reference" className="input" value={form.transaction_reference}
            onChange={set('transaction_reference')} placeholder="Optional reference / UTR / receipt no." />
        </div>
      </div>
      <div className="flex justify-end gap-3 pt-2">
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? 'Saving…' : 'Record payment'}
        </button>
      </div>
    </form>
  )
}
