import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000',
  timeout: 30000, // 30 seconds timeout
});

// Request interceptor to add auth token if available
api.interceptors.request.use(
  (config) => {
    // In a real app, you would get the auth token from storage/context
    // const token = localStorage.getItem('authToken');
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle common errors
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle common error cases
    if (error.response?.status === 401) {
      // Handle unauthorized access
      console.error('Unauthorized access - redirect to login');
      // In a real app: redirect to login page
    } else if (error.response?.status >= 500) {
      // Handle server errors
      console.error('Server error occurred');
    }

    return Promise.reject(error);
  }
);

// API methods for chat functionality
export const chatApi = {
  sendMessage: async (message, conversationId = null, userId = 1) => {
    try {
      const response = await api.post('/api/v1/chat/', {
        message,
        conversation_id: conversationId,
        user_id: userId
      });
      return response.data;
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  },

  getConversation: async (conversationId, userId = 1) => {
    try {
      const response = await api.get(`/api/v1/chat/${conversationId}?user_id=${userId}`);
      return response.data;
    } catch (error) {
      console.error('Error getting conversation:', error);
      throw error;
    }
  },

  getUserConversations: async (userId = 1) => {
    try {
      const response = await api.get(`/api/v1/chat/user/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Error getting user conversations:', error);
      throw error;
    }
  }
};

// API methods for todo operations (if needed separately from chat)
export const todoApi = {
  getTasks: async (statusFilter = null, priorityFilter = null) => {
    try {
      const params = {};
      if (statusFilter) params.status_filter = statusFilter;
      if (priorityFilter) params.priority_filter = priorityFilter;

      const response = await api.post('/api/v1/chat/', {
        message: `List tasks${statusFilter ? ` with status ${statusFilter}` : ''}${priorityFilter ? ` with priority ${priorityFilter}` : ''}`,
        user_id: 1
      });
      return response.data;
    } catch (error) {
      console.error('Error getting tasks:', error);
      throw error;
    }
  }
};

export default api;