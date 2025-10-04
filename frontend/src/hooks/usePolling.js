import { useEffect, useRef, useCallback, useState } from 'react';

/**
 * Custom hook for implementing intelligent polling with error handling and backoff
 * @param {Function} fetchFunction - The function to call for data fetching
 * @param {Object} options - Configuration options
 * @param {number} options.interval - Polling interval in milliseconds (default: 30000)
 * @param {boolean} options.enabled - Whether polling is enabled (default: true)
 * @param {number} options.maxRetries - Maximum number of retries on error (default: 3)
 * @param {number} options.backoffMultiplier - Backoff multiplier for retries (default: 2)
 * @param {number} options.maxBackoff - Maximum backoff time in milliseconds (default: 300000)
 * @param {boolean} options.retryOnError - Whether to retry on error (default: true)
 * @param {Function} options.onError - Error callback function
 * @param {Function} options.onSuccess - Success callback function
 */
export const usePolling = (fetchFunction, options = {}) => {
  const {
    interval = 30000, // 30 seconds default
    enabled = true,
    maxRetries = 3,
    backoffMultiplier = 2,
    maxBackoff = 300000, // 5 minutes max
    retryOnError = true,
    onError = null,
    onSuccess = null
  } = options;

  const [isPolling, setIsPolling] = useState(false);
  const [retryCount, setRetryCount] = useState(0);
  const [lastError, setLastError] = useState(null);
  const [isOnline, setIsOnline] = useState(navigator.onLine);

  const intervalRef = useRef(null);
  const timeoutRef = useRef(null);
  const retryTimeoutRef = useRef(null);
  const isMountedRef = useRef(true);

  // Handle online/offline status
  useEffect(() => {
    const handleOnline = () => {
      setIsOnline(true);
      setRetryCount(0);
      setLastError(null);
    };

    const handleOffline = () => {
      setIsOnline(false);
      stopPolling();
    };

    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);

    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      isMountedRef.current = false;
      stopPolling();
    };
  }, []);

  const stopPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current);
      timeoutRef.current = null;
    }
    if (retryTimeoutRef.current) {
      clearTimeout(retryTimeoutRef.current);
      retryTimeoutRef.current = null;
    }
    setIsPolling(false);
  }, []);

  const executeFetch = useCallback(async () => {
    if (!isMountedRef.current || !enabled || !isOnline) {
      return;
    }

    try {
      setIsPolling(true);
      setLastError(null);
      
      const result = await fetchFunction();
      
      if (isMountedRef.current) {
        setRetryCount(0);
        if (onSuccess) {
          onSuccess(result);
        }
      }
    } catch (error) {
      if (!isMountedRef.current) {
        return;
      }

      console.error('Polling error:', error);
      setLastError(error);
      
      if (onError) {
        onError(error);
      }

      if (retryOnError && retryCount < maxRetries) {
        const newRetryCount = retryCount + 1;
        setRetryCount(newRetryCount);
        
        // Calculate backoff delay with exponential backoff
        const backoffDelay = Math.min(
          interval * Math.pow(backoffMultiplier, newRetryCount - 1),
          maxBackoff
        );
        
        console.warn(`Polling failed, retrying in ${backoffDelay}ms (attempt ${newRetryCount}/${maxRetries})`);
        
        retryTimeoutRef.current = setTimeout(() => {
          if (isMountedRef.current && enabled) {
            executeFetch();
          }
        }, backoffDelay);
      } else {
        console.error('Polling failed after maximum retries, stopping');
        stopPolling();
      }
    } finally {
      if (isMountedRef.current) {
        setIsPolling(false);
      }
    }
  }, [fetchFunction, enabled, isOnline, retryCount, maxRetries, backoffMultiplier, maxBackoff, retryOnError, onError, onSuccess, interval, stopPolling]);

  const startPolling = useCallback(() => {
    if (!enabled || !isOnline || intervalRef.current) {
      return;
    }

    // Execute immediately
    executeFetch();
    
    // Set up interval
    intervalRef.current = setInterval(() => {
      if (isMountedRef.current && enabled && isOnline) {
        executeFetch();
      }
    }, interval);
  }, [enabled, isOnline, executeFetch, interval]);

  // Start/stop polling based on enabled state
  useEffect(() => {
    if (enabled && isOnline) {
      startPolling();
    } else {
      stopPolling();
    }

    return stopPolling;
  }, [enabled, isOnline, startPolling, stopPolling]);

  // Manual refresh function
  const refresh = useCallback(() => {
    if (enabled && isOnline) {
      executeFetch();
    }
  }, [enabled, isOnline, executeFetch]);

  return {
    isPolling,
    retryCount,
    lastError,
    isOnline,
    refresh,
    startPolling,
    stopPolling
  };
};
