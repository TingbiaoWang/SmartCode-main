import { api } from './client';

export const courseApi = {
  lessons: () => api.get('/api/course/lessons'),
  ask: (payload) => api.post('/api/course/ask', payload),
};
