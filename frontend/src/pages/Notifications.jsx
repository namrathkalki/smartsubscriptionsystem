import { useCallback, useEffect, useState } from 'react'
import { BellOff, CheckCheck } from 'lucide-react'
import { notificationApi } from '../services/payments'

export default function Notifications() {
  const [items, setItems] = useState([])
  const [unreadOnly, setUnreadOnly] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchNotifications = useCallback(async () => {
    setLoading(true)
    try {
      setItems(await notificationApi.list({ unread_only: unreadOnly, limit: 100 }))
      setError('')
    } catch {
      setError('Failed to load notifications')
    } finally {
      setLoading(false)
    }
  }, [unreadOnly])

  useEffect(() => { fetchNotifications() }, [fetchNotifications])

  const markRead = async (n) => {
    if (n.status === 'read') return
    try {
      await notificationApi.markRead(n.id)
      setItems((list) =>
        unreadOnly ? list.filter((x) => x.id !== n.id) : list.map((x) => (x.id === n.id ? { ...x, status: 'read' } : x))
      )
    } catch { /* ignore */ }
  }

  const markAllRead = async () => {
    const unread = items.filter((n) => n.status === 'unread')
    await Promise.allSettled(unread.map((n) => notificationApi.markRead(n.id)))
    fetchNotifications()
  }

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Notifications</h1>
        <div className="flex items-center gap-2">
          <label className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
            <input type="checkbox" checked={unreadOnly} onChange={(e) => setUnreadOnly(e.target.checked)} className="h-4 w-4 rounded border-slate-300 text-brand-600" />
            Unread only
          </label>
          <button className="btn-secondary" onClick={markAllRead}>
            <CheckCheck size={16} /> Mark all read
          </button>
        </div>
      </div>

      {error && <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600 dark:bg-red-900/30 dark:text-red-400">{error}</div>}

      <div className="space-y-3">
        {loading ? (
          <div className="flex justify-center py-16"><div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" /></div>
        ) : items.length === 0 ? (
          <div className="card py-16 text-center text-slate-500">
            <BellOff size={40} className="mx-auto mb-3 text-slate-300" />
            <p className="font-medium">{unreadOnly ? 'No unread notifications' : 'No notifications yet'}</p>
            <p className="mt-1 text-sm">Renewal reminders will appear here.</p>
          </div>
        ) : (
          items.map((n) => (
            <button
              key={n.id}
              onClick={() => markRead(n)}
              className={`card w-full p-4 text-left transition hover:shadow-md ${n.status === 'unread' ? 'border-l-4 border-l-brand-500' : 'opacity-70'}`}
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className={`text-sm font-semibold ${n.status === 'unread' ? 'text-slate-900 dark:text-white' : 'text-slate-500'}`}>
                    {n.title}
                  </p>
                  <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{n.message}</p>
                </div>
                <div className="shrink-0 text-right text-xs text-slate-400">
                  <p>{new Date(n.created_at).toLocaleDateString()}</p>
                  <p>{new Date(n.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</p>
                </div>
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  )
}
