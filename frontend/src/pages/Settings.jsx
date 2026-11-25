import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'
import api from '../services/api'

const REMINDER_OPTIONS = [
  { days: 1, label: '1 day before' },
  { days: 3, label: '3 days before' },
  { days: 7, label: '7 days before' },
]

const CURRENCIES = ['USD', 'EUR', 'INR', 'GBP', 'JPY', 'AUD', 'CAD']

export default function Settings() {
  const { user, updateUser } = useAuth()
  const { dark, toggle } = useTheme()
  const [currency, setCurrency] = useState(user?.currency_preference || 'USD')
  const [reminders, setReminders] = useState(
    (user?.reminder_days || '1,3,7').split(',').map(Number).filter(Boolean)
  )
  const [msg, setMsg] = useState({ type: '', text: '' })
  const [loading, setLoading] = useState(false)

  const toggleReminder = (d) => {
    setReminders((r) => (r.includes(d) ? r.filter((x) => x !== d) : [...r, d].sort()))
  }

  const flash = (type, text) => { setMsg({ type, text }); setTimeout(() => setMsg({ type: '', text: '' }), 4000) }

  const save = async () => {
    if (reminders.length === 0) {
      flash('error', 'Select at least one reminder day')
      return
    }
    setLoading(true)
    try {
      const { data } = await api.patch('/auth/me', {
        currency_preference: currency,
        reminder_days: reminders.join(','),
      })
      updateUser(data)
      flash('success', 'Settings saved')
    } catch (err) {
      flash('error', err.response?.data?.detail || 'Failed to save settings')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>

      {msg.text && (
        <div className={`rounded-lg px-4 py-3 text-sm ${msg.type === 'success' ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300' : 'bg-red-50 text-red-600 dark:bg-red-900/30 dark:text-red-400'}`}>
          {msg.text}
        </div>
      )}

      <div className="card p-6">
        <h2 className="mb-4 font-semibold">Preferences</h2>
        <div className="space-y-5">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium">Dark mode</p>
              <p className="text-xs text-slate-400">Toggle the interface theme</p>
            </div>
            <button onClick={toggle} className={`relative h-6 w-11 rounded-full transition ${dark ? 'bg-brand-600' : 'bg-slate-300 dark:bg-slate-700'}`}>
              <span className={`absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition-all ${dark ? 'left-[22px]' : 'left-0.5'}`} />
            </button>
          </div>

          <div>
            <label className="label">Preferred currency</label>
            <select className="input w-auto" value={currency} onChange={(e) => setCurrency(e.target.value)}>
              {CURRENCIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>

          <div>
            <p className="mb-2 text-sm font-medium">Renewal reminders</p>
            <p className="mb-3 text-xs text-slate-400">Get notified (in-app + email) before renewals</p>
            <div className="flex flex-wrap gap-4">
              {REMINDER_OPTIONS.map(({ days, label }) => (
                <label key={days} className="flex items-center gap-2 text-sm">
                  <input
                    type="checkbox"
                    checked={reminders.includes(days)}
                    onChange={() => toggleReminder(days)}
                    className="h-4 w-4 rounded border-slate-300 text-brand-600"
                  />
                  {label}
                </label>
              ))}
            </div>
          </div>
        </div>
        <button className="btn-primary mt-6" onClick={save} disabled={loading}>
          {loading ? 'Saving…' : 'Save settings'}
        </button>
      </div>
    </div>
  )
}
