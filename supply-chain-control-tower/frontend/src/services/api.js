import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const fetchKpis = async () => {
  const response = await api.get('/kpis');
  return response.data;
};

export const fetchKpisWithFilters = async ({ month, day, year }) => {
  const response = await api.get('/kpis', {
    params: {
      month: month || undefined,
      day: day || undefined,
      year: year || undefined,
    },
  });
  return response.data;
};

export const fetchIssues = async ({ month, day, year }) => {
  const response = await api.get('/issues', {
    params: {
      month: month || undefined,
      day: day || undefined,
      year: year || undefined,
    },
  });
  return response.data.items || [];
};

export const fetchTrendChart = async ({ month, day, year }) => {
  const response = await api.get('/charts/trend', {
    params: {
      month: month || undefined,
      day: day || undefined,
      year: year || undefined,
    },
  });
  return response.data.items || [];
};

export const fetchStatusChart = async ({ month, day, year }) => {
  const response = await api.get('/charts/status', {
    params: {
      month: month || undefined,
      day: day || undefined,
      year: year || undefined,
    },
  });
  return response.data.items || [];
};

export const investigateIssue = async (payload = {}) => {
  const response = await api.post('/investigate', payload);
  return response.data;
};
