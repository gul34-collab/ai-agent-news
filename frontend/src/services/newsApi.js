import apiClient from './api';

export const newsApi = {
  getLatestNews: async (pageSize = 20) => {
    return await apiClient.get('/news/latest', {
      params: { pageSize },
    });
  },

  searchNews: async (query, pageSize = 20, page = 1) => {
    return await apiClient.get('/news/search', {
      params: { q: query, pageSize, page },
    });
  },

  getCategoryNews: async (category, pageSize = 20) => {
    return await apiClient.get(`/news/category/${encodeURIComponent(category)}`, {
      params: { pageSize },
    });
  },
};
