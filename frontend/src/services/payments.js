import api from './api'

export const paymentApi = {
  list: (params = {}) => api.get('/payments', { params }).then((r) => r.data),
  create: (data) => api.post('/payments', data).then((r) => r.data),
  get: (id) => api.get(`/payments/${id}`).then((r) => r.data),
  monthlySummary: (months = 6) =>
    api.get('/payments/summary/monthly', { params: { months } }).then((r) => r.data),
}

export const notificationApi = {
  list: (params = {}) => api.get('/notifications', { params }).then((r) => r.data),
  unreadCount: () => api.get('/notifications/unread-count').then((r) => r.data),
  markRead: (id) => api.patch(`/notifications/${id}/read`).then((r) => r.data),
}
