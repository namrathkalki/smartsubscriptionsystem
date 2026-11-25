import { useEffect, useState } from 'react'
import { categoryApi } from '../../services/subscriptions'

const CYCLES = ['weekly', 'monthly', 'quarterly', 'half_yearly', 'yearly']
const STATUSES = ['active', 'paused', 'cancelled']
const CURRENCIES = ['USD', 'EUR', 'INR', 'GBP', 'JPY', 'AUD', 'CAD']

const empty = {
  service_name: '',
  category_id: '',
  description: '',
  amount: '',
  currency: 'USD',
  billing_cycle: 'monthly',
  start_date: new Date().toISOString().slice(0, 10),
  renewal_date: '',
  payment_method: '',
  status: 'active',
  notes: '',
}

export default function SubscriptionForm({ initial, onSubmit, loading }) {
  const [form, setForm] = useState({ ...empty, ...initial })
  const [categories, setCategories] = useState([])
  const [errors, setErrors] = useState({})

  useEffect(() => {
    categoryApi.list().then(setCategories).catch(() => {})
  }, [])

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }))

  const validate = () => {
    const errs = {}
    if (!form.service_name.trim()) errs.service_name = 'Service name is required'
    if (!form.amount || Number(form.amount) <= 0) errs.amount = 'Enter a valid amount'
    if (!form.start_date) errs.start_date = 'Start date is required'
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!validate()) return
    const payload = {
      ...form,
      category_id: form.category_id === '' ? null : Number(form.category_id),
      amount: Number(form.amount),
      renewal_date: form.renewal_date || null,
      description: form.description || null,
      payment_method: form.payment_method || null,
      notes: form.notes || null,
    }
    onSubmit(payload)
  }

  const field = (label, key, props = {}) => (
    <div>
      <label className="label" htmlFor={key}>{label}</label>
      <input id={key} className="input" value={form[key] ?? ''} onChange={set(key)} {...props} />
      {errors[key] && <p className="mt-1 text-xs text-red-500">{errors[key]}</p>}
    </div>
  )

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-2">
        {field('Service name *', 'service_name', { required: true, placeholder: 'Netflix' })}
        <div>
          <label className="label" htmlFor="category_id">Category</label>
          <select id="category_id" className="input" value={form.category_id ?? ''} onChange={set('category_id')}>
            <option value="">None</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </select>
        </div>
        {field('Amount *', 'amount', { type: 'number', step: '0.01', min: '0.01', required: true })}
        <div>
          <label className="label" htmlFor="currency">Currency</label>
          <select id="currency" className="input" value={form.currency} onChange={set('currency')}>
            {CURRENCIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div>
          <label className="label" htmlFor="billing_cycle">Billing cycle</label>
          <select id="billing_cycle" className="input" value={form.billing_cycle} onChange={set('billing_cycle')}>
            {CYCLES.map((c) => <option key={c} value={c} className="capitalize">{c.replace('_', '-')}</option>)}
          </select>
        </div>
        {field('Start date *', 'start_date', { type: 'date', required: true })}
        {field('Next renewal (optional)', 'renewal_date', { type: 'date' })}
        {field('Payment method', 'payment_method', { placeholder: 'Card, UPI, PayPal…' })}
        <div>
          <label className="label" htmlFor="status">Status</label>
          <select id="status" className="input" value={form.status} onChange={set('status')}>
            {STATUSES.map((s) => <option key={s} value={s} className="capitalize">{s}</option>)}
          </select>
        </div>
      </div>

      <div>
        <label className="label" htmlFor="description">Description</label>
        <input id="description" className="input" value={form.description ?? ''} onChange={set('description')} />
      </div>
      <div>
        <label className="label" htmlFor="notes">Notes</label>
        <textarea id="notes" rows={3} className="input" value={form.notes ?? ''} onChange={set('notes')} />
      </div>

      <div className="flex justify-end gap-3 pt-2">
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? 'Saving…' : 'Save subscription'}
        </button>
      </div>
    </form>
  )
}
