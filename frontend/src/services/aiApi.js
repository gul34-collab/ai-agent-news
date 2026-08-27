import apiClient from './api';

export const aiApi = {
  sendChatMessage: async (message, history = []) => {
    return await apiClient.post('/ai/chat', {
      message,
      history,
    });
  },

  summarizeArticle: async ({ title, description, content, url }) => {
    return await apiClient.post('/ai/summary', {
      title,
      description,
      content,
      url,
    });
  },
};
