import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { subscriptionApi } from '../services/subscriptions'
import SubscriptionForm from '../components/subscriptions/SubscriptionForm'

export default function EditSubscription() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [initial, setInitial] = useState(null)
  const [loading, setLoading] = useState(false)
  const [fetching, setFetching] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    subscriptionApi.get(id)
      .then(setInitial)
      .catch(() => setError('Subscription not found'))
      .finally(() => setFetching(false))
  }, [id])

  const handleSubmit = async (payload) => {
    setLoading(true)
    setError('')
    try {
      await subscriptionApi.update(id, payload)
      navigate(`/subscriptions/${id}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update subscription')
      setLoading(false)
    }
  }

  if (fetching) {
    return <div className="flex justify-center py-20"><div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" /></div>
  }
  if (!initial) return <div className="py-20 text-center text-red-500">{error || 'Subscription not found'}</div>

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <h1 className="text-2xl font-bold">Edit Subscription</h1>
      {error && <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600 dark:bg-red-900/30 dark:text-red-400">{error}</div>}
      <div className="card p-6">
        <SubscriptionForm initial={initial} onSubmit={handleSubmit} loading={loading} />
      </div>
    </div>
  )
}
