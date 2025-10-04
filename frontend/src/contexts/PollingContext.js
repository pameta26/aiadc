import React, { createContext, useContext, useState, useCallback } from 'react';

const PollingContext = createContext();

export const usePollingContext = () => {
  const context = useContext(PollingContext);
  if (!context) {
    throw new Error('usePollingContext must be used within a PollingProvider');
  }
  return context;
};

export const PollingProvider = ({ children }) => {
  const [isAutoScanMode, setIsAutoScanMode] = useState(false);
  const [scanInProgress, setScanInProgress] = useState(false);
  const [lastScanTime, setLastScanTime] = useState(null);

  const enableAutoScan = useCallback(() => {
    setIsAutoScanMode(true);
    setLastScanTime(new Date());
  }, []);

  const disableAutoScan = useCallback(() => {
    setIsAutoScanMode(false);
    setScanInProgress(false);
  }, []);

  const startScan = useCallback(() => {
    setScanInProgress(true);
    setLastScanTime(new Date());
  }, []);

  const endScan = useCallback(() => {
    setScanInProgress(false);
  }, []);

  const shouldPoll = useCallback((moduleName) => {
    // Only Monitoring module polls continuously in auto-scan mode
    if (moduleName === 'monitoring') {
      return isAutoScanMode;
    }
    
    // Other modules only poll when scan is in progress
    return isAutoScanMode && scanInProgress;
  }, [isAutoScanMode, scanInProgress]);

  const value = {
    isAutoScanMode,
    scanInProgress,
    lastScanTime,
    enableAutoScan,
    disableAutoScan,
    startScan,
    endScan,
    shouldPoll
  };

  return (
    <PollingContext.Provider value={value}>
      {children}
    </PollingContext.Provider>
  );
};
