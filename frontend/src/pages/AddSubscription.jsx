import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { subscriptionApi } from '../services/subscriptions'
import SubscriptionForm from '../components/subscriptions/SubscriptionForm'

export default function AddSubscription() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (payload) => {
    setLoading(true)
    setError('')
    try {
      const created = await subscriptionApi.create(payload)
      navigate(`/subscriptions/${created.id}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create subscription')
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <h1 className="text-2xl font-bold">Add Subscription</h1>
      {error && <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600 dark:bg-red-900/30 dark:text-red-400">{error}</div>}
      <div className="card p-6">
        <SubscriptionForm onSubmit={handleSubmit} loading={loading} />
      </div>
    </div>
  )
}
