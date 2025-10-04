import { useState, useEffect, useCallback, useRef } from 'react';
import { useApi } from '../services/api';

/**
 * Custom hook for managing data refresh with intelligent strategies
 * @param {Function} fetchFunction - Function to fetch data
 * @param {Object} options - Configuration options
 * @returns {Object} - Data, loading state, error state, and refresh function
 */
export const useDataRefresh = (fetchFunction, options = {}) => {
  const {
    initialRefreshInterval = 30000, // 30 seconds default
    maxRefreshInterval = 300000,    // 5 minutes max
    minRefreshInterval = 5000,      // 5 seconds min
    backoffMultiplier = 1.5,        // Increase interval on errors
    maxRetries = 3,
    enableAutoRefresh = false,      // Disabled by default - enable explicitly when needed
    refreshOnFocus = false,         // Disabled by default
    refreshOnVisibilityChange = false // Disabled by default
  } = options;

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);
  
  const refreshIntervalRef = useRef(initialRefreshInterval);
  const retryCountRef = useRef(0);
  const intervalRef = useRef(null);
  const isMountedRef = useRef(true);
  const fetchFunctionRef = useRef(fetchFunction);
  const hasInitialized = useRef(false); // Prevent double calls in StrictMode

  // Update ref when fetchFunction changes
  useEffect(() => {
    fetchFunctionRef.current = fetchFunction;
  }, [fetchFunction]);

  const refresh = useCallback(async () => {
    if (!isMountedRef.current) return;

    try {
      setLoading(true);
      setError(null);
      const result = await fetchFunctionRef.current();
      
      if (isMountedRef.current) {
        setData(result);
        setLastUpdated(new Date());
        retryCountRef.current = 0;
        refreshIntervalRef.current = initialRefreshInterval;
      }
    } catch (err) {
      if (isMountedRef.current) {
        setError(err);
        retryCountRef.current += 1;
        
        if (retryCountRef.current < maxRetries) {
          refreshIntervalRef.current = Math.min(
            refreshIntervalRef.current * backoffMultiplier,
            maxRefreshInterval
          );
        } else {
          refreshIntervalRef.current = maxRefreshInterval;
        }
      }
    } finally {
      if (isMountedRef.current) {
        setLoading(false);
      }
    }
  }, [fetchFunction, initialRefreshInterval, maxRefreshInterval, backoffMultiplier, maxRetries]);


  // Handle page focus/visibility changes
  useEffect(() => {
    if (!refreshOnFocus && !refreshOnVisibilityChange) return;

    const handleFocus = () => {
      if (refreshOnFocus && document.hasFocus()) {
        refresh();
      }
    };

    const handleVisibilityChange = () => {
      if (refreshOnVisibilityChange && !document.hidden) {
        refresh();
      }
    };

    window.addEventListener('focus', handleFocus);
    document.addEventListener('visibilitychange', handleVisibilityChange);

    return () => {
      window.removeEventListener('focus', handleFocus);
      document.removeEventListener('visibilitychange', handleVisibilityChange);
    };
  }, [refresh, refreshOnFocus, refreshOnVisibilityChange]);

  // Initial fetch and auto-refresh setup
  useEffect(() => {
    console.log('🚀 useDataRefresh: useEffect triggered');
    
    // Prevent double calls in React.StrictMode (development only)
    if (hasInitialized.current) {
      console.log('⚠️ useDataRefresh: Skipping duplicate call in StrictMode');
      return;
    }
    hasInitialized.current = true;
    
    isMountedRef.current = true;
    
    // Initial data fetch
    const initialFetch = async () => {
      try {
        setLoading(true);
        setError(null);
        const result = await fetchFunctionRef.current();
        
        if (isMountedRef.current) {
          setData(result);
          setLastUpdated(new Date());
          retryCountRef.current = 0;
        }
      } catch (err) {
        if (isMountedRef.current) {
          setError(err);
        }
      } finally {
        if (isMountedRef.current) {
          setLoading(false);
        }
      }
    };
    
    initialFetch();
    
    // Start auto-refresh if enabled
    if (enableAutoRefresh && refreshIntervalRef.current > 0) {
      intervalRef.current = setInterval(async () => {
        if (isMountedRef.current) {
          try {
            const result = await fetchFunctionRef.current();
            if (isMountedRef.current) {
              setData(result);
              setLastUpdated(new Date());
              retryCountRef.current = 0;
              refreshIntervalRef.current = initialRefreshInterval;
            }
          } catch (err) {
            if (isMountedRef.current) {
              setError(err);
              retryCountRef.current += 1;
              
              if (retryCountRef.current < maxRetries) {
                refreshIntervalRef.current = Math.min(
                  refreshIntervalRef.current * backoffMultiplier,
                  maxRefreshInterval
                );
              } else {
                refreshIntervalRef.current = maxRefreshInterval;
              }
            }
          }
        }
      }, refreshIntervalRef.current);
    }

    return () => {
      isMountedRef.current = false;
      hasInitialized.current = false; // Reset for next mount
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
    };
  }, [enableAutoRefresh, initialRefreshInterval]);

  return {
    data,
    loading,
    error,
    lastUpdated,
    refresh,
    refreshInterval: refreshIntervalRef.current,
    retryCount: retryCountRef.current
  };
};

/**
 * Hook for dashboard data with optimized refresh strategy
 */
export const useDashboardData = () => {
  const api = useApi();

  const fetchAllData = useCallback(async () => {
    console.log('🔄 useDashboardData: Starting fetchAllData...');
    const [agents, models, workers, discoverySessions] = await Promise.allSettled([
      api.getAgents({ limit: 10 }), // Keep limit for recent agents display
      api.getModels({ limit: 10 }), // Keep limit for recent models display
      api.getCeleryWorkers(),
      api.getDiscoverySessions({ limit: 100 }) // Increased to 100 to match backend
    ]);

    // Get total counts for dashboard metrics from stats endpoints
    const [agentStats, modelStats] = await Promise.allSettled([
      api.get('/agents/stats/summary'), // Get total count from database
      api.get('/models/stats/summary')  // Get total count from database
    ]);

    console.log('✅ useDashboardData: fetchAllData completed');
    const totalAgentsCount = agentStats.status === 'fulfilled' ? agentStats.value.total_agents : 0;
    const totalModelsCount = modelStats.status === 'fulfilled' ? modelStats.value.total_models : 0;
    console.log('📊 Dashboard totals - Agents:', totalAgentsCount, 'Models:', totalModelsCount);
    
    return {
      agents: agents.status === 'fulfilled' ? agents.value : [],
      models: models.status === 'fulfilled' ? models.value : [],
      workers: workers.status === 'fulfilled' ? workers.value : [],
      discoverySessions: discoverySessions.status === 'fulfilled' ? (discoverySessions.value.sessions || discoverySessions.value) : [],
      totalAgents: totalAgentsCount,
      totalModels: totalModelsCount
    };
  }, [api]);

  return useDataRefresh(fetchAllData, {
    initialRefreshInterval: 30000, // 30 seconds
    maxRefreshInterval: 120000,    // 2 minutes
    // Auto-refresh is disabled by default, no need to specify
  });
};

/**
 * Hook for worker data with frequent updates
 */
export const useWorkerData = () => {
  const api = useApi();

  const fetchWorkerData = useCallback(async () => {
    const [workers, stats, activity] = await Promise.allSettled([
      api.getCeleryWorkers(),
      api.getWorkerStats(),
      api.getWorkerActivity(24)
    ]);

    return {
      workers: workers.status === 'fulfilled' ? workers.value : [],
      stats: stats.status === 'fulfilled' ? stats.value : null,
      activity: activity.status === 'fulfilled' ? activity.value : null
    };
  }, [api]);

  return useDataRefresh(fetchWorkerData, {
    initialRefreshInterval: 10000, // 10 seconds for workers
    maxRefreshInterval: 60000,     // 1 minute max
    enableAutoRefresh: true,       // Enable auto-refresh for workers (real-time monitoring)
    refreshOnFocus: true           // Enable refresh on focus for workers
  });
};

export default useDataRefresh;
