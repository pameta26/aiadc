import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { usePollingContext } from '../contexts/PollingContext';
import { useTheme } from '@mui/material/styles';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Button,
  Alert,
  CircularProgress,
  Chip,
  Stack,
  Avatar,
  List,
  ListItem,
  ListItemText,
  IconButton,
  LinearProgress,
  AlertTitle,
  Tooltip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
} from '@mui/material';
import {
  Build as BuildIcon,
  Psychology as PsychologyIcon,
  SmartToy as SmartToyIcon,
  Sync as SyncIcon,
  ArrowUpward as ArrowUpwardIcon,
  ArrowDownward as ArrowDownwardIcon,
  Search as SearchIcon,
  Close as CloseIcon,
  Lock as LockIcon,
} from '@mui/icons-material';
import { useApi } from '../services/api';
import { useDashboardData } from '../hooks/useDataRefresh';

function Dashboard() {
  // Use the new data refresh hook
  const { data, loading, error, lastUpdated, refresh } = useDashboardData();
  
  // Local state for UI
  const [refreshing, setRefreshing] = useState(false);
  
  // Extract data from hook
  const agents = data?.agents || [];
  const models = data?.models || [];
  const workers = data?.workers || [];
  const discoverySessions = data?.discoverySessions || [];
  const totalAgents = data?.totalAgents || agents.length;
  const totalModels = data?.totalModels || models.length;
  
  // Additional local state for UI features
  const [recentActivity, setRecentActivity] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [systemMetrics, setSystemMetrics] = useState(null);
  
  // UI state
  const [activeTab, setActiveTab] = useState(0);
  const [showNotifications, setShowNotifications] = useState(false);
  const [notificationAnchor, setNotificationAnchor] = useState(null);
  const [viewMode, setViewMode] = useState('overview');
  const [timeRange, setTimeRange] = useState('24h');
  
  const api = useApi();
  const navigate = useNavigate();
  const { startScan, endScan } = usePollingContext();
  const theme = useTheme();

  // Data is now fetched automatically by useDashboardData hook
  // No need for additional useEffect hooks

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      await refresh(); // Use the hook's refresh method
    } catch (err) {
      console.error('Error refreshing data:', err);
    } finally {
      setRefreshing(false);
    }
  };

  const handleCardClick = (path) => {
    navigate(path);
  };

  const MetricCard = ({ title, value, icon, color, subtitle, disabled = false, onClick }) => (
    <Card sx={{ 
      height: 140, // Fixed height for consistency
      background: disabled 
        ? `linear-gradient(135deg, ${color}08, ${color}03)` 
        : `linear-gradient(135deg, ${color}15, ${color}05)`,
      border: `3px solid #87CEEB`, // Strong light blue boundary
      position: 'relative',
      overflow: 'hidden',
      opacity: disabled ? 0.6 : 1,
      cursor: disabled ? 'not-allowed' : onClick ? 'pointer' : 'default',
      borderRadius: 2,
      boxShadow: disabled 
        ? '0 4px 8px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.06)'
        : '0 8px 25px rgba(135, 206, 235, 0.3), 0 4px 10px rgba(135, 206, 235, 0.2), 0 2px 4px rgba(0,0,0,0.06)',
      transform: 'translateY(0)',
      transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
      '&:hover': disabled ? {} : {
        transform: 'translateY(-4px)',
        boxShadow: '0 12px 35px rgba(135, 206, 235, 0.4), 0 8px 15px rgba(135, 206, 235, 0.3), 0 4px 8px rgba(0,0,0,0.1)',
        border: `3px solid #4682B4`, // Darker blue on hover
      },
      '&:active': disabled ? {} : {
        transform: 'translateY(-2px)',
        boxShadow: '0 6px 20px rgba(135, 206, 235, 0.3), 0 4px 8px rgba(0,0,0,0.1)',
      }
    }} onClick={onClick}>
      <CardContent sx={{ height: '100%', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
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
          </Box>
          <Avatar sx={{ bgcolor: `${color}.main`, width: 56, height: 56 }}>
            {icon}
          </Avatar>
        </Box>
      </CardContent>
    </Card>
  );

  if (loading && !agents.length && !models.length) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '50vh' }}>
        <CircularProgress />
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
      // backgroundColor: 'rgba(255,0,0,0.2)' // DEBUG: RED background - should be visible
    }}>
      {/* Header */}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3} sx={{ px: 0 }}>
        <Box>
          <Typography variant="h4" gutterBottom>
            Dashboard
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Overview of your AI agent discovery system
          </Typography>
        </Box>
        <Stack direction="row" spacing={2} alignItems="center">
          <Button
            variant="contained"
            startIcon={<SyncIcon />}
            onClick={handleRefresh}
            disabled={refreshing}
            sx={{ 
              background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
              minWidth: 120,
              borderRadius: 2,
              textTransform: 'none',
              fontWeight: 600,
              px: 3,
              py: 1,
              '&:hover': {
                background: `linear-gradient(45deg, ${theme.palette.primary.dark}, ${theme.palette.secondary.dark})`,
              }
            }}
          >
            {refreshing ? 'Refreshing...' : 'Refresh'}
          </Button>
        </Stack>
      </Box>

      {/* Metrics Cards */}
      <Grid container spacing={3} mb={3} sx={{ width: '100%', maxWidth: '100%' }}>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Total Agents"
            value={totalAgents}
            icon={<SmartToyIcon />}
            color="primary"
            trend="up"
            trendValue="12"
            onClick={() => handleCardClick('/agents')}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Total Models"
            value={totalModels}
            icon={<PsychologyIcon />}
            color="info"
            trend="up"
            trendValue="8"
            onClick={() => handleCardClick('/models')}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Tooltip title="Coming Soon - Worker monitoring will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <MetricCard
                title="Active Workers"
                value={0}
                icon={<BuildIcon />}
                color="success"
                trend="up"
                trendValue="5"
                disabled={true}
              />
              <Box
                sx={{
                  position: 'absolute',
                  top: 8,
                  right: 8,
                  bgcolor: 'rgba(0,0,0,0.7)',
                  borderRadius: '50%',
                  p: 0.5,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center'
                }}
              >
                <LockIcon sx={{ fontSize: 16, color: 'white' }} />
              </Box>
            </Box>
          </Tooltip>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Discovery Sessions"
            value={discoverySessions.length}
            icon={<SearchIcon />}
            color="warning"
            trend="down"
            trendValue="3"
            onClick={() => handleCardClick('/monitoring?tab=1')}
          />
        </Grid>
      </Grid>

      {/* Main Content - DEBUG: Following Agents Page Structure */}
      <Box sx={{ 
        width: '100%', 
        maxWidth: '100%', 
        minHeight: 0, 
        overflow: 'hidden',
        // backgroundColor: 'rgba(0,255,0,0.2)' // DEBUG: GREEN background - should be visible
      }}>
        {/* Recent Agents - DEBUG: Full Width Card */}
        <Card sx={{ 
          mb: 3,
          width: '100%',
          maxWidth: '100%',
          background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
          border: '2px solid #e0e6ed',
          borderRadius: 3,
          boxShadow: '0 8px 25px rgba(0,0,0,0.15), 0 4px 10px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.06)',
          transform: 'translateY(0)',
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          '&:hover': {
            transform: 'translateY(-2px)',
            boxShadow: '0 12px 35px rgba(0,0,0,0.2), 0 8px 15px rgba(0,0,0,0.15), 0 4px 8px rgba(0,0,0,0.1)',
          }
        }}>
          <CardContent>
            <Typography variant="h6" gutterBottom sx={{ color: '#2c3e50', fontWeight: 600 }}>
              Recent Agents ({agents.length})
            </Typography>
            <Box sx={{ overflow: 'auto' }}>
              {agents.length > 0 ? (
                <TableContainer component={Paper} sx={{ 
                  border: '1px solid', 
                  borderColor: 'divider', 
                  borderRadius: 1,
                  background: 'rgba(255,255,255,0.8)',
                  backdropFilter: 'blur(10px)'
                }}>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Agent</TableCell>
                        <TableCell>Status</TableCell>
                        <TableCell>Type</TableCell>
                        <TableCell>Framework</TableCell>
                        <TableCell>Last Seen</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {agents.slice(0, 10).map((agent, index) => (
                        <TableRow key={index} hover>
                          <TableCell>
                            <Box display="flex" alignItems="center">
                              <Avatar sx={{ mr: 2, bgcolor: 'primary.main', width: 32, height: 32 }}>
                                <SmartToyIcon />
                              </Avatar>
                              <Box>
                                <Typography variant="body2" fontWeight="medium">
                                  {agent.name || 'Unknown Agent'}
                                </Typography>
                                <Typography variant="caption" color="text.secondary">
                                  {agent.description || 'No description'}
                                </Typography>
                              </Box>
                            </Box>
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={agent.status || 'Unknown'}
                              color={agent.status === 'active' ? 'success' : 'default'}
                              size="small"
                            />
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={agent.type || 'Unknown'}
                              color="primary"
                              variant="outlined"
                              size="small"
                            />
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {agent.framework || 'N/A'}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {agent.last_seen ? new Date(agent.last_seen).toLocaleString() : 'Never'}
                            </Typography>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              ) : (
                <Box 
                  sx={{ 
                    textAlign: 'center', 
                    py: 4,
                    border: '2px dashed',
                    borderColor: 'divider',
                    borderRadius: 1,
                    bgcolor: 'grey.50',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}
                >
                  <SmartToyIcon sx={{ fontSize: 48, color: 'grey.400', mb: 2 }} />
                  <Typography variant="h6" color="text.secondary" gutterBottom>
                    No Agents Found
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Start discovering AI agents by running a scan
                  </Typography>
                </Box>
              )}
            </Box>
          </CardContent>
        </Card>
        
        {/* Recent Models - DEBUG: Full Width Card */}
        <Card sx={{ 
          width: '100%',
          maxWidth: '100%',
          background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
          border: '2px solid #e0e6ed',
          borderRadius: 3,
          boxShadow: '0 8px 25px rgba(0,0,0,0.15), 0 4px 10px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.06)',
          transform: 'translateY(0)',
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          '&:hover': {
            transform: 'translateY(-2px)',
            boxShadow: '0 12px 35px rgba(0,0,0,0.2), 0 8px 15px rgba(0,0,0,0.15), 0 4px 8px rgba(0,0,0,0.1)',
          }
        }}>
          <CardContent>
            <Typography variant="h6" gutterBottom sx={{ color: '#2c3e50', fontWeight: 600 }}>
              Recent Models ({models.length})
            </Typography>
            <Box sx={{ overflow: 'auto' }}>
              {models.length > 0 ? (
                <TableContainer component={Paper} sx={{ 
                  border: '1px solid', 
                  borderColor: 'divider', 
                  borderRadius: 1,
                  background: 'rgba(255,255,255,0.8)',
                  backdropFilter: 'blur(10px)'
                }}>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Model</TableCell>
                        <TableCell>Provider</TableCell>
                        <TableCell>Type</TableCell>
                        <TableCell>Last Updated</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {models.slice(0, 15).map((model, index) => (
                        <TableRow key={index} hover>
                          <TableCell>
                            <Box display="flex" alignItems="center">
                              <Avatar sx={{ mr: 2, bgcolor: 'secondary.main', width: 32, height: 32 }}>
                                <PsychologyIcon />
                              </Avatar>
                              <Box>
                                <Typography variant="body2" fontWeight="medium">
                                  {model.name || 'Unknown Model'}
                                </Typography>
                                <Typography variant="caption" color="text.secondary">
                                  {model.description || 'No description'}
                                </Typography>
                              </Box>
                            </Box>
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={model.provider || 'Unknown'}
                              color="info"
                              size="small"
                              variant="outlined"
                            />
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={model.type || 'Unknown'}
                              color="primary"
                              size="small"
                              variant="outlined"
                            />
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {model.last_updated ? new Date(model.last_updated).toLocaleString() : 'Never'}
                            </Typography>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              ) : (
                <Box 
                  sx={{ 
                    textAlign: 'center', 
                    py: 4,
                    border: '2px dashed',
                    borderColor: 'divider',
                    borderRadius: 1,
                    bgcolor: 'grey.50',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}
                >
                  <PsychologyIcon sx={{ fontSize: 48, color: 'grey.400', mb: 2 }} />
                  <Typography variant="h6" color="text.secondary" gutterBottom>
                    No Models Found
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    AI models will appear here after discovery
                  </Typography>
                </Box>
              )}
            </Box>
          </CardContent>
        </Card>
      </Box>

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
              onClick={() => window.location.reload()}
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

export default Dashboard;
