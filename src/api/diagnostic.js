import { api } from './client';

export const diagnosticApi = {
  questions: () => api.get('/api/diagnostic/questions'),
  submit: (items) => api.post('/api/diagnostic', { items }),

  // GET /api/diagnostic/last — most recent completed diagnostic for the current user
  last: () => api.get('/api/diagnostic/last'),
};
