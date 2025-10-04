import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://34.42.158.73:8005/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 90000, // Increased to 90 seconds for scan operations
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor with retry logic
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    } else if (error.response?.status === 404) {
      // Handle 404 errors - don't retry, just reject with a specific error
      const notFoundError = new Error('Resource not found');
      notFoundError.status = 404;
      notFoundError.isNotFound = true;
      notFoundError.shouldRetry = false; // Don't retry 404s
      return Promise.reject(notFoundError);
    } else if (error.response?.status >= 500) {
      // Handle server errors - mark as retryable but with backoff
      error.shouldRetry = true;
      error.retryCount = error.retryCount || 0;
    } else if (error.code === 'NETWORK_ERROR') {
      // Handle network errors - mark as retryable
      error.shouldRetry = true;
      error.retryCount = error.retryCount || 0;
    } else if (error.code === 'ECONNABORTED') {
      // Handle timeout errors - don't retry, they indicate network issues
      error.shouldRetry = false;
    } else {
      // Other errors - don't retry
      error.shouldRetry = false;
    }
    return Promise.reject(error);
  }
);

// Retry mechanism with exponential backoff
const retryWithBackoff = async (apiCall, maxRetries = 2, baseDelay = 1000) => {
  let lastError;
  
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      return await apiCall();
    } catch (error) {
      lastError = error;
      
      // Don't retry if error is not retryable or we've exceeded max retries
      if (!error.shouldRetry || attempt === maxRetries) {
        throw error;
      }
      
      // Calculate delay with exponential backoff
      const delay = baseDelay * Math.pow(2, attempt);
      console.warn(`API call failed, retrying in ${delay}ms (attempt ${attempt + 1}/${maxRetries + 1})`, error.message);
      
      await new Promise(resolve => setTimeout(resolve, delay));
    }
  }
  
  throw lastError;
};

export const useApi = () => {
  // Generic API methods with retry logic
  const get = async (url, params = {}) => {
    return retryWithBackoff(() => api.get(url, { params }).then(response => response.data));
  };

  const post = async (url, data = null, params = {}) => {
    return retryWithBackoff(() => api.post(url, data, { params }).then(response => response.data));
  };

  const put = async (url, data = null, params = {}) => {
    return retryWithBackoff(() => api.put(url, data, { params }).then(response => response.data));
  };

  const del = async (url, params = {}) => {
    return retryWithBackoff(() => api.delete(url, { params }).then(response => response.data));
  };

  // Agents API
  const getAgents = async (params = {}) => {
    return retryWithBackoff(() => api.get('/agents/', { params }).then(response => response.data));
  };

  const getAgent = async (id) => {
    return retryWithBackoff(() => api.get(`/agents/${id}`).then(response => response.data));
  };

  const getAgentStats = async () => {
    return retryWithBackoff(() => api.get('/agents/stats/summary/').then(response => response.data));
  };

  const getAgentActivity = async (hours = 24) => {
    return retryWithBackoff(() => api.get('/agents/stats/activity/', { params: { hours } }).then(response => response.data));
  };

  const deleteAgent = async (id) => {
    const response = await api.delete(`/agents/${id}`);
    return response.data;
  };

  const updateAgentStatus = async (id, status) => {
    const response = await api.put(`/agents/${id}/status`, null, { params: { status } });
    return response.data;
  };

  // Models API
  const getModels = async (params = {}) => {
    return retryWithBackoff(() => api.get('/models/', { params }).then(response => response.data));
  };

  const getModel = async (id) => {
    return retryWithBackoff(() => api.get(`/models/${id}`).then(response => response.data));
  };

  const getModelStats = async () => {
    return retryWithBackoff(() => api.get('/models/stats/summary/').then(response => response.data));
  };

  const getModelUsage = async (hours = 24) => {
    return retryWithBackoff(() => api.get('/models/stats/usage/', { params: { hours } }).then(response => response.data));
  };

  const getModelProviders = async () => {
    return retryWithBackoff(() => api.get('/models/providers/').then(response => response.data));
  };

  const getModelTypes = async () => {
    return retryWithBackoff(() => api.get('/models/types/').then(response => response.data));
  };

  const deleteModel = async (id) => {
    const response = await api.delete(`/models/${id}`);
    return response.data;
  };

  const updateModelUsage = async (id, usageStats) => {
    const response = await api.put(`/models/${id}/usage`, usageStats);
    return response.data;
  };

  // System API
  const getHealth = async () => {
    const response = await api.get('/health');
    return response.data;
  };

  const getMetrics = async () => {
    const response = await api.get('/metrics');
    return response.data;
  };

  const triggerScan = async (scannerTypes = null, useCelery = true, timeout = 90) => {
    const params = {
      ...(scannerTypes ? { scanner_types: scannerTypes } : {}),
      use_celery: useCelery,
      timeout: timeout,
      create_session: true
    };
    const response = await api.post('/scan/trigger', null, { params });
    return response.data;
  };

  // Monitoring API
  const getTaskStatus = async (taskId) => {
    const response = await api.get(`/tasks/${taskId}`);
    return response.data;
  };

  const getCeleryWorkers = async () => {
    return retryWithBackoff(() => api.get('/workers/').then(response => response.data));
  };

  const getWorkerStats = async () => {
    return retryWithBackoff(() => api.get('/workers/stats/summary/').then(response => response.data));
  };

  const getWorkerActivity = async (hours = 24) => {
    return retryWithBackoff(() => api.get('/workers/activity/', { params: { hours } }).then(response => response.data));
  };

  const getDiscoverySessions = async (params = {}) => {
    return retryWithBackoff(() => api.get('/discovery-sessions/', { params }).then(response => response.data));
  };

  const getTaskLogs = async (params = {}) => {
    return retryWithBackoff(() => api.get('/task-logs/', { params }).then(response => response.data));
  };

  // Consolidated Monitoring API (Scatter & Gather Pattern)
  const getMonitoringDashboard = async () => {
    return retryWithBackoff(() => api.get('/monitoring/dashboard').then(response => response.data));
  };

  // Configuration API
  const getScannerConfigs = async () => {
    const response = await api.get('/config/scanners/');
    return response.data;
  };

  const updateScannerConfig = async (scannerType, config) => {
    const response = await api.put(`/config/scanners/${scannerType}/`, config);
    return response.data;
  };

  return {
    // Generic methods
    get,
    post,
    put,
    delete: del,
    
    // Agents
    getAgents,
    getAgent,
    getAgentStats,
    getAgentActivity,
    deleteAgent,
    updateAgentStatus,
    
    // Models
    getModels,
    getModel,
    getModelStats,
    getModelUsage,
    getModelProviders,
    getModelTypes,
    deleteModel,
    updateModelUsage,
    
    // System
    getHealth,
    getMetrics,
    triggerScan,
    
    // Monitoring
    getTaskStatus,
    getCeleryWorkers,
    getWorkerStats,
    getWorkerActivity,
    getDiscoverySessions,
    getTaskLogs,
    getMonitoringDashboard,
    
    // Configuration
    getScannerConfigs,
    updateScannerConfig,

    // Scan execution details
    getScanExecutionLogs: async (sessionId) => {
      const response = await api.get(`/scan-execution-logs/${sessionId}`);
      return response.data;
    },

    getScanExecutionSummary: async (sessionId) => {
      const response = await api.get(`/scan-execution-summary/${sessionId}`);
      return response.data;
    },
  };
};

export default api;
