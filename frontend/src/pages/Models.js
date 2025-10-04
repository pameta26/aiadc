import React, { useState, useEffect, useMemo, useRef, useCallback } from 'react';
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
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Alert,
  CircularProgress,
  Grid,
  Tooltip,
  Collapse,
  TablePagination,
  useTheme,
  useMediaQuery,
  InputAdornment,
  Skeleton,
  Stack,
  Avatar,
  FormControlLabel,
  Switch,
  AlertTitle,
  Checkbox,
  alpha,
} from '@mui/material';
import {
  Search as SearchIcon,
  FilterList as FilterIcon,
  Refresh as RefreshIcon,
  Add as AddIcon,
  Visibility as VisibilityIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Close as CloseIcon,
  ExpandMore as ExpandMoreIcon,
  Clear as ClearIcon,
  Pause as PauseIcon,
  Psychology as PsychologyIcon,
  SmartToy as SmartToyIcon,
  AutoAwesome as AutoAwesomeIcon,
  Rocket as RocketIcon,
  Build as BuildIcon,
  Code as CodeIcon,
  Cloud as CloudIcon,
  Extension as ExtensionIcon,
  Memory as MemoryIcon,
  PrecisionManufacturing as PrecisionManufacturingIcon,
  Biotech as BiotechIcon,
  Science as ScienceIcon,
  Functions as FunctionsIcon,
  TableChart as TableChartIcon,
  AutoFixHigh as AutoFixHighIcon,
  Translate as TranslateIcon,
  Summarize as SummarizeIcon,
  Quiz as QuizIcon,
  SentimentSatisfied as SentimentSatisfiedIcon,
  Person as PersonIcon,
  TextFields as TextFieldsIcon,
  RecordVoiceOver as RecordVoiceOverIcon,
  Recommend as RecommendIcon,
  GroupWork as GroupWorkIcon,
  Category as CategoryIcon,
  ShowChart as ShowChartIcon,
  ModelTraining as ModelTrainingIcon,
  Timeline as TimelineIcon,
  Lock as LockIcon,
  Sync as SyncIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useApi } from '../services/api';
import { usePollingContext } from '../contexts/PollingContext';

function Models() {
  // State management
  const [models, setModels] = useState([]);
  const [totalModels, setTotalModels] = useState(0); // Total count from database
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [autoRefresh, setAutoRefresh] = useState(false);
  const [refreshInterval, setRefreshInterval] = useState(30000); // 30 seconds
  const [pollingEnabled, setPollingEnabled] = useState(false);
  const [pollingInterval, setPollingInterval] = useState(60000); // 60 seconds
  
  // UI state
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);
  const [selectedModels, setSelectedModels] = useState([]);
  // Removed dense feature
  const [timeRange, setTimeRange] = useState('24h');
  const [filterStatus, setFilterStatus] = useState('');
  const [filterProvider, setFilterProvider] = useState('');
  const [filterType, setFilterType] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  
  // Pagination
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(50);
  
  // Refs
  const refreshIntervalRef = useRef(null);
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const isTablet = useMediaQuery(theme.breakpoints.down('lg'));
  const api = useApi();
  const navigate = useNavigate();
  const { shouldPoll, isAutoScanMode, scanInProgress } = usePollingContext();

  // Fetch total count
  const fetchTotalCount = useCallback(async () => {
    try {
      const data = await api.get('/models/stats/summary').catch(err => {
        if (err.isNotFound) {
          return { total_models: 0 };
        }
        throw err;
      });
      setTotalModels(data.total_models || 0);
    } catch (err) {
      console.error('Error fetching total models count:', err);
    }
  }, [api]);

  // Fetch data
  const fetchModels = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      const params = {
        skip: page * rowsPerPage,
        limit: rowsPerPage,
      };

      if (searchTerm) params.search = searchTerm;
      if (filterStatus) params.status = filterStatus;
      if (filterProvider) params.provider = filterProvider;
      if (filterType) params.type = filterType;

      const data = await api.get('/models', { params }).catch(err => {
        if (err.isNotFound) {
          return []; // Return empty array for 404, don't retry
        }
        throw err; // Re-throw other errors
      });
      setModels(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching models:', err);
      throw err; // Re-throw for polling error handling
    } finally {
      setLoading(false);
    }
  }, [api, page, rowsPerPage, searchTerm, filterStatus, filterProvider, filterType]);

  // Models page should fetch data on load for data view
  useEffect(() => {
    fetchModels();
    fetchTotalCount();
  }, []);

  // Fetch data when filters change
  useEffect(() => {
    fetchModels();
  }, [page, rowsPerPage, searchTerm, filterStatus, filterProvider, filterType]);

  // Fetch data when scan starts/stops (auto mode only)
  useEffect(() => {
    if (isAutoScanMode && scanInProgress) {
      fetchModels();
    }
  }, [isAutoScanMode, scanInProgress]);

  // fetchModels memoized above

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      await fetchModels();
    } catch (err) {
      console.error('Error refreshing models:', err);
    } finally {
      setRefreshing(false);
    }
  };


  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'success';
      case 'inactive': return 'default';
      case 'error': return 'error';
      case 'warning': return 'warning';
      case 'training': return 'info';
      default: return 'default';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'active': return <CheckCircleIcon />;
      case 'inactive': return <PauseIcon />;
      case 'error': return <ErrorIcon />;
      case 'warning': return <WarningIcon />;
      case 'training': return <ModelTrainingIcon />;
      default: return <InfoIcon />;
    }
  };

  // Checkbox handling functions
  const handleSelectAllClick = (event) => {
    if (event.target.checked) {
      const newSelected = filteredModels.map((model) => model.model_id);
      setSelectedModels(newSelected);
    } else {
      setSelectedModels([]);
    }
  };

  const handleSelectClick = (modelId) => {
    const selectedIndex = selectedModels.indexOf(modelId);
    let newSelected = [];

    if (selectedIndex === -1) {
      newSelected = newSelected.concat(selectedModels, modelId);
    } else if (selectedIndex === 0) {
      newSelected = newSelected.concat(selectedModels.slice(1));
    } else if (selectedIndex === selectedModels.length - 1) {
      newSelected = newSelected.concat(selectedModels.slice(0, -1));
    } else if (selectedIndex > 0) {
      newSelected = newSelected.concat(
        selectedModels.slice(0, selectedIndex),
        selectedModels.slice(selectedIndex + 1),
      );
    }

    setSelectedModels(newSelected);
  };

  const isSelected = (modelId) => selectedModels.indexOf(modelId) !== -1;

  const getTypeIcon = (type) => {
    switch (type) {
      case 'llm': return <PsychologyIcon />;
      case 'embedding': return <FunctionsIcon />;
      case 'classification': return <TableChartIcon />;
      case 'generation': return <AutoFixHighIcon />;
      case 'translation': return <TranslateIcon />;
      case 'summarization': return <SummarizeIcon />;
      case 'question-answering': return <QuizIcon />;
      case 'sentiment': return <SentimentSatisfiedIcon />;
      case 'ner': return <PersonIcon />;
      case 'ocr': return <TextFieldsIcon />;
      case 'speech': return <RecordVoiceOverIcon />;
      case 'vision': return <VisibilityIcon />;
      case 'recommendation': return <RecommendIcon />;
      case 'anomaly': return <WarningIcon />;
      case 'forecasting': return <TrendingUpIcon />;
      case 'clustering': return <GroupWorkIcon />;
      case 'regression': return <ShowChartIcon />;
      case 'classification': return <CategoryIcon />;
      case 'generation': return <AutoFixHighIcon />;
      default: return <ScienceIcon />;
    }
  };

  const getProviderIcon = (provider) => {
    switch (provider) {
      case 'openai': return <AutoAwesomeIcon />;
      case 'anthropic': return <SmartToyIcon />;
      case 'huggingface': return <PsychologyIcon />;
      case 'cohere': return <RocketIcon />;
      case 'google': return <BuildIcon />;
      case 'microsoft': return <CodeIcon />;
      case 'amazon': return <CloudIcon />;
      case 'meta': return <ExtensionIcon />;
      case 'nvidia': return <MemoryIcon />;
      case 'intel': return <PrecisionManufacturingIcon />;
      case 'apple': return <BiotechIcon />;
      default: return <CloudIcon />;
    }
  };

  const filteredModels = useMemo(() => {
    return models.filter(model => {
      const matchesSearch = !searchTerm || 
        model.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        model.provider?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        model.type?.toLowerCase().includes(searchTerm.toLowerCase());
      
      const matchesStatus = !filterStatus || model.status === filterStatus;
      const matchesProvider = !filterProvider || model.provider === filterProvider;
      const matchesType = !filterType || model.type === filterType;
      
      return matchesSearch && matchesStatus && matchesProvider && matchesType;
    });
  }, [models, searchTerm, filterStatus, filterProvider, filterType]);

  // Function to check if a model has vulnerabilities (for backward compatibility)
  const hasVulnerabilities = (model) => {
    const vulnerabilityKeywords = ['gpt', 'claude', 'gemini', 'llama', 'palm', 'mistral', 'stable diffusion', 'dalle', 'deepseek', 'replit', 'torch'];
    const modelName = model.name?.toLowerCase() || '';
    const modelProvider = model.provider?.toLowerCase() || '';
    const modelType = model.type?.toLowerCase() || '';
    const modelDescription = model.description?.toLowerCase() || '';
    const modelTags = model.tags?.join(' ').toLowerCase() || '';
    const modelMetadata = JSON.stringify(model.metadata || {}).toLowerCase();
    
    return vulnerabilityKeywords.some(keyword => 
      modelName.includes(keyword) || 
      modelProvider.includes(keyword) || 
      modelType.includes(keyword) ||
      modelDescription.includes(keyword) ||
      modelTags.includes(keyword) ||
      modelMetadata.includes(keyword)
    );
  };

  // Function to get vulnerability model ID based on keywords
  const getVulnerabilityModelId = (model) => {
    const vulnerabilityKeywords = ['gpt', 'claude', 'gemini', 'llama', 'palm', 'mistral', 'stable diffusion', 'dalle', 'deepseek', 'replit'];
    const modelName = model.name?.toLowerCase() || '';
    const modelProvider = model.provider?.toLowerCase() || '';
    const modelType = model.type?.toLowerCase() || '';
    const modelDescription = model.description?.toLowerCase() || '';
    const modelTags = model.tags?.join(' ').toLowerCase() || '';
    const modelMetadata = JSON.stringify(model.metadata || {}).toLowerCase();
    
    const hasVulnerability = vulnerabilityKeywords.some(keyword => 
      modelName.includes(keyword) || 
      modelProvider.includes(keyword) || 
      modelType.includes(keyword) ||
      modelDescription.includes(keyword) ||
      modelTags.includes(keyword) ||
      modelMetadata.includes(keyword)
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
      'replit': 'replit-ghostwriter',
      'torch': 'torch'
    };
    
    // Find the first matching keyword and return corresponding model ID
    for (const [keyword, modelId] of Object.entries(modelKeywordMap)) {
      if (modelName.includes(keyword) || 
          modelProvider.includes(keyword) || 
          modelType.includes(keyword) ||
          modelDescription.includes(keyword) ||
          modelTags.includes(keyword) ||
          modelMetadata.includes(keyword)) {
        return modelId;
      }
    }
    
    return null;
  };

  const LoadingSkeleton = () => (
    <Box sx={{ width: '100%' }}>
      {[...Array(5)].map((_, index) => (
        <Skeleton key={index} variant="rectangular" height={60} sx={{ mb: 1 }} />
      ))}
    </Box>
  );

  if (loading && !models.length) {
    return (
      <Box sx={{ width: '100%', minHeight: 'calc(100vh - 140px)' }}>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
          <Skeleton variant="text" width={300} height={40} />
          <Skeleton variant="rectangular" width={200} height={40} />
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
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" gutterBottom sx={{ 
            background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
            backgroundClip: 'text',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            fontWeight: 700
          }}>
            AI Models
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Discover and manage AI models across your infrastructure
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
            {refreshing ? 'Loading...' : 'Refresh'}
          </Button>
          <Tooltip title="Coming Soon - Model creation will be available in a future update" arrow>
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
                Add Model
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
      <Grid container spacing={3} mb={3} sx={{ width: '100%', maxWidth: '100%' }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ 
            height: 140, // Fixed height for consistency
            background: `linear-gradient(135deg, ${theme.palette.primary.main}15, ${theme.palette.primary.main}05)`,
            border: `3px solid #87CEEB`, // Strong light blue boundary
            position: 'relative',
            overflow: 'hidden',
            borderRadius: 2,
            boxShadow: '0 8px 25px rgba(135, 206, 235, 0.3), 0 4px 10px rgba(135, 206, 235, 0.2), 0 2px 4px rgba(0,0,0,0.06)',
            transform: 'translateY(0)',
            transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            cursor: 'pointer',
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
                    Total Models
                  </Typography>
                  <Typography variant="h4" component="div" color="primary.main">
                    {totalModels}
                  </Typography>
                </Box>
                <Avatar sx={{ bgcolor: 'primary.main', width: 56, height: 56 }}>
                  <ScienceIcon />
                </Avatar>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Tooltip title="Coming Soon - Active model monitoring will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <Card sx={{ 
                height: 140, // Fixed height for consistency
                background: `linear-gradient(135deg, ${theme.palette.success.main}08, ${theme.palette.success.main}03)`,
                border: `3px solid #87CEEB`, // Strong light blue boundary
                position: 'relative',
                overflow: 'hidden',
                opacity: 0.6,
                cursor: 'not-allowed',
                borderRadius: 2,
                boxShadow: '0 4px 8px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.06)'
              }}>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box flex={1}>
                      <Typography color="text.secondary" gutterBottom variant="body2">
                        Active Models
                      </Typography>
                      <Typography variant="h4" component="div" color="success.main">
                        0
                      </Typography>
                    </Box>
                    <Avatar sx={{ bgcolor: 'success.main', width: 56, height: 56 }}>
                      <CheckCircleIcon />
                    </Avatar>
                  </Box>
                </CardContent>
              </Card>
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
          <Tooltip title="Coming Soon - Training status monitoring will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <Card sx={{ 
                height: 140, // Fixed height for consistency
                background: `linear-gradient(135deg, ${theme.palette.info.main}08, ${theme.palette.info.main}03)`,
                border: `3px solid #87CEEB`, // Strong light blue boundary
                position: 'relative',
                overflow: 'hidden',
                opacity: 0.6,
                cursor: 'not-allowed',
                borderRadius: 2,
                boxShadow: '0 4px 8px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.06)'
              }}>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box flex={1}>
                      <Typography color="text.secondary" gutterBottom variant="body2">
                        Training
                      </Typography>
                      <Typography variant="h4" component="div" color="info.main">
                        0
                      </Typography>
                    </Box>
                    <Avatar sx={{ bgcolor: 'info.main', width: 56, height: 56 }}>
                      <ModelTrainingIcon />
                    </Avatar>
                  </Box>
                </CardContent>
              </Card>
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
          <Tooltip title="Coming Soon - Recent activity monitoring will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
              <Card sx={{ 
                height: 140, // Fixed height for consistency
                background: `linear-gradient(135deg, ${theme.palette.warning.main}08, ${theme.palette.warning.main}03)`,
                border: `3px solid #87CEEB`, // Strong light blue boundary
                position: 'relative',
                overflow: 'hidden',
                opacity: 0.6,
                cursor: 'not-allowed',
                borderRadius: 2,
                boxShadow: '0 4px 8px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.06)'
              }}>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box flex={1}>
                      <Typography color="text.secondary" gutterBottom variant="body2">
                        Recent Activity
                      </Typography>
                      <Typography variant="h4" component="div" color="warning.main">
                        0
                      </Typography>
                    </Box>
                    <Avatar sx={{ bgcolor: 'warning.main', width: 56, height: 56 }}>
                      <TimelineIcon />
                    </Avatar>
                  </Box>
                </CardContent>
              </Card>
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
            Search & Filter Models
          </Typography>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                size="small"
                placeholder="Search models, providers, or descriptions..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                InputProps={{
                  startAdornment: <SearchIcon sx={{ mr: 1, color: 'text.secondary' }} />
                }}
              />
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth size="small">
                <InputLabel>Provider</InputLabel>
                <Select
                  value={filterProvider}
                  label="Provider"
                  onChange={(e) => setFilterProvider(e.target.value)}
                >
                  <MenuItem value="">All Providers</MenuItem>
                  <MenuItem value="openai">OpenAI</MenuItem>
                  <MenuItem value="anthropic">Anthropic</MenuItem>
                  <MenuItem value="huggingface">Hugging Face</MenuItem>
                  <MenuItem value="google">Google</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth size="small">
                <InputLabel>Type</InputLabel>
                <Select
                  value={filterType}
                  label="Type"
                  onChange={(e) => setFilterType(e.target.value)}
                >
                  <MenuItem value="">All Types</MenuItem>
                  <MenuItem value="llm">LLM</MenuItem>
                  <MenuItem value="embedding">Embedding</MenuItem>
                  <MenuItem value="classification">Classification</MenuItem>
                  <MenuItem value="generation">Generation</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth size="small">
                <InputLabel>Status</InputLabel>
                <Select
                  value={filterStatus}
                  label="Status"
                  onChange={(e) => setFilterStatus(e.target.value)}
                >
                  <MenuItem value="">All Status</MenuItem>
                  <MenuItem value="active">Active</MenuItem>
                  <MenuItem value="inactive">Inactive</MenuItem>
                  <MenuItem value="training">Training</MenuItem>
                  <MenuItem value="error">Error</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <Button
                fullWidth
                variant="outlined"
                onClick={() => {
                  setSearchTerm('');
                  setFilterProvider('');
                  setFilterType('');
                  setFilterStatus('');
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
            Models ({filteredModels.length})
          </Typography>
        </Box>


        {/* Models Table */}
        <TableContainer 
          component={Paper} 
          sx={{ 
            flex: 1, 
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
          <Table 
            stickyHeader
            size="medium" 
            sx={{ 
              width: '100%', 
              minWidth: '100%',
              tableLayout: 'fixed',
              '& .MuiTableCell-root': {
                verticalAlign: 'middle',
                padding: '16px 12px',
                borderBottom: '1px solid rgba(224, 224, 224, 0.6)',
                fontSize: '0.875rem'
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
            }}
          >
            <TableHead>
              <TableRow>
                <TableCell padding="checkbox" sx={{ width: '50px' }}>
                  <Checkbox
                    indeterminate={selectedModels.length > 0 && selectedModels.length < filteredModels.length}
                    checked={filteredModels.length > 0 && selectedModels.length === filteredModels.length}
                    onChange={handleSelectAllClick}
                  />
                </TableCell>
                <TableCell align="center" sx={{ width: '30%', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Model</TableCell>
                <TableCell align="center" sx={{ width: '15%', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Provider</TableCell>
                <TableCell align="center" sx={{ width: '15%', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Type</TableCell>
                <TableCell align="center" sx={{ width: '10%', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Status</TableCell>
                <TableCell align="center" sx={{ width: '20%', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Last Seen</TableCell>
                <TableCell align="center" sx={{ width: '10%', fontWeight: 700, fontSize: '0.875rem', color: 'primary.main', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {filteredModels.map((model) => {
                const isItemSelected = isSelected(model.model_id);
                return (
                  <TableRow 
                    key={model.model_id} 
                    hover
                    selected={isItemSelected}
                    sx={{ 
                      '&:nth-of-type(odd)': { backgroundColor: alpha(theme.palette.primary.main, 0.02) },
                      '&:hover': { 
                        backgroundColor: alpha(theme.palette.primary.main, 0.03),
                        transform: 'translateY(-1px)',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
                        transition: 'all 0.2s ease-in-out'
                      },
                      transition: 'all 0.2s ease-in-out'
                    }}
                  >
                    <TableCell padding="checkbox" sx={{ width: '50px' }}>
                      <Checkbox
                        checked={isItemSelected}
                        onChange={() => handleSelectClick(model.model_id)}
                      />
                    </TableCell>
                    <TableCell align="center" sx={{ width: '30%' }}>
                    <Box display="flex" alignItems="center" justifyContent="center" sx={{ gap: 1.5 }}>
                      <Avatar sx={{ width: 36, height: 36, bgcolor: 'primary.main', flexShrink: 0 }}>
                        {getTypeIcon(model.type)}
                      </Avatar>
                      <Box sx={{ minWidth: 0, flex: 1 }}>
                        <Typography 
                          variant="body2" 
                          fontWeight={600}
                          sx={{
                            wordBreak: 'break-word',
                            lineHeight: 1.3,
                            cursor: 'pointer',
                            color: 'primary.main',
                            fontSize: '0.875rem',
                            '&:hover': { textDecoration: 'underline' }
                          }}
                          onClick={() => navigate(`/models/${model.model_id}`)}
                        >
                          {model.name || 'Unknown Model'}
                        </Typography>
                        <Typography 
                          variant="caption" 
                          color="text.secondary"
                          sx={{
                            wordBreak: 'break-word',
                            lineHeight: 1.3,
                            fontSize: '0.75rem',
                            display: 'block',
                            mt: 0.25
                          }}
                        >
                          {model.description || 'No description'}
                        </Typography>
                      </Box>
                    </Box>
                  </TableCell>
                  <TableCell align="center" sx={{ width: '15%' }}>
                    <Box display="flex" alignItems="center" justifyContent="center" sx={{ gap: 1 }}>
                      <Avatar sx={{ width: 24, height: 24, bgcolor: 'secondary.main' }}>
                        {getProviderIcon(model.provider)}
                      </Avatar>
                      <Typography variant="body2" textTransform="capitalize" sx={{ fontSize: '0.875rem' }}>
                        {model.provider || 'Unknown'}
                      </Typography>
                    </Box>
                  </TableCell>
                  <TableCell align="center" sx={{ width: '15%' }}>
                    <Chip
                      icon={getTypeIcon(model.type)}
                      label={model.type || 'Unknown'}
                      size="small"
                      color="primary"
                      variant="outlined"
                      sx={{ fontSize: '0.75rem' }}
                    />
                  </TableCell>
                  <TableCell align="center" sx={{ width: '10%' }}>
                    <Chip
                      icon={getStatusIcon(model.status)}
                      label={model.status || 'Unknown'}
                      color={getStatusColor(model.status)}
                      size="small"
                      sx={{ fontSize: '0.75rem' }}
                    />
                  </TableCell>
                  <TableCell align="center" sx={{ width: '20%' }}>
                    <Typography variant="body2" sx={{ fontSize: '0.875rem' }}>
                      {model.last_seen ? new Date(model.last_seen).toLocaleString() : 'Never'}
                    </Typography>
                  </TableCell>
                  <TableCell align="center" sx={{ width: '10%' }}>
                    <Box display="flex" alignItems="center" justifyContent="center" sx={{ gap: 1 }}>
                      <Tooltip title="View Details">
                        <IconButton
                          size="small"
                          onClick={() => navigate(`/models/${model.model_id}`)}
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
                            {getVulnerabilityModelId(model) && (
                              <Tooltip title="View Vulnerabilities">
                                <IconButton
                                  size="small"
                                  onClick={() => {
                                    const modelId = getVulnerabilityModelId(model);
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

        {/* Empty State */}
        {filteredModels.length === 0 && !loading && (
          <Box 
            sx={{ 
              p: 4, 
              textAlign: 'center',
              border: '2px dashed',
              borderColor: 'divider',
              borderRadius: 2,
              bgcolor: 'grey.50',
              mx: 2
            }}
          >
            <ScienceIcon sx={{ fontSize: 64, color: 'grey.400', mb: 2 }} />
            <Typography variant="h6" color="text.secondary" gutterBottom>
              No Models Found
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {searchTerm || filterStatus || filterProvider || filterType
                ? 'Try adjusting your filters to see more results'
                : 'AI models will appear here after discovery'
              }
            </Typography>
          </Box>
        )}

        {/* Pagination */}
        <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
          <TablePagination
            component="div"
            count={totalModels}
            page={page}
            onPageChange={(e, newPage) => setPage(newPage)}
            rowsPerPage={rowsPerPage}
            onRowsPerPageChange={(e) => {
              setRowsPerPage(parseInt(e.target.value, 10));
              setPage(0);
            }}
            rowsPerPageOptions={[25, 50, 100]}
          />
        </Box>
      </Card>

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

export default Models;
