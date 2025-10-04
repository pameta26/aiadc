import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  CircularProgress,
  Alert,
  Button,
  LinearProgress,
  Tabs,
  Tab,
  List,
  ListItem,
  IconButton,
  Tooltip,
  Skeleton,
  Stack,
  Avatar,
  CardHeader,
  Badge,
  AlertTitle,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Slider,
} from '@mui/material';
import {
  PlayArrow as PlayIcon,
  Stop as StopIcon,
  Visibility as ViewIcon,
  Info as InfoIcon,
  Error as ErrorIcon,
  CheckCircle as CheckCircleIcon,
  Schedule as ScheduleIcon,
  Close as CloseIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  Pause as PauseIcon,
  Computer as ComputerIcon,
  Timeline as TimelineIcon,
  RestartAlt as RestartIcon,
  ContentCopy as CopyIcon,
  Lock as LockIcon,
  Sync as SyncIcon,
} from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { useTheme } from '@mui/material/styles';
import { useApi } from '../services/api';
import { usePolling } from '../hooks/usePolling';
import { usePollingContext } from '../contexts/PollingContext';

function Monitoring() {
  // Get URL search parameters
  const [searchParams] = useSearchParams();
  
  // State management
  const [activeTab, setActiveTab] = useState(() => {
    // Get tab parameter from URL, default to 0 if not provided or invalid
    const tabParam = searchParams.get('tab');
    const tabIndex = tabParam ? parseInt(tabParam, 10) : 0;
    return (tabIndex >= 0 && tabIndex <= 3) ? tabIndex : 0;
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedSession, setSelectedSession] = useState(null);
  const [scanExecutionDetails, setScanExecutionDetails] = useState(null);
  const [selectedTask, setSelectedTask] = useState(null);
  const [selectedWorkerDetails, setSelectedWorkerDetails] = useState(null);
  const [loadingDetails, setLoadingDetails] = useState(false);
  
  // Data state
  const [workers, setWorkers] = useState([]);
  const [discoverySessions, setDiscoverySessions] = useState([]);
  const [taskLogs, setTaskLogs] = useState([]);
  const [systemMetrics, setSystemMetrics] = useState(null);
  const [performanceData, setPerformanceData] = useState(null);
  
  // UI state
  const [selectedWorkers, setSelectedWorkers] = useState([]);
  const [selectedSessions, setSelectedSessions] = useState([]);
  const [selectedLogs, setSelectedLogs] = useState([]);
  const [showFilters, setShowFilters] = useState(false);
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);
  // Removed dense feature
  const [viewMode, setViewMode] = useState('table');
  const [timeRange, setTimeRange] = useState('24h');
  const [filterStatus, setFilterStatus] = useState('');
  const [filterType, setFilterType] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  
  // Pagination
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(25);
  
  // Refs
  const theme = useTheme();
  const api = useApi();
  const { shouldPoll, isAutoScanMode, scanInProgress, enableAutoScan, disableAutoScan } = usePollingContext();

  // Fetch consolidated monitoring data using scatter & gather pattern
  const fetchAllData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      console.log('Fetching consolidated monitoring data...');
      
      // Single API call to get all monitoring data
      const dashboardData = await api.getMonitoringDashboard();
      
      console.log('Monitoring dashboard data received:', dashboardData);
      
      // Extract data from new API response structure
      const workersData = dashboardData.workers;
      const sessionsData = dashboardData.discovery_sessions || [];
      const agentsData = dashboardData.agents || [];
      const modelsData = dashboardData.models || [];
      const metricsData = dashboardData.metrics || {};
      const systemHealth = dashboardData.system_health || {};
      const summary = dashboardData.summary || {};
      
      // Update state with new data structure
      const parsedWorkers = Array.isArray(workersData)
        ? workersData
        : (workersData && Array.isArray(workersData.worker_details) ? workersData.worker_details : []);
      setWorkers(parsedWorkers);
      setDiscoverySessions(Array.isArray(sessionsData) ? sessionsData : []);
      setTaskLogs([]); // Empty for now as per API
      setSystemMetrics({
        ...metricsData,
        system_health: systemHealth,
        summary: summary
      });
      
      // Generate performance data after all data is loaded
      generatePerformanceData();
      
      console.log('Monitoring data processed successfully');
      console.log(`- Workers: ${workersData.worker_details?.length || 0}`);
      console.log(`- Sessions: ${sessionsData.length}`);
      console.log(`- Agents: ${agentsData.length}`);
      console.log(`- Models: ${modelsData.length}`);
      console.log(`- System Health: ${systemHealth.mongodb_status || 'unknown'}`);
      console.log(`- Summary:`, summary);
      
    } catch (err) {
      setError(err.message);
      console.error('Error fetching monitoring data:', err);
    } finally {
      setLoading(false);
    }
  }, [api]);

  // Initial data fetch
  useEffect(() => {
    fetchAllData();
  }, []); // Remove fetchAllData from dependencies to prevent infinite loop

  // Use intelligent polling hook - only poll when in auto-scan mode
  const {
    isPolling,
    retryCount,
    lastError,
    isOnline,
    refresh: pollingRefresh,
    startPolling,
    stopPolling
  } = usePolling(fetchAllData, {
    interval: 30000, // 30 seconds
    enabled: false, // Disabled by default - manual mode only
    maxRetries: 2,
    backoffMultiplier: 2,
    maxBackoff: 30000, // 30 seconds max
    retryOnError: false, // Don't retry on error in manual mode
    onError: (error) => {
      console.error('Polling error:', error);
      setError(`Polling failed: ${error.message}`);
    },
    onSuccess: () => {
      setError(null);
    }
  });

  // Enhanced auto-refresh for discovery sessions using consolidated API
  const fetchDiscoverySessions = useCallback(async () => {
    // Use the consolidated API for refresh as well
    await fetchAllData();
  }, [fetchAllData]);

  // fetchAllData moved above and memoized

  const generatePerformanceData = () => {
    // No dummy data - return empty array
    setPerformanceData([]);
  };



  // fetchDiscoverySessions memoized above

  const fetchScanExecutionDetails = async (sessionId) => {
    try {
      setLoadingDetails(true);
      const [logs, summary] = await Promise.all([
        api.getScanExecutionLogs(sessionId),
        api.getScanExecutionSummary(sessionId)
      ]);
      
      setScanExecutionDetails({
        sessionId,
        logs: logs.execution_logs || [],
        summary: logs.summary || summary,
        totalLogs: logs.total_logs || 0
      });
      setSelectedSession(sessionId);
    } catch (err) {
      console.error('Error fetching scan execution details:', err);
    } finally {
      setLoadingDetails(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'active':
      case 'online':
      case 'running': return 'success';
      case 'completed': return 'success';
      case 'failed': return 'error';
      case 'pending': return 'warning';
      case 'idle':
      case 'offline': return 'default';
      default: return 'default';
    }
  };

  const getStatusIcon = (status) => {
    switch (status?.toLowerCase()) {
      case 'active':
      case 'online': return <CheckCircleIcon />;
      case 'running': return <PlayIcon />;
      case 'completed': return <CheckCircleIcon />;
      case 'failed': return <ErrorIcon />;
      case 'pending': return <ScheduleIcon />;
      case 'idle':
      case 'offline': return <PauseIcon />;
      default: return <InfoIcon />;
    }
  };

  const LoadingSkeleton = () => (
    <Box sx={{ width: '100%' }}>
      {[...Array(5)].map((_, index) => (
        <Skeleton key={index} variant="rectangular" height={60} sx={{ mb: 1 }} />
      ))}
    </Box>
  );

  const MetricCard = ({ title, value, icon, color, trend, trendValue, subtitle, progress }) => (
    <Card sx={{ 
      height: 140, // Fixed height for consistency
      background: `linear-gradient(135deg, ${theme.palette[color].main}15, ${theme.palette[color].main}05)`,
      border: `3px solid #87CEEB`, // Strong light blue boundary
      position: 'relative',
      overflow: 'hidden',
      borderRadius: 2,
      boxShadow: '0 8px 25px rgba(135, 206, 235, 0.3), 0 4px 10px rgba(135, 206, 235, 0.2), 0 2px 4px rgba(0,0,0,0.06)',
      transform: 'translateY(0)',
      transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
      '&:hover': {
        transform: 'translateY(-4px)',
        boxShadow: '0 12px 35px rgba(135, 206, 235, 0.4), 0 8px 15px rgba(135, 206, 235, 0.3), 0 4px 8px rgba(0,0,0,0.1)',
        border: `3px solid #4682B4`, // Darker blue on hover
      },
      '&:active': {
        transform: 'translateY(-2px)',
        boxShadow: '0 6px 20px rgba(135, 206, 235, 0.3), 0 4px 8px rgba(0,0,0,0.1)',
      }
    }}>
      <CardContent>
        <Box display="flex" alignItems="center" justifyContent="space-between">
          <Box flex={1}>
            <Typography color="text.secondary" gutterBottom variant="body2">
              {title}
            </Typography>
            <Typography variant="h4" component="div" color={`${color}.main`}>
              {value}
            </Typography>
            {subtitle && (
              <Typography variant="body2" color="text.secondary" mt={0.5}>
                {subtitle}
              </Typography>
            )}
            {trend && (
              <Box display="flex" alignItems="center" mt={1}>
                {trend === 'up' ? <TrendingUpIcon color="success" /> : <TrendingDownIcon color="error" />}
                <Typography variant="body2" color={trend === 'up' ? 'success.main' : 'error.main'} ml={0.5}>
                  {trendValue}%
                </Typography>
              </Box>
            )}
            {progress !== undefined && (
              <Box mt={2}>
                <LinearProgress 
                  variant="determinate" 
                  value={progress} 
                  color={color}
                  sx={{ height: 6, borderRadius: 3 }}
                />
                <Typography variant="caption" color="text.secondary" mt={0.5}>
                  {progress}% complete
                </Typography>
              </Box>
            )}
          </Box>
          <Avatar sx={{ bgcolor: `${color}.main`, width: 56, height: 56 }}>
            {icon}
          </Avatar>
        </Box>
      </CardContent>
    </Card>
  );

  const TabPanel = ({ children, value, index, ...other }) => (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`monitoring-tabpanel-${index}`}
      aria-labelledby={`monitoring-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );

  if (loading) {
    return (
      <Box sx={{ width: '100%', minHeight: 'calc(100vh - 140px)' }}>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
          <Skeleton variant="text" width={300} height={40} />
          <Skeleton variant="rectangular" width={200} height={40} />
        </Box>
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
          <Box textAlign="center">
            <CircularProgress size={60} />
            <Typography variant="h6" sx={{ mt: 2 }}>
              Loading monitoring data...
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
              Fetching workers, sessions, and metrics
            </Typography>
          </Box>
        </Box>
      </Box>
    );
  }

  return (
    <Box sx={{ 
      width: '100%',
      maxWidth: '100%',
      minHeight: 'calc(100vh - 140px)', 
      display: 'flex', 
      flexDirection: 'column',
      p: 3,
      mx: 0,
      overflow: 'hidden',
      // backgroundColor: 'rgba(0,0,255,0.05)' // DEBUG: Light blue background
    }}>
      {/* Header Section */}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" gutterBottom sx={{ 
            background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
            backgroundClip: 'text',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            fontWeight: 700
          }}>
            Monitoring & Analytics
        </Typography>
          <Typography variant="body1" color="text.secondary">
            Real-time monitoring of your AI agents and models
          </Typography>
        </Box>
        <Button
          variant="contained"
          startIcon={<SyncIcon />}
          onClick={fetchAllData}
          disabled={loading}
          sx={{ 
            background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
            color: 'white',
            minWidth: 120,
            borderRadius: 2,
            textTransform: 'none',
            fontWeight: 600,
            px: 3,
            py: 1,
            '&:hover': {
              background: `linear-gradient(45deg, ${theme.palette.primary.dark}, ${theme.palette.secondary.dark})`,
              color: 'white',
            }
          }}
        >
          {loading ? 'Loading...' : 'Refresh'}
        </Button>
      </Box>

      {/* Polling Status and Controls */}
      {isPolling && (
        <Card sx={{ 
          mb: 3, 
          bgcolor: 'background.paper',
          background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
          border: '3px solid #87CEEB',
          borderRadius: 2,
          boxShadow: '0 8px 25px rgba(135, 206, 235, 0.3), 0 4px 10px rgba(135, 206, 235, 0.2), 0 2px 4px rgba(0,0,0,0.06)',
          transform: 'translateY(0)',
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          '&:hover': {
            transform: 'translateY(-2px)',
            boxShadow: '0 12px 35px rgba(135, 206, 235, 0.4), 0 8px 15px rgba(135, 206, 235, 0.3), 0 4px 8px rgba(0,0,0,0.1)',
            border: '3px solid #4682B4',
          }
        }}>
          <CardContent>
            <Box display="flex" justifyContent="space-between" alignItems="center">
              <Box display="flex" alignItems="center" gap={2}>
                <Chip
                  icon={isPolling ? <PlayIcon /> : <PauseIcon />}
                  label={isPolling ? 'Polling Active' : 'Polling Paused'}
                  color={isPolling ? 'success' : 'default'}
                  variant="outlined"
                />
                {retryCount > 0 && (
                  <Chip
                    label={`Retry ${retryCount}/3`}
                    color="warning"
                    variant="outlined"
                  />
                )}
                {!isOnline && (
                  <Chip
                    label="Offline"
                    color="error"
                    variant="outlined"
                  />
                )}
              </Box>
              <Box display="flex" alignItems="center" gap={2} sx={{ minWidth: 300 }}>
                <Typography variant="body2" color="text.secondary">
                  Polling Interval:
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  30s
                </Typography>
              </Box>
            </Box>
          </CardContent>
        </Card>
      )}


      {/* System Metrics */}
      {systemMetrics && (
        <Grid container spacing={3} mb={3}>
          <Grid item xs={12} sm={6} md={3}>
            <MetricCard
              title="Active Workers"
              value={systemMetrics.summary?.active_workers || workers.filter(w => w.status === 'online').length}
              icon={<ComputerIcon />}
              color="primary"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <MetricCard
              title="Total Tasks"
              value={systemMetrics.summary?.total_tasks || 0}
              icon={<TimelineIcon />}
              color="info" 
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <MetricCard
              title="Success Rate"
              value={`${systemMetrics.summary?.success_rate || 0}%`}
              icon={<CheckCircleIcon />}
              color="success"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <MetricCard
              title="Error Rate"
              value={`${systemMetrics.summary?.error_rate || 0}%`}
              icon={<ErrorIcon />}
              color="error"
            />
          </Grid>
        </Grid>
      )}

      {/* Performance Charts */}
      <Grid container spacing={3} mb={3}>
        <Grid item xs={12}>
          <Tooltip title="Coming Soon - System performance monitoring will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <Card sx={{ 
                height: 400,
                opacity: 0.6,
                cursor: 'not-allowed',
                background: `linear-gradient(135deg, ${theme.palette.primary.main}08, ${theme.palette.primary.main}03)`,
                border: `3px solid #87CEEB`,
                borderRadius: 2,
                boxShadow: '0 4px 8px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.06)'
              }}>
                <CardHeader title="System Performance" />
                <CardContent>
                  <Box 
                    sx={{ 
                      height: 300,
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      background: `linear-gradient(135deg, ${theme.palette.grey[100]}, ${theme.palette.grey[50]})`,
                      borderRadius: 2,
                      border: `2px dashed ${theme.palette.grey[300]}`,
                      position: 'relative'
                    }}
                  >
                    <Box
                      sx={{
                        position: 'absolute',
                        top: 16,
                        right: 16,
                        bgcolor: 'rgba(0,0,0,0.7)',
                        borderRadius: '50%',
                        p: 1,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center'
                      }}
                    >
                      <LockIcon sx={{ fontSize: 20, color: 'white' }} />
                    </Box>
                    <Box sx={{ textAlign: 'center' }}>
                      <Typography variant="h6" color="text.secondary" gutterBottom>
                        System Performance Chart
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Coming Soon
                      </Typography>
                      <Box sx={{ mt: 2, opacity: 0.3 }}>
                        <Box sx={{ 
                          width: 200, 
                          height: 120, 
                          background: `linear-gradient(45deg, ${theme.palette.grey[300]}, ${theme.palette.grey[200]})`,
                          borderRadius: 1,
                          position: 'relative',
                          overflow: 'hidden'
                        }}>
                          {/* Dummy chart bars */}
                          <Box sx={{ 
                            position: 'absolute', 
                            bottom: 0, 
                            left: 0, 
                            right: 0, 
                            height: '100%',
                            display: 'flex',
                            alignItems: 'end',
                            justifyContent: 'space-around',
                            p: 1
                          }}>
                            {[0.3, 0.6, 0.4, 0.8, 0.5, 0.7, 0.9, 0.2].map((height, index) => (
                              <Box
                                key={index}
                                sx={{
                                  width: 8,
                                  height: `${height * 100}%`,
                                  background: `linear-gradient(to top, ${theme.palette.primary.main}40, ${theme.palette.secondary.main}40)`,
                                  borderRadius: '2px 2px 0 0',
                                  opacity: 0.5
                                }}
                              />
                            ))}
                          </Box>
                        </Box>
                      </Box>
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Box>
          </Tooltip>
        </Grid>
      </Grid>

      {/* Main Content Tabs - DEBUG: Following Agents Page Structure */}
      <Box sx={{ 
        width: '100%', 
        maxWidth: '100%', 
        minHeight: 0, 
        overflow: 'hidden',
        // backgroundColor: 'rgba(255,255,0,0.05)' // DEBUG: Light yellow background
      }}>
        <Card sx={{ 
          flex: 1, 
          display: 'flex', 
          flexDirection: 'column', 
          borderRadius: 2, 
          width: '100%',
          maxWidth: '100%',
          background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
          border: '3px solid #87CEEB',
          boxShadow: '0 8px 25px rgba(135, 206, 235, 0.3), 0 4px 10px rgba(135, 206, 235, 0.2), 0 2px 4px rgba(0,0,0,0.06)',
          transform: 'translateY(0)',
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          '&:hover': {
            transform: 'translateY(-2px)',
            boxShadow: '0 12px 35px rgba(135, 206, 235, 0.4), 0 8px 15px rgba(135, 206, 235, 0.3), 0 4px 8px rgba(0,0,0,0.1)',
            border: '3px solid #4682B4',
          }
        }}>
        <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs value={activeTab} onChange={(e, newValue) => setActiveTab(newValue)}>
          <Tab 
            label={
                <Badge badgeContent={workers.length} color="primary">
                Active Tasks
                </Badge>
            } 
          />
          <Tab 
            label={
                <Badge badgeContent={discoverySessions.length} color="error">
                Discovery Sessions
                </Badge>
            } 
          />
          <Tab 
            label={
                <Badge badgeContent={workers.length} color="info">
                Workers
                </Badge>
            } 
          />
          <Tab 
            label={
                <Badge badgeContent={taskLogs.length} color="warning">
                Task Logs
                </Badge>
            } 
          />
        </Tabs>
        </Box>

        {/* Active Tasks Tab */}
        <TabPanel value={activeTab} index={0}>
          <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
            <Typography variant="h6">Active Tasks</Typography>
          </Box>
          
          <TableContainer component={Paper} sx={{ width: '100%' }}>
            <Table size="medium">
                  <TableHead>
                    <TableRow>
                      <TableCell>Task ID</TableCell>
                      <TableCell>Type</TableCell>
                      <TableCell>Status</TableCell>
                      <TableCell>Progress</TableCell>
                  <TableCell>Started</TableCell>
                      <TableCell>Duration</TableCell>
                      <TableCell>Actions</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                {workers.map((worker) => (
                  <TableRow key={worker.id} hover>
                        <TableCell>
                          <Typography variant="body2" fontFamily="monospace">
                        {worker.id}
                          </Typography>
                        </TableCell>
                    <TableCell>{worker.type || 'Unknown'}</TableCell>
                        <TableCell>
                          <Chip 
                        icon={getStatusIcon(worker.status)}
                        label={worker.status}
                        color={getStatusColor(worker.status)}
                            size="small" 
                          />
                        </TableCell>
                        <TableCell>
                          <Box display="flex" alignItems="center">
                            <LinearProgress 
                              variant="determinate" 
                              value={worker.progress || 0} 
                              sx={{ width: 100, mr: 1 }}
                            />
                            <Typography variant="body2">
                              {worker.progress || 0}%
                            </Typography>
                          </Box>
                        </TableCell>
                        <TableCell>
                      {worker.started_at ? new Date(worker.started_at).toLocaleString() : 'N/A'}
                        </TableCell>
                        <TableCell>
                      {worker.duration || 'N/A'}
                    </TableCell>
                    <TableCell>
                      <Stack direction="row" spacing={0.5}>
                        <Tooltip title="View Details">
                          <IconButton size="small" onClick={() => setSelectedTask(worker)}>
                            <ViewIcon />
                          </IconButton>
                        </Tooltip>
                      </Stack>
                    </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
        </TabPanel>

        {/* Discovery Sessions Tab */}
        <TabPanel value={activeTab} index={1}>
          <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
            <Typography variant="h6">Discovery Session History</Typography>
          </Box>
          
          <TableContainer component={Paper} sx={{ width: '100%' }}>
            <Table size="medium">
                  <TableHead>
                    <TableRow>
                      <TableCell>Session Details</TableCell>
                      <TableCell>Progress</TableCell>
                      <TableCell>Results</TableCell>
                      <TableCell>Performance</TableCell>
                      <TableCell>Actions</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {discoverySessions.map((session) => (
                  <TableRow key={session.session_id} hover>
                        <TableCell>
                          <Box>
                            <Typography variant="body2" fontFamily="monospace" color="primary">
                              {session.session_id?.substring(0, 8)}...
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              {session.started_at ? new Date(session.started_at).toLocaleString() : 'N/A'}
                            </Typography>
                            {/* No status chip here; status is shown in Progress column */}
                          </Box>
                        </TableCell>
                        <TableCell>
                          {session.progress ? (
                            <Box>
                            <Typography variant="body2" gutterBottom component="div">
                              {(session.progress.status ? `${session.progress.status} • ` : '') + (session.progress.current_step || 'Initializing...')}
                            </Typography>
                              <LinearProgress 
                                variant="determinate" 
                                value={session.progress.percentage || 0} 
                                sx={{ mb: 1 }}
                              />
                              <Typography variant="caption" color="text.secondary" component="div">
                                {session.progress.completed_scanners || 0}/{session.progress.total_scanners || 0} scanners
                              </Typography>
                            </Box>
                          ) : (
                            <Typography variant="body2" color="text.secondary" component="div">
                              {session.duration || 'N/A'}
                            </Typography>
                          )}
                        </TableCell>
                        <TableCell>
                          <Box>
                            <Typography variant="body2" gutterBottom component="div">
                              <strong>{session.agents_found || 0}</strong> agents, <strong>{session.models_found || 0}</strong> models
                            </Typography>
                            {session.results?.summary && (
                              <Typography variant="caption" color="text.secondary" component="div">
                                {session.results.summary}
                              </Typography>
                            )}
                          </Box>
                        </TableCell>
                        <TableCell>
                          <Box>
                            <Typography variant="caption" color="text.secondary" component="div">
                              Duration: {session.performance?.total_duration_seconds || 0}s
                            </Typography>
                            {session.scanner_details?.path_scanner?.paths_scanned?.length > 0 && (
                              <Typography variant="caption" display="block" color="text.secondary" component="div">
                                Paths scanned: {session.scanner_details.path_scanner.paths_scanned.length}
                              </Typography>
                            )}
                            {session.performance?.files_scanned > 0 && (
                              <Typography variant="caption" display="block" color="text.secondary" component="div">
                                Files: {session.performance.files_scanned}
                              </Typography>
                            )}
                            {session.performance?.processes_checked > 0 && (
                              <Typography variant="caption" display="block" color="text.secondary" component="div">
                                Processes: {session.performance.processes_checked}
                              </Typography>
                            )}
                            {session.performance?.ports_scanned > 0 && (
                              <Typography variant="caption" display="block" color="text.secondary" component="div">
                                Ports: {session.performance.ports_scanned}
                              </Typography>
                            )}
                          </Box>
                        </TableCell>
                        <TableCell>
                      <Stack direction="row" spacing={0.5}>
                          <Tooltip title="View Execution Details">
                          <IconButton 
                            size="small"
                            onClick={() => fetchScanExecutionDetails(session.session_id)}
                            disabled={loadingDetails}
                          >
                              <ViewIcon />
                            </IconButton>
                          </Tooltip>
                      </Stack>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
        </TabPanel>

        {/* Workers Tab */}
        <TabPanel value={activeTab} index={2}>
          <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
            <Typography variant="h6">Celery Workers</Typography>
                    </Box>
          
          <TableContainer component={Paper} sx={{ width: '100%' }}>
            <Table size="medium">
              <TableHead>
                <TableRow>
                  <TableCell>Worker Name</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Tasks</TableCell>
                  <TableCell>CPU</TableCell>
                  <TableCell>Memory</TableCell>
                  <TableCell>Last Heartbeat</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {workers.map((worker) => (
                  <TableRow key={worker.name || worker.worker_id} hover>
                    <TableCell>
                      <Box display="flex" alignItems="center">
                        <Avatar sx={{ width: 32, height: 32, mr: 2, bgcolor: 'primary.main' }}>
                          <ComputerIcon />
                        </Avatar>
                        <Typography variant="body2" fontWeight={600}>
                          {worker.name || worker.worker_id}
                        </Typography>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Chip
                        icon={getStatusIcon(worker.status)}
                        label={worker.status}
                        color={getStatusColor(worker.status)}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {worker.active_tasks || 0} active
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {worker.cpu_percent || 0}%
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {worker.memory_mb || 0} MB
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {worker.last_heartbeat ? new Date(worker.last_heartbeat).toLocaleString() : 'Never'}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Stack direction="row" spacing={0.5}>
                        <Tooltip title="View Details">
                          <IconButton size="small" onClick={() => setSelectedWorkerDetails(worker)}>
                            <ViewIcon />
                          </IconButton>
                        </Tooltip>
                      </Stack>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </TabPanel>

        {/* Task Logs Tab */}
        <TabPanel value={activeTab} index={3}>
            <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
            <Typography variant="h6">Task Logs</Typography>
            </Box>
            
          <TableContainer component={Paper} sx={{ width: '100%' }}>
            <Table size="medium">
                    <TableHead>
                      <TableRow>
                  <TableCell>Timestamp</TableCell>
                  <TableCell>Level</TableCell>
                  <TableCell>Task</TableCell>
                  <TableCell>Message</TableCell>
                  <TableCell>Actions</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                {taskLogs.map((log, index) => (
                  <TableRow key={index} hover>
                    <TableCell>
                      <Typography variant="body2">
                        {log.timestamp ? new Date(log.timestamp).toLocaleString() : 'N/A'}
                      </Typography>
                    </TableCell>
                          <TableCell>
                            <Chip 
                        label={log.level}
                        color={log.level === 'ERROR' ? 'error' : log.level === 'WARNING' ? 'warning' : 'default'}
                              size="small"
                            />
                          </TableCell>
                          <TableCell>
                      <Typography variant="body2" fontFamily="monospace">
                        {log.task || 'N/A'}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2" noWrap>
                        {log.message || 'N/A'}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Stack direction="row" spacing={0.5}>
                        <Tooltip title="View Details">
                          <IconButton size="small">
                            <ViewIcon />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="Copy">
                          <IconButton size="small">
                            <CopyIcon />
                          </IconButton>
                        </Tooltip>
                      </Stack>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
        </TabPanel>
        </Card>
      </Box>

      {/* Scan Execution Details Dialog */}
      <Dialog
        open={Boolean(selectedSession)}
        onClose={() => {
          setSelectedSession(null);
          setScanExecutionDetails(null);
        }}
        maxWidth="lg"
        fullWidth
        scroll="paper"
      >
        <DialogTitle>
          <Box display="flex" justifyContent="space-between" alignItems="center">
            <Typography variant="h6">
              🔍 Scan Execution Details
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Session: {selectedSession?.substring(0, 8)}...
            </Typography>
          </Box>
        </DialogTitle>
        
        <DialogContent dividers>
          {loadingDetails ? (
            <Box display="flex" justifyContent="center" p={3}>
              <CircularProgress />
            </Box>
          ) : scanExecutionDetails ? (
            <Box>
              {/* Summary Section */}
              {scanExecutionDetails.summary && (
                <Card sx={{ mb: 3 }}>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      📊 Execution Summary
                    </Typography>
                    <Grid container spacing={2}>
                      <Grid item xs={2.4}>
                        <Typography variant="body2" color="text.secondary">Total Scanners</Typography>
                        <Typography variant="h6">{scanExecutionDetails.summary.total_scanners || 0}</Typography>
                      </Grid>
                      <Grid item xs={2.4}>
                        <Typography variant="body2" color="text.secondary">Completed</Typography>
                        <Typography variant="h6" color="success.main">{scanExecutionDetails.summary.completed_scanners || 0}</Typography>
                      </Grid>
                      <Grid item xs={2.4}>
                        <Typography variant="body2" color="text.secondary">Running</Typography>
                        <Typography variant="h6" color="warning.main">{scanExecutionDetails.summary.running_scanners || 0}</Typography>
                      </Grid>
                      <Grid item xs={2.4}>
                        <Typography variant="body2" color="text.secondary">Failed</Typography>
                        <Typography variant="h6" color="error.main">{scanExecutionDetails.summary.failed_scanners || 0}</Typography>
                      </Grid>
                      <Grid item xs={2.4}>
                        <Typography variant="body2" color="text.secondary">Duration</Typography>
                        <Typography variant="h6">{(scanExecutionDetails.summary.total_duration || 0).toFixed(2)}s</Typography>
                      </Grid>
                    </Grid>
                    
                    {/* Total Execution Logs Count */}
                    <Box mt={2} p={2} sx={{ backgroundColor: 'primary.50', borderRadius: 1 }}>
                      <Typography variant="body2" color="text.secondary">
                        📊 Execution Logs: {scanExecutionDetails.logs?.length || 0} total scanner executions
                      </Typography>
                    </Box>
                  </CardContent>
                </Card>
              )}

              {/* Execution Logs Section */}
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    🔧 Scanner Execution Steps
                  </Typography>
                  {scanExecutionDetails.logs && scanExecutionDetails.logs.length > 0 ? (
                    <List>
                      {scanExecutionDetails.logs.map((log, index) => (
                        <ListItem key={index} divider>
                          <Box width="100%">
                            <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                              <Box display="flex" alignItems="center" gap={2}>
                                <Typography variant="h6" color="primary" sx={{ 
                                  minWidth: '24px',
                                  textAlign: 'center',
                                  fontWeight: 'bold'
                                }}>
                                  {index + 1}.
                                </Typography>
                                <Box display="flex" alignItems="center" gap={2}>
                                  <Typography variant="body1" fontWeight="bold">
                                    Name: {(log.scanner_type || 'System').charAt(0).toUpperCase() + (log.scanner_type || 'System').slice(1)}
                                  </Typography>
                                  <Typography 
                                    variant="body2" 
                                    color={
                                      log.status === 'completed' ? 'success.main' : 
                                      log.status === 'failed' ? 'error.main' : 
                                      log.status === 'running' ? 'warning.main' : 
                                      'text.secondary'
                                    }
                                    sx={{ textTransform: 'capitalize' }}
                                  >
                                    Status: {log.status || 'unknown'}
                                  </Typography>
                                </Box>
                              </Box>
                              <Typography variant="caption" color="text.secondary">
                                {log.timestamp ? new Date(log.timestamp).toLocaleString() : 'N/A'}
                              </Typography>
                            </Box>
                            
                            {log.execution_details && (
                              <Box sx={{ backgroundColor: 'grey.50', p: 2, borderRadius: 1, mt: 1 }}>
                                <Typography variant="body2" gutterBottom component="div">
                                  <strong>📊 Output:</strong>
                                </Typography>
                                <Grid container spacing={2}>
                                  <Grid item xs={3}>
                                    <Typography variant="caption" color="text.secondary">⏱️ Duration</Typography>
                                    <Typography variant="body2">{(log.execution_details.execution_duration || 0).toFixed(2)}s</Typography>
                                  </Grid>
                                  <Grid item xs={3}>
                                    <Typography variant="caption" color="text.secondary">🔍 Items Found</Typography>
                                    <Typography variant="body2">{log.execution_details.items_found || 0}</Typography>
                                  </Grid>
                                  <Grid item xs={3}>
                                    <Typography variant="caption" color="text.secondary">🤖 Agents</Typography>
                                    <Typography variant="body2">{log.execution_details.agents_found || 0}</Typography>
                                  </Grid>
                                  <Grid item xs={3}>
                                    <Typography variant="caption" color="text.secondary">🧠 Models</Typography>
                                    <Typography variant="body2">{log.execution_details.models_found || 0}</Typography>
                                  </Grid>
                                </Grid>
                                
                                {log.execution_details.discovered_items && (
                                  <Box mt={2}>
                                    <Typography variant="body2" fontWeight="bold" gutterBottom component="div">
                                      🎯 Discovered Items:
                                    </Typography>
                                    {log.execution_details.discovered_items.agents?.length > 0 && (
                                      <Box mt={1}>
                                        <Typography variant="body2" fontWeight="bold" component="div">Agents:</Typography>
                                        {log.execution_details.discovered_items.agents.map((agent, i) => (
                                          <Chip
                                            key={i}
                                            label={agent.name || agent.id}
                                            size="small"
                                            variant="outlined"
                                            sx={{ mr: 0.5, mt: 0.5 }}
                                          />
                                        ))}
                                      </Box>
                                    )}
                                    {log.execution_details.discovered_items.models?.length > 0 && (
                                      <Box mt={1}>
                                        <Typography variant="body2" fontWeight="bold" component="div">Models:</Typography>
                                        {log.execution_details.discovered_items.models.map((model, i) => (
                                          <Chip
                                            key={i}
                                            label={model.name || model.id}
                                            size="small"
                                            variant="outlined"
                                            color="secondary"
                                            sx={{ mr: 0.5, mt: 0.5 }}
                                          />
                                        ))}
                                      </Box>
                                    )}
                                  </Box>
                                )}
                                {(log.execution_details?.paths_scanned?.length || log.paths_scanned?.length || log.details?.paths_scanned?.length) ? (
                                  <Box mt={2}>
                                    <Typography variant="body2" fontWeight="bold" gutterBottom component="div">
                                      📁 Paths Scanned ({(log.execution_details?.paths_scanned?.length || log.paths_scanned?.length || log.details?.paths_scanned?.length) || 0}):
                                    </Typography>
                                    <Box sx={{ maxHeight: 160, overflow: 'auto', p: 1, backgroundColor: 'grey.100', borderRadius: 1 }}>
                                      {(log.execution_details?.paths_scanned || log.paths_scanned || log.details?.paths_scanned).map((p, i) => (
                                        <Typography key={i} variant="caption" display="block" fontFamily="monospace">
                                          {p}
                                        </Typography>
                                      ))}
                                    </Box>
                                  </Box>
                                ) : null}
                              </Box>
                            )}
                          </Box>
                        </ListItem>
                      ))}
                    </List>
                  ) : (
                    <Typography color="text.secondary">
                      No execution logs available for this session. Start a scan to see detailed execution steps!
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Box>
          ) : (
            <Typography color="text.secondary">
              No execution details available.
            </Typography>
          )}
        </DialogContent>
        
        <DialogActions>
          <Button 
            onClick={() => {
              setSelectedSession(null);
              setScanExecutionDetails(null);
            }}
          >
            Close
          </Button>
        </DialogActions>
      </Dialog>

      {/* Active Task Details Dialog */}
      <Dialog
        open={Boolean(selectedTask)}
        onClose={() => setSelectedTask(null)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Active Task Details</DialogTitle>
        <DialogContent dividers>
          {selectedTask ? (
            <Box>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">Task ID</Typography>
                  <Typography variant="body2" fontFamily="monospace">{selectedTask.id || selectedTask.task_id || 'N/A'}</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="text.secondary">Status</Typography>
                  <Typography variant="body2">{selectedTask.status || 'unknown'}</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="text.secondary">Progress</Typography>
                  <Typography variant="body2">{selectedTask.progress || 0}%</Typography>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="caption" color="text.secondary">Details</Typography>
                  <Paper variant="outlined" sx={{ p: 1, maxHeight: 240, overflow: 'auto' }}>
                    <Typography variant="body2" fontFamily="monospace" whiteSpace="pre-wrap">
                      {JSON.stringify(selectedTask, null, 2)}
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
            </Box>
          ) : null}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSelectedTask(null)}>Close</Button>
        </DialogActions>
      </Dialog>

      {/* Worker Details Dialog */}
      <Dialog
        open={Boolean(selectedWorkerDetails)}
        onClose={() => setSelectedWorkerDetails(null)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Worker Details</DialogTitle>
        <DialogContent dividers>
          {selectedWorkerDetails ? (
            <Box>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">Name</Typography>
                  <Typography variant="body2" fontWeight={600}>{selectedWorkerDetails.name}</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="text.secondary">Status</Typography>
                  <Typography variant="body2">{selectedWorkerDetails.status}</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="text.secondary">Active Tasks</Typography>
                  <Typography variant="body2">{selectedWorkerDetails.active_tasks || 0}</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="text.secondary">Total Tasks</Typography>
                  <Typography variant="body2">{selectedWorkerDetails.total_tasks || 0}</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="text.secondary">CPU</Typography>
                  <Typography variant="body2">{selectedWorkerDetails.cpu_percent || 0}%</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="text.secondary">Memory</Typography>
                  <Typography variant="body2">{selectedWorkerDetails.memory_mb || 0} MB</Typography>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="caption" color="text.secondary">Raw</Typography>
                  <Paper variant="outlined" sx={{ p: 1, maxHeight: 240, overflow: 'auto' }}>
                    <Typography variant="body2" fontFamily="monospace" whiteSpace="pre-wrap">
                      {JSON.stringify(selectedWorkerDetails, null, 2)}
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
            </Box>
          ) : null}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSelectedWorkerDetails(null)}>Close</Button>
        </DialogActions>
      </Dialog>

      {/* Error Alert */}
      {error && (
        <Alert 
          severity="error" 
          sx={{ mt: 2 }}
          action={
            <IconButton
              aria-label="close"
              color="inherit"
              size="small"
              onClick={() => setError(null)}
            >
              <CloseIcon fontSize="inherit" />
            </IconButton>
          }
        >
          <AlertTitle>Error</AlertTitle>
          {error}
        </Alert>
      )}
    </Box>
  );
}

export default Monitoring;
