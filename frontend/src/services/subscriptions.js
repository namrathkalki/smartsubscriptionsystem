import api from './api'

export const subscriptionApi = {
  list: (params = {}) => api.get('/subscriptions', { params }).then((r) => r.data),
  get: (id) => api.get(`/subscriptions/${id}`).then((r) => r.data),
  create: (data) => api.post('/subscriptions', data).then((r) => r.data),
  update: (id, data) => api.put(`/subscriptions/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/subscriptions/${id}`),
}

export const categoryApi = {
  list: () => api.get('/categories').then((r) => r.data),
  create: (data) => api.post('/categories', data).then((r) => r.data),
}
