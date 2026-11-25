import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

export default function Profile() {
  const { user, updateUser } = useAuth()
  const [profile, setProfile] = useState({ name: user?.name || '', email: user?.email || '' })
  const [passwords, setPasswords] = useState({ current_password: '', new_password: '', confirm: '' })
  const [msg, setMsg] = useState({ type: '', text: '' })
  const [loading, setLoading] = useState(false)

  const setP = (k) => (e) => setProfile((f) => ({ ...f, [k]: e.target.value }))
  const setW = (k) => (e) => setPasswords((f) => ({ ...f, [k]: e.target.value }))

  const flash = (type, text) => { setMsg({ type, text }); setTimeout(() => setMsg({ type: '', text: '' }), 4000) }

  const saveProfile = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const { data } = await api.patch('/auth/me', { name: profile.name, email: profile.email })
      updateUser(data)
      flash('success', 'Profile updated')
    } catch (err) {
      flash('error', err.response?.data?.detail || 'Update failed')
    } finally {
      setLoading(false)
    }
  }

  const changePassword = async (e) => {
    e.preventDefault()
    if (passwords.new_password !== passwords.confirm) {
      flash('error', 'New passwords do not match')
      return
    }
    setLoading(true)
    try {
      await api.patch('/auth/me', {
        current_password: passwords.current_password,
        new_password: passwords.new_password,
      })
      setPasswords({ current_password: '', new_password: '', confirm: '' })
      flash('success', 'Password changed')
    } catch (err) {
      flash('error', err.response?.data?.detail || 'Password change failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">Profile</h1>

      {msg.text && (
        <div className={`rounded-lg px-4 py-3 text-sm ${msg.type === 'success' ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300' : 'bg-red-50 text-red-600 dark:bg-red-900/30 dark:text-red-400'}`}>
          {msg.text}
        </div>
      )}

      <div className="card p-6">
        <h2 className="mb-4 font-semibold">Personal information</h2>
        <form onSubmit={saveProfile} className="space-y-4">
          <div>
            <label className="label">Full name</label>
            <input className="input" required minLength={2} value={profile.name} onChange={setP('name')} />
          </div>
          <div>
            <label className="label">Email</label>
            <input type="email" className="input" required value={profile.email} onChange={setP('email')} />
          </div>
          <div>
            <label className="label">Member since</label>
            <input className="input bg-slate-50 dark:bg-slate-800" value={user ? new Date(user.created_at).toLocaleDateString() : ''} disabled />
          </div>
          <button className="btn-primary" disabled={loading}>Save changes</button>
        </form>
      </div>

      <div className="card p-6">
        <h2 className="mb-4 font-semibold">Change password</h2>
        <form onSubmit={changePassword} className="space-y-4">
          <div>
            <label className="label">Current password</label>
            <input type="password" className="input" required value={passwords.current_password} onChange={setW('current_password')} />
          </div>
          <div>
            <label className="label">New password</label>
            <input type="password" className="input" required minLength={8} value={passwords.new_password} onChange={setW('new_password')} />
          </div>
          <div>
            <label className="label">Confirm new password</label>
            <input type="password" className="input" required value={passwords.confirm} onChange={setW('confirm')} />
          </div>
          <button className="btn-primary" disabled={loading}>Update password</button>
        </form>
      </div>
    </div>
  )
}
