import React, { useState, useEffect, useMemo } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  IconButton,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Pagination,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Alert,
  CircularProgress,
  Grid,
  Toolbar,
  AppBar,
  Tooltip,
  Fade,
  Collapse,
  TablePagination,
  TableSortLabel,
  Checkbox,
  TableRow as MuiTableRow,
  alpha,
  useTheme,
  useMediaQuery,
  InputAdornment,
  OutlinedInput,
  Autocomplete,
  Badge,
  Skeleton,
  LinearProgress,
  Divider,
  Stack,
  Avatar,
  List,
  ListItemIcon,
  ListItemText,
  Menu,
  ListItem,
  Switch,
  FormControlLabel,
  ToggleButton,
  ToggleButtonGroup,
  CardHeader,
  CardActions,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  AlertTitle,
  Backdrop,
  SpeedDial,
  SpeedDialAction,
  SpeedDialIcon,
  Fab,
  Zoom,
  Slide,
  Grow,
  Fade as MuiFade,
} from '@mui/material';
import {
  Delete as DeleteIcon,
  Edit as EditIcon,
  Search as SearchIcon,
  FilterList as FilterIcon,
  Refresh as RefreshIcon,
  Add as AddIcon,
  MoreVert as MoreVertIcon,
  Visibility as VisibilityIcon,
  Download as DownloadIcon,
  Upload as UploadIcon,
  Settings as SettingsIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Lock as LockIcon,
  Close as CloseIcon,
  ExpandMore as ExpandMoreIcon,
  Sort as SortIcon,
  ViewList as ViewListIcon,
  ViewModule as ViewModuleIcon,
  ViewComfy as ViewComfyIcon,
  Tune as TuneIcon,
  Clear as ClearIcon,
  Save as SaveIcon,
  Cancel as CancelIcon,
  PlayArrow as PlayIcon,
  Stop as StopIcon,
  Pause as PauseIcon,
  RestartAlt as RestartIcon,
  Analytics as AnalyticsIcon,
  Timeline as TimelineIcon,
  Speed as SpeedIcon,
  Memory as MemoryIcon,
  Storage as StorageIcon,
  NetworkCheck as NetworkIcon,
  Security as SecurityIcon,
  Code as CodeIcon,
  BugReport as BugIcon,
  Build as BuildIcon,
  Extension as ExtensionIcon,
  Psychology as PsychologyIcon,
  SmartToy as SmartToyIcon,
  AutoAwesome as AutoAwesomeIcon,
  Rocket as RocketIcon,
  Star as StarIcon,
  StarBorder as StarBorderIcon,
  Favorite as FavoriteIcon,
  FavoriteBorder as FavoriteBorderIcon,
  Bookmark as BookmarkIcon,
  BookmarkBorder as BookmarkBorderIcon,
  Share as ShareIcon,
  ContentCopy as CopyIcon,
  OpenInNew as OpenInNewIcon,
  Launch as LaunchIcon,
  Link as LinkIcon,
  LinkOff as LinkOffIcon,
  Sync as SyncIcon,
  SyncAlt as SyncAltIcon,
  Cached as CachedIcon,
  Autorenew as AutorenewIcon,
  Loop as LoopIcon,
  Repeat as RepeatIcon,
  Replay as ReplayIcon,
  Undo as UndoIcon,
  Redo as RedoIcon,
  History as HistoryIcon,
  Schedule as ScheduleIcon,
  AccessTime as AccessTimeIcon,
  Event as EventIcon,
  CalendarToday as CalendarIcon,
  Today as TodayIcon,
  DateRange as DateRangeIcon,
  EventNote as EventNoteIcon,
  EventAvailable as EventAvailableIcon,
  EventBusy as EventBusyIcon,
  EventSeat as EventSeatIcon,
  EventRepeat as EventRepeatIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useApi } from '../services/api';
import { usePollingContext } from '../contexts/PollingContext';

function Agents() {
  // State management
  const [agents, setAgents] = useState([]);
  const [totalAgents, setTotalAgents] = useState(0); // Total count from database
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  
  // Pagination and sorting
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(50);
  const [orderBy, setOrderBy] = useState('last_seen');
  const [order, setOrder] = useState('desc');
  
  // Search and filters
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [frameworkFilter, setFrameworkFilter] = useState('');
  const [providerFilter, setProviderFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [tagsFilter, setTagsFilter] = useState([]);
  const [dateRangeFilter, setDateRangeFilter] = useState({ start: null, end: null });
  
  // UI state
  const [selectedAgents, setSelectedAgents] = useState([]);
  const [viewMode, setViewMode] = useState('table'); // 'table', 'grid', 'list'
  const [showFilters, setShowFilters] = useState(false);
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);
  // Removed dense feature
  const [anchorEl, setAnchorEl] = useState(null);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [agentToDelete, setAgentToDelete] = useState(null);
  const [bulkActionMenu, setBulkActionMenu] = useState(null);
  const [speedDialOpen, setSpeedDialOpen] = useState(false);
  
  // Data
  const [stats, setStats] = useState(null);
  const [activityData, setActivityData] = useState(null);
  const [availableTags, setAvailableTags] = useState([]);
  const [availableFrameworks, setAvailableFrameworks] = useState([]);
  const [availableProviders, setAvailableProviders] = useState([]);
  const [availableTypes, setAvailableTypes] = useState([]);
  const [retryCount, setRetryCount] = useState(0);
  const [maxRetries] = useState(3);

  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const isTablet = useMediaQuery(theme.breakpoints.down('lg'));
  const navigate = useNavigate();
  const api = useApi();
  const { shouldPoll, isAutoScanMode, scanInProgress } = usePollingContext();

  // Agents page should fetch data on load for data view
  useEffect(() => {
    fetchAgents();
    fetchStats();
  }, []);

  // Fetch data when filters change
  useEffect(() => {
    fetchAgents();
  }, [page, rowsPerPage, orderBy, order, searchTerm, statusFilter, frameworkFilter, providerFilter, typeFilter, tagsFilter, dateRangeFilter]);

  // Fetch data when scan starts/stops (auto mode)
  useEffect(() => {
    if (isAutoScanMode && scanInProgress) {
      fetchAgents();
    }
  }, [isAutoScanMode, scanInProgress]);

  // Manual retry function
  const handleRetry = () => {
    setRetryCount(0);
    setError(null);
    fetchAgents();
  };

  const fetchAgents = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const params = {
        skip: page * rowsPerPage,
        limit: rowsPerPage,
        sort_by: orderBy,
        sort_order: order,
      };

      if (statusFilter) params.status = statusFilter;
      if (frameworkFilter) params.framework = frameworkFilter;
      if (providerFilter) params.provider = providerFilter;
      if (typeFilter) params.type = typeFilter;
      if (tagsFilter.length > 0) params.tags = tagsFilter;

      const data = await api.get('/agents', { params }).catch(err => {
        if (err.isNotFound) {
          return []; // Return empty array for 404, don't retry
        }
        throw err; // Re-throw other errors
      });
      setAgents(Array.isArray(data) ? data : []);
      
      // Reset retry count on successful fetch
      setRetryCount(0);
      
      // Extract unique values for filters
      const agentData = Array.isArray(data) ? data : [];
      const frameworks = [...new Set(agentData.map(agent => agent.framework).filter(Boolean))];
      const providers = [...new Set(agentData.map(agent => agent.metadata?.provider).filter(Boolean))];
      const types = [...new Set(agentData.map(agent => agent.type).filter(Boolean))];
      const tags = [...new Set(agentData.flatMap(agent => agent.tags || []))];
      
      setAvailableFrameworks(frameworks);
      setAvailableProviders(providers);
      setAvailableTypes(types);
      setAvailableTags(tags);
      
    } catch (err) {
      console.error('Error fetching agents:', err);
      
      // Increment retry count
      const newRetryCount = retryCount + 1;
      setRetryCount(newRetryCount);
      
      if (newRetryCount >= maxRetries) {
        setError(`Failed to fetch agents after ${maxRetries} attempts: ${err.message}`);
        setAgents([]); // Set empty array to prevent further retries
      } else {
        setError(`Retrying... (${newRetryCount}/${maxRetries}): ${err.message}`);
        // Don't set loading to false, let it retry
        return;
      }
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      console.log('🔍 Fetching agents stats...');
      const data = await api.get('/agents/stats/summary').catch(err => {
        if (err.isNotFound) {
          return {}; // Return empty object for 404, don't retry
        }
        throw err; // Re-throw other errors
      });
      console.log('📊 Agents stats received:', data);
      setStats(data);
      const totalCount = data.total_agents || 0;
      console.log('📈 Setting totalAgents to:', totalCount);
      setTotalAgents(totalCount); // Set total count from database
    } catch (err) {
      console.error('Error fetching stats:', err);
    }
  };

  const fetchActivityData = async () => {
    try {
      const data = await api.get('/agents/stats/activity', { params: { hours: 24 } }).catch(err => {
        if (err.isNotFound) {
          return []; // Return empty array for 404, don't retry
        }
        throw err; // Re-throw other errors
      });
      setActivityData(data);
    } catch (err) {
      console.error('Error fetching activity data:', err);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      await fetchAgents();
    } catch (err) {
      console.error('Error refreshing agents:', err);
    } finally {
      setRefreshing(false);
    }
  };

  const handleSort = (property) => {
    const isAsc = orderBy === property && order === 'asc';
    setOrder(isAsc ? 'desc' : 'asc');
    setOrderBy(property);
  };

  const handleSelectAllClick = (event) => {
    if (event.target.checked) {
      const newSelected = filteredAgents.map((agent) => agent.agent_id);
      setSelectedAgents(newSelected);
      return;
    }
    setSelectedAgents([]);
  };

  const handleSelectClick = (agentId) => {
    const selectedIndex = selectedAgents.indexOf(agentId);
    let newSelected = [];

    if (selectedIndex === -1) {
      newSelected = newSelected.concat(selectedAgents, agentId);
    } else if (selectedIndex === 0) {
      newSelected = newSelected.concat(selectedAgents.slice(1));
    } else if (selectedIndex === selectedAgents.length - 1) {
      newSelected = newSelected.concat(selectedAgents.slice(0, -1));
    } else if (selectedIndex > 0) {
      newSelected = newSelected.concat(
        selectedAgents.slice(0, selectedIndex),
        selectedAgents.slice(selectedIndex + 1),
      );
    }

    setSelectedAgents(newSelected);
  };

  const handleDeleteClick = (agent) => {
    setAgentToDelete(agent);
    setDeleteDialogOpen(true);
  };

  const handleDeleteConfirm = async () => {
    try {
      await api.delete(`/agents/${agentToDelete.agent_id}`);
      setDeleteDialogOpen(false);
      setAgentToDelete(null);
      await fetchAgents();
    } catch (err) {
      console.error('Error deleting agent:', err);
    }
  };

  const handleStatusChange = async (agent, newStatus) => {
    try {
      await api.put(`/agents/${agent.agent_id}/status`, null, { params: { status: newStatus } });
      await fetchAgents();
    } catch (err) {
      console.error('Error updating agent status:', err);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'success';
      case 'inactive': return 'default';
      case 'error': return 'error';
      case 'warning': return 'warning';
      default: return 'default';
    }
  };

  // Check if agent has vulnerabilities (for backward compatibility)
  const hasVulnerabilities = (agent) => {
    const vulnerabilityKeywords = [
      'gpt', 'claude', 'gemini', 'llama', 'palm', 'mistral', 
      'stable diffusion', 'dalle', 'deepseek', 'replit'
    ];
    
    const agentName = agent.name?.toLowerCase() || '';
    const agentFramework = agent.framework?.toLowerCase() || '';
    const agentType = agent.type?.toLowerCase() || '';
    const agentDescription = agent.description?.toLowerCase() || '';
    const agentTags = agent.tags?.join(' ').toLowerCase() || '';
    const agentMetadata = JSON.stringify(agent.metadata || {}).toLowerCase();
    
    return vulnerabilityKeywords.some(keyword => 
      agentName.includes(keyword) || 
      agentFramework.includes(keyword) ||
      agentType.includes(keyword) ||
      agentDescription.includes(keyword) ||
      agentTags.includes(keyword) ||
      agentMetadata.includes(keyword)
    );
  };

  // Check if agent has vulnerabilities and get the corresponding model ID
  const getVulnerabilityModelId = (agent) => {
    const vulnerabilityKeywords = [
      'gpt', 'claude', 'gemini', 'llama', 'palm', 'mistral', 
      'stable diffusion', 'dalle', 'deepseek', 'replit'
    ];
    
    const agentName = agent.name?.toLowerCase() || '';
    const agentFramework = agent.framework?.toLowerCase() || '';
    const agentType = agent.type?.toLowerCase() || '';
    const agentDescription = agent.description?.toLowerCase() || '';
    const agentTags = agent.tags?.join(' ').toLowerCase() || '';
    const agentMetadata = JSON.stringify(agent.metadata || {}).toLowerCase();
    
    const hasVulnerability = vulnerabilityKeywords.some(keyword => 
      agentName.includes(keyword) || 
      agentFramework.includes(keyword) ||
      agentType.includes(keyword) ||
      agentDescription.includes(keyword) ||
      agentTags.includes(keyword) ||
      agentMetadata.includes(keyword)
    );
    
    if (!hasVulnerability) return null;
    
    // Map keywords to vulnerability model IDs
    const modelKeywordMap = {
      'gpt': 'gpt-4',
      'chatgpt': 'gpt-4',
      'openai': 'gpt-4',
      'claude': 'claude-3',
      'anthropic': 'claude-3',
      'gemini': 'gemini-pro',
      'google': 'gemini-pro',
      'llama': 'llama-2',
      'meta': 'llama-2',
      'palm': 'palm-2',
      'mistral': 'mistral-7b',
      'stable diffusion': 'stable-diffusion',
      'stable': 'stable-diffusion',
      'dalle': 'dalle-3',
      'deepseek': 'deepseek-coder',
      'replit': 'replit-ghostwriter'
    };
    
    // Find the first matching keyword and return corresponding model ID
    for (const [keyword, modelId] of Object.entries(modelKeywordMap)) {
      if (agentName.includes(keyword) || 
          agentFramework.includes(keyword) ||
          agentType.includes(keyword) ||
          agentDescription.includes(keyword) ||
          agentTags.includes(keyword) ||
          agentMetadata.includes(keyword)) {
        return modelId;
      }
    }
    
    return null;
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'active': return <CheckCircleIcon />;
      case 'inactive': return <PauseIcon />;
      case 'error': return <ErrorIcon />;
      case 'warning': return <WarningIcon />;
      default: return <InfoIcon />;
    }
  };

  const getFrameworkIcon = (framework) => {
    switch (framework?.toLowerCase()) {
      case 'fastapi': return <RocketIcon />;
      case 'pytorch': return <PsychologyIcon />;
      case 'tensorflow': return <BuildIcon />;
      case 'huggingface': return <SmartToyIcon />;
      case 'langchain': return <ExtensionIcon />;
      case 'openai': return <AutoAwesomeIcon />;
      default: return <CodeIcon />;
    }
  };

  const filteredAgents = useMemo(() => {
    return agents.filter(agent => {
      const matchesSearch = !searchTerm || 
        agent.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        agent.type?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        agent.framework?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        agent.description?.toLowerCase().includes(searchTerm.toLowerCase());
      
      const matchesStatus = !statusFilter || agent.status === statusFilter;
      const matchesFramework = !frameworkFilter || agent.framework === frameworkFilter;
      const matchesProvider = !providerFilter || agent.metadata?.provider === providerFilter;
      const matchesType = !typeFilter || agent.type === typeFilter;
      const matchesTags = tagsFilter.length === 0 || tagsFilter.some(tag => agent.tags?.includes(tag));
      
      return matchesSearch && matchesStatus && matchesFramework && matchesProvider && matchesType && matchesTags;
    });
  }, [agents, searchTerm, statusFilter, frameworkFilter, providerFilter, typeFilter, tagsFilter]);

  const isSelected = (agentId) => selectedAgents.indexOf(agentId) !== -1;

  const LoadingSkeleton = () => (
    <Box sx={{ width: '100%' }}>
      {[...Array(5)].map((_, index) => (
        <Skeleton key={index} variant="rectangular" height={60} sx={{ mb: 1 }} />
      ))}
    </Box>
  );

  const StatsCard = ({ title, value, icon, color, trend, trendValue, disabled = false, onClick }) => (
    <Card sx={{ 
      height: 140, // Fixed height for consistency
      background: disabled 
        ? `linear-gradient(135deg, ${theme.palette[color].main}08, ${theme.palette[color].main}03)` 
        : `linear-gradient(135deg, ${theme.palette[color].main}15, ${theme.palette[color].main}05)`,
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
      <CardContent>
        <Box display="flex" alignItems="center" justifyContent="space-between">
          <Box>
            <Typography color="text.secondary" gutterBottom variant="body2">
              {title}
            </Typography>
            <Typography variant="h4" component="div" color={`${color}.main`}>
              {value}
            </Typography>
            {trend && (
              <Box display="flex" alignItems="center" mt={1}>
                {trend === 'up' ? <TrendingUpIcon color="success" /> : <TrendingDownIcon color="error" />}
                <Typography variant="body2" color={trend === 'up' ? 'success.main' : 'error.main'} ml={0.5}>
                  {trendValue}%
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

  if (loading && agents.length === 0) {
    return (
      <Box sx={{ width: '100%', minHeight: 'calc(100vh - 140px)' }}>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
          <Skeleton variant="text" width={200} height={40} />
          <Skeleton variant="rectangular" width={120} height={40} />
        </Box>
        <LoadingSkeleton />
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
      overflow: 'hidden'
    }}>
      {/* Header Section */}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3} sx={{ px: 0 }}>
        <Box>
          <Typography variant="h4" gutterBottom sx={{ 
            background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
            backgroundClip: 'text',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            fontWeight: 700
          }}>
            AI Agents
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Discover, monitor, and manage your AI agents
          </Typography>
        </Box>
        <Stack direction="row" spacing={2}>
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
            {refreshing ? 'Loading...' : 'Refresh'}
          </Button>
          <Tooltip title="Coming Soon - Agent creation will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <Button
                variant="contained"
                startIcon={<AddIcon />}
                disabled={true}
                sx={{ 
                  background: `linear-gradient(45deg, ${theme.palette.primary.main}40, ${theme.palette.secondary.main}40)`,
                  borderRadius: 2,
                  textTransform: 'none',
                  fontWeight: 600,
                  px: 3,
                  py: 1,
                  opacity: 0.6,
                  cursor: 'not-allowed',
                  '&:hover': {
                    background: `linear-gradient(45deg, ${theme.palette.primary.main}40, ${theme.palette.secondary.main}40)`,
                    transform: 'none',
                    boxShadow: 'none'
                  },
                  transition: 'all 0.3s ease'
                }}
              >
                Add Agent
              </Button>
              <Box
                sx={{
                  position: 'absolute',
                  top: 4,
                  right: 4,
                  bgcolor: 'rgba(0,0,0,0.7)',
                  borderRadius: '50%',
                  p: 0.5,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center'
                }}
              >
                <LockIcon sx={{ fontSize: 14, color: 'white' }} />
              </Box>
            </Box>
          </Tooltip>
        </Stack>
      </Box>

      {/* Stats Cards */}
      <Grid container spacing={3} mb={3}>
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="Total Agents"
            value={totalAgents}
            icon={<SmartToyIcon />}
            color="primary"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Tooltip title="Coming Soon - Agent status monitoring will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <StatsCard
                title="Active Agents"
                value={0}
                icon={<CheckCircleIcon />}
                color="success"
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
          <Tooltip title="Coming Soon - Agent status monitoring will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <StatsCard
                title="Inactive Agents"
                value={0}
                icon={<PauseIcon />}
                color="warning"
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
          <Tooltip title="Coming Soon - Agent status monitoring will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <StatsCard
                title="Error Agents"
                value={0}
                icon={<ErrorIcon />}
                color="error"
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
      </Grid>

      {/* Search and Filter Controls */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <SearchIcon color="primary" />
            Search & Filter Agents
          </Typography>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                size="small"
                placeholder="Search agents, frameworks, or descriptions..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                InputProps={{
                  startAdornment: <SearchIcon sx={{ mr: 1, color: 'text.secondary' }} />
                }}
              />
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth size="small">
                <InputLabel>Status</InputLabel>
                <Select
                  value={statusFilter}
                  label="Status"
                  onChange={(e) => setStatusFilter(e.target.value)}
                >
                  <MenuItem value="">All Status</MenuItem>
                  <MenuItem value="active">Active</MenuItem>
                  <MenuItem value="inactive">Inactive</MenuItem>
                  <MenuItem value="error">Error</MenuItem>
                  <MenuItem value="warning">Warning</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth size="small">
                <InputLabel>Framework</InputLabel>
                <Select
                  value={frameworkFilter}
                  label="Framework"
                  onChange={(e) => setFrameworkFilter(e.target.value)}
                >
                  <MenuItem value="">All Frameworks</MenuItem>
                  {availableFrameworks.map((framework) => (
                    <MenuItem key={framework} value={framework}>
                      <Box display="flex" alignItems="center">
                        {getFrameworkIcon(framework)}
                        <Typography ml={1}>{framework}</Typography>
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth size="small">
                <InputLabel>Provider</InputLabel>
                <Select
                  value={providerFilter}
                  label="Provider"
                  onChange={(e) => setProviderFilter(e.target.value)}
                >
                  <MenuItem value="">All Providers</MenuItem>
                  {availableProviders.map((provider) => (
                    <MenuItem key={provider} value={provider}>{provider}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <Button
                fullWidth
                variant="outlined"
                onClick={() => {
                  setSearchTerm('');
                  setStatusFilter('');
                  setFrameworkFilter('');
                  setProviderFilter('');
                  setTypeFilter('');
                  setTagsFilter([]);
                }}
                startIcon={<ClearIcon />}
              >
                Clear
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Main Content */}
      <Card sx={{ 
        flex: 1, 
        display: 'flex', 
        flexDirection: 'column', 
        width: '100%', 
        maxWidth: '100%', 
        minHeight: 0, 
        borderRadius: 2, 
        overflow: 'hidden',
        p: 2
      }}>
        <Box sx={{ 
          display: 'flex', 
          justifyContent: 'flex-start', 
          alignItems: 'center',
          mb: 2,
          px: 2,
          py: 1
        }}>
          <Typography variant="h6" sx={{ fontWeight: 600 }}>
            Agents ({filteredAgents.length})
          </Typography>
        </Box>
        
        <Box sx={{ flex: 1, width: '100%', maxWidth: '100%', minHeight: 0, overflow: 'hidden' }}>
          {loading ? (
            <LoadingSkeleton />
          ) : (
            <TableContainer 
              component={Paper} 
              sx={{ 
                width: '100%',
                maxWidth: '100%',
                height: '100%',
                overflow: 'auto',
                borderRadius: 2,
                border: '1px solid',
                borderColor: 'divider',
                boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
                background: '#ffffff',
                '& .MuiTable-root': {
                  width: '100%',
                  minWidth: '100%'
                },
                '&::-webkit-scrollbar': {
                  width: '6px',
                  height: '6px'
                },
                '&::-webkit-scrollbar-track': {
                  background: alpha(theme.palette.grey[300], 0.3),
                  borderRadius: '3px'
                },
                '&::-webkit-scrollbar-thumb': {
                  background: alpha(theme.palette.primary.main, 0.4),
                  borderRadius: '3px',
                  '&:hover': {
                    background: alpha(theme.palette.primary.main, 0.6)
                  }
                }
              }}
            >
              <Table stickyHeader size="medium" sx={{ 
                width: '100%', 
                minWidth: '100%',
                tableLayout: 'auto',
                '& .MuiTableCell-root': {
                  verticalAlign: 'middle',
                  padding: '16px 12px',
                  borderBottom: '1px solid rgba(224, 224, 224, 0.6)',
                  fontSize: '0.875rem',
                  whiteSpace: 'nowrap'
                },
                '& .MuiTableHead-root .MuiTableCell-root': {
                  padding: '16px 12px',
                  backgroundColor: alpha(theme.palette.primary.main, 0.06),
                  fontWeight: 700,
                  fontSize: '0.875rem',
                  color: theme.palette.primary.main,
                  borderBottom: `2px solid ${theme.palette.primary.main}`,
                  textTransform: 'uppercase',
                  letterSpacing: '0.5px'
                },
                '& .MuiTableRow-root:hover .MuiTableCell-root': {
                  backgroundColor: alpha(theme.palette.primary.main, 0.03)
                },
                '& .MuiTableRow-root:nth-of-type(even)': {
                  backgroundColor: alpha(theme.palette.grey[50], 0.5)
                }
              }}>
                <TableHead>
                  <TableRow>
                    <TableCell padding="checkbox" sx={{ width: '48px', minWidth: '48px' }}>
                      <Checkbox
                        indeterminate={selectedAgents.length > 0 && selectedAgents.length < filteredAgents.length}
                        checked={filteredAgents.length > 0 && selectedAgents.length === filteredAgents.length}
                        onChange={handleSelectAllClick}
                      />
                    </TableCell>
                    <TableCell sx={{ width: '25%', minWidth: '200px' }}>
                      <TableSortLabel
                        active={orderBy === 'name'}
                        direction={orderBy === 'name' ? order : 'asc'}
                        onClick={() => handleSort('name')}
                      >
                        Name
                      </TableSortLabel>
                    </TableCell>
                    <TableCell sx={{ width: '15%', minWidth: '120px' }}>Type</TableCell>
                    <TableCell sx={{ width: '15%', minWidth: '120px' }}>Framework</TableCell>
                    <TableCell sx={{ width: '12%', minWidth: '100px' }}>Status</TableCell>
                    <TableCell align="center" sx={{ width: '15%', minWidth: '120px' }}>Actions</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {filteredAgents.map((agent) => {
                    const isItemSelected = isSelected(agent.agent_id);
                    return (
                      <TableRow
                        key={agent.agent_id}
                        hover
                        selected={isItemSelected}
                        sx={{ 
                          '&:nth-of-type(odd)': { backgroundColor: alpha(theme.palette.primary.main, 0.02) },
                          '&:hover': { 
                            backgroundColor: alpha(theme.palette.primary.main, 0.08),
                            transform: 'translateY(-1px)',
                            boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
                            transition: 'all 0.2s ease-in-out'
                          },
                          transition: 'all 0.2s ease-in-out'
                        }}
                      >
                        <TableCell padding="checkbox" sx={{ width: '48px', minWidth: '48px' }}>
                          <Checkbox
                            checked={isItemSelected}
                            onChange={() => handleSelectClick(agent.agent_id)}
                          />
                        </TableCell>
                        <TableCell sx={{ width: '25%', minWidth: '200px' }}>
                          <Box display="flex" alignItems="flex-start" sx={{ gap: 1.5 }}>
                            <Avatar sx={{ width: 36, height: 36, bgcolor: 'primary.main', flexShrink: 0 }}>
                              {getFrameworkIcon(agent.framework)}
                            </Avatar>
                            <Box sx={{ minWidth: 0, flex: 1 }}>
                              <Typography
                                variant="body2"
                                sx={{ 
                                  cursor: 'pointer', 
                                  color: 'primary.main',
                                  fontWeight: 600,
                                  wordBreak: 'break-word',
                                  lineHeight: 1.3,
                                  mb: 0.5,
                                  '&:hover': { textDecoration: 'underline' }
                                }}
                                onClick={() => navigate(`/agents/${agent.agent_id}`)}
                              >
                                {agent.name}
                              </Typography>
                              <Typography 
                                variant="caption" 
                                color="text.secondary"
                                sx={{
                                  wordBreak: 'break-word',
                                  lineHeight: 1.3,
                                  display: 'block'
                                }}
                              >
                                {agent.description}
                              </Typography>
                            </Box>
                          </Box>
                        </TableCell>
                        <TableCell sx={{ width: '15%', minWidth: '120px' }}>
                          <Chip
                            label={agent.type}
                            size="small"
                            variant="outlined"
                            color="default"
                            sx={{ fontSize: '0.75rem' }}
                          />
                        </TableCell>
                        <TableCell sx={{ width: '15%', minWidth: '120px' }}>
                          <Box display="flex" alignItems="center" sx={{ gap: 1 }}>
                            {getFrameworkIcon(agent.framework)}
                            <Typography variant="body2" sx={{ fontSize: '0.875rem' }}>
                              {agent.framework || 'N/A'}
                            </Typography>
                          </Box>
                        </TableCell>
                        <TableCell sx={{ width: '12%', minWidth: '100px' }}>
                          <Chip
                            icon={getStatusIcon(agent.status)}
                            label={agent.status}
                            color={getStatusColor(agent.status)}
                            size="small"
                            variant="filled"
                            sx={{ fontSize: '0.75rem' }}
                          />
                        </TableCell>
                        <TableCell align="center" sx={{ width: '15%', minWidth: '120px' }}>
                          <Box display="flex" alignItems="center" justifyContent="center" sx={{ gap: 1 }}>
                            <Tooltip title="View Details">
                              <IconButton
                                size="small"
                                onClick={() => navigate(`/agents/${agent.agent_id}`)}
                                sx={{ 
                                  color: 'primary.main',
                                  '&:hover': { 
                                    backgroundColor: alpha(theme.palette.primary.main, 0.1),
                                    transform: 'scale(1.1)'
                                  },
                                  transition: 'all 0.2s ease-in-out'
                                }}
                              >
                                <VisibilityIcon fontSize="small" />
                              </IconButton>
                            </Tooltip>
                            {getVulnerabilityModelId(agent) && (
                              <Tooltip title="View Vulnerabilities">
                                <IconButton
                                  size="small"
                                  onClick={() => {
                                    const modelId = getVulnerabilityModelId(agent);
                                    navigate(`/vulnerabilities?expanded=${modelId}`);
                                  }}
                                  sx={{ 
                                    color: 'warning.main',
                                    '&:hover': { 
                                      backgroundColor: alpha(theme.palette.warning.main, 0.1),
                                      transform: 'scale(1.1)'
                                    },
                                    transition: 'all 0.2s ease-in-out'
                                  }}
                                >
                                  <WarningIcon fontSize="small" />
                                </IconButton>
                              </Tooltip>
                            )}
                          </Box>
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </TableContainer>
          )}

          {agents.length === 0 && !loading && (
            <Box 
              sx={{ 
                textAlign: 'center', 
                py: 8,
                border: '2px dashed',
                borderColor: 'divider',
                borderRadius: 2,
                bgcolor: 'grey.50',
                mx: 2
              }}
            >
              <SmartToyIcon sx={{ fontSize: 64, color: 'grey.400', mb: 2 }} />
              <Typography variant="h6" color="text.secondary" gutterBottom>
                No Agents Found
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Try adjusting your filters or trigger a new scan to discover agents
              </Typography>
            </Box>
          )}
        </Box>

        {/* Pagination */}
        <TablePagination
          rowsPerPageOptions={[25, 50, 100]}
          component="div"
          count={totalAgents}
          rowsPerPage={rowsPerPage}
          page={page}
          onPageChange={(event, newPage) => setPage(newPage)}
          onRowsPerPageChange={(event) => {
            setRowsPerPage(parseInt(event.target.value, 10));
            setPage(0);
          }}
        />
      </Card>

      {/* Delete Confirmation Dialog */}
      <Dialog 
        open={deleteDialogOpen} 
        onClose={() => setDeleteDialogOpen(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>
          <Box display="flex" alignItems="center">
            <ErrorIcon color="error" sx={{ mr: 1 }} />
            Delete Agent
          </Box>
        </DialogTitle>
        <DialogContent>
          <Typography>
            Are you sure you want to delete the agent <strong>"{agentToDelete?.name}"</strong>?
          </Typography>
          <Typography variant="body2" color="text.secondary" mt={1}>
            This action cannot be undone and will permanently remove the agent from your system.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDeleteDialogOpen(false)}>Cancel</Button>
          <Button 
            onClick={handleDeleteConfirm} 
            color="error" 
            variant="contained"
            startIcon={<DeleteIcon />}
          >
            Delete
          </Button>
        </DialogActions>
      </Dialog>

      {/* Error Alert */}
      {error && (
        <Alert 
          severity="error" 
          sx={{ mt: 2 }}
          action={
            <Box>
              <Button
                color="inherit"
                size="small"
                onClick={handleRetry}
                sx={{ mr: 1 }}
              >
                Retry
              </Button>
              <IconButton
                aria-label="close"
                color="inherit"
                size="small"
                onClick={() => setError(null)}
              >
                <CloseIcon fontSize="inherit" />
              </IconButton>
            </Box>
          }
        >
          <AlertTitle>Error</AlertTitle>
          {error}
        </Alert>
      )}
    </Box>
  );
}

export default Agents;