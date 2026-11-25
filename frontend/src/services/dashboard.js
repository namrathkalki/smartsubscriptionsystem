import api from './api'

export const dashboardApi = {
  summary: () => api.get('/dashboard/summary').then((r) => r.data),
  expenses: (months = 12) => api.get('/dashboard/expenses', { params: { months } }).then((r) => r.data),
  upcomingRenewals: (days = 30) => api.get('/dashboard/upcoming-renewals', { params: { days } }).then((r) => r.data),
}

export const analyticsApi = {
  monthly: (months = 12) => api.get('/analytics/monthly', { params: { months } }).then((r) => r.data),
  yearly: (years = 5) => api.get('/analytics/yearly', { params: { years } }).then((r) => r.data),
  categories: () => api.get('/analytics/categories').then((r) => r.data),
  subscriptions: () => api.get('/analytics/subscriptions').then((r) => r.data),
  exportCsv: () => api.get('/analytics/export', { responseType: 'blob' }).then((r) => r.data),
}
