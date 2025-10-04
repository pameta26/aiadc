import React, { useState, useEffect } from 'react';
import { useTheme } from '@mui/material/styles';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  TextField,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Switch,
  FormControlLabel,
  Alert,
  CircularProgress,
  Chip,
  Stack,
  List,
  ListItem,
  ListItemText,
  IconButton,
  Menu,
  Snackbar,
  CardHeader,
  CardActions,
  Avatar,
  AlertTitle,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Divider,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tooltip,
  Badge,
  LinearProgress,
  Tabs,
  Tab,
  ListItemIcon,
  Checkbox,
  Autocomplete,
  OutlinedInput,
  InputAdornment,
} from '@mui/material';
import {
  Settings as SettingsIcon,
  Save as SaveIcon,
  Refresh as RefreshIcon,
  Download as DownloadIcon,
  Upload as UploadIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Close as CloseIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  TrendingFlat as TrendingFlatIcon,
  Pause as PauseIcon,
  PlayArrow as PlayIcon,
  Stop as StopIcon,
  RestartAlt as RestartIcon,
  MoreVert as MoreVertIcon,
  Notifications as NotificationsIcon,
  Assessment as AssessmentIcon,
  Analytics as AnalyticsIcon,
  Insights as InsightsIcon,
  BarChart as BarChartIcon,
  PieChart as PieChartIcon,
  Lock as LockIcon,
  ShowChart as ShowChartIcon,
  ScatterPlot as ScatterPlotIcon,
  TableChart as TableChartIcon,
  DataUsage as DataUsageIcon,
  Cloud as CloudIcon,
  CloudDownload as CloudDownloadIcon,
  CloudUpload as CloudUploadIcon,
  CloudSync as CloudSyncIcon,
  CloudDone as CloudDoneIcon,
  CloudOff as CloudOffIcon,
  CloudQueue as CloudQueueIcon,
  CloudCircle as CloudCircleIcon,
  ExpandMore as ExpandMoreIcon,
  FilterList as FilterListIcon,
  Search as SearchIcon,
  Clear as ClearIcon,
  Sort as SortIcon,
  ViewList as ViewListIcon,
  ViewModule as ViewModuleIcon,
  ViewComfy as ViewComfyIcon,
  ToggleOn as ToggleOnIcon,
  ToggleOff as ToggleOffIcon,
  Fullscreen as FullscreenIcon,
  FullscreenExit as FullscreenExitIcon,
  ZoomIn as ZoomInIcon,
  ZoomOut as ZoomOutIcon,
  PanTool as PanToolIcon,
  TouchApp as TouchAppIcon,
  Mouse as MouseIcon,
  Keyboard as KeyboardIcon,
  KeyboardArrowUp as KeyboardArrowUpIcon,
  KeyboardArrowDown as KeyboardArrowDownIcon,
  KeyboardArrowLeft as KeyboardArrowLeftIcon,
  KeyboardArrowRight as KeyboardArrowRightIcon,
  ArrowUpward as ArrowUpwardIcon,
  ArrowDownward as ArrowDownwardIcon,
  ArrowBack as ArrowBackIcon,
  ArrowForward as ArrowForwardIcon,
  ArrowDropUp as ArrowDropUpIcon,
  ArrowDropDown as ArrowDropDownIcon,
  ArrowLeft as ArrowLeftIcon,
  ArrowRight as ArrowRightIcon,
  NetworkCheck as NetworkCheckIcon,
  Security as SecurityIcon,
  Code as CodeIcon,
  BugReport as BugReportIcon,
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
  Dashboard as DashboardIcon,
  Monitor as MonitorIcon,
  Memory as MemoryIcon,
  Speed as SpeedIcon,
  Storage as StorageIcon,
  Timeline as TimelineIcon,
  Computer as ComputerIcon,
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  Visibility as VisibilityIcon,
  Tune as TuneIcon,
  Cancel as CancelIcon,
} from '@mui/icons-material';
import { useApi } from '../services/api';

function Configuration() {
  const api = useApi();
  const theme = useTheme();

  // State management
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [config, setConfig] = useState({});
  const [formData, setFormData] = useState({});
  const [hasChanges, setHasChanges] = useState(false);
  const [validationResults, setValidationResults] = useState(null);
  const [showExportDialog, setShowExportDialog] = useState(false);
  const [activeTab, setActiveTab] = useState(0);
  const [scanAllowed, setScanAllowed] = useState(true);
  const [scanErrors, setScanErrors] = useState([]);
  const [menuAnchorEl, setMenuAnchorEl] = useState(null);
  const [selectedProviderIndex, setSelectedProviderIndex] = useState(null);
  const [editingProviderIndex, setEditingProviderIndex] = useState(null);
  const [editingFrameworkIndex, setEditingFrameworkIndex] = useState(null);
  const [frameworkMenuAnchorEl, setFrameworkMenuAnchorEl] = useState(null);
  const [selectedFrameworkIndex, setSelectedFrameworkIndex] = useState(null);
  const [providerPatternInputs, setProviderPatternInputs] = useState({});
  const [frameworkPatternInputs, setFrameworkPatternInputs] = useState({});

  // Helpers to safely render lists
  const asLines = (value) => {
    if (Array.isArray(value)) return value.join('\n');
    if (typeof value === 'string') return value;
    return '';
  };
  const asCSV = (value) => {
    if (Array.isArray(value)) return value.join(', ');
    if (typeof value === 'string') return value;
    return '';
  };

  // Mapping: backend (system_config) -> UI shape
  const mapFromBackend = (cfg = {}) => {
    const httpLog = cfg.http_log || {};
    const process = cfg.process || {};
    const port = cfg.port || {};
    const environment = cfg.environment || {};
    const health = cfg.health_check || {};
    const servicePaths = cfg.service_paths || {};
    const network = cfg.network || {};

    // Convert ai_patterns dict to provider list
    const providers = [];
    const patternsDict = httpLog.ai_patterns || {};
    Object.keys(patternsDict).forEach((name) => {
      const patterns = Array.isArray(patternsDict[name]) ? patternsDict[name] : [];
      providers.push({ name, patterns });
    });

    // Convert process.ai_frameworks dict to list
    const frameworks = [];
    const fwDict = process.ai_frameworks || {};
    Object.keys(fwDict).forEach((name) => {
      const entry = fwDict[name] || {};
      const pats = Array.isArray(entry.patterns) ? entry.patterns : [];
      frameworks.push({ name, process_patterns: pats });
    });

    return {
      http_scanner: {
        enabled: httpLog.enabled ?? true,
        timeout: httpLog.timeout ?? '',
        max_concurrent: httpLog.max_concurrent ?? '',
        ai_providers: providers,
      },
      port_scanner: {
        enabled: port.enabled ?? true,
        max_ports: port.max_ports ?? '',
        timeout: port.scan_timeout ?? network.port_timeout ?? '',
        target_hosts: Array.isArray(port.target_hosts) ? port.target_hosts : [],
        ip_ranges: Array.isArray(port.ip_ranges) ? port.ip_ranges : [],
        ai_ports: Array.isArray(port.ports) ? port.ports : (Array.isArray(network.scan_ports) ? network.scan_ports : []),
        service_endpoints: Array.isArray(port.service_endpoints) ? port.service_endpoints : [],
      },
      process_scanner: {
        enabled: process.enabled ?? true,
        scan_interval: process.scan_interval ?? '',
        ai_frameworks: frameworks,
      },
      env_scanner: {
        enabled: environment.enabled ?? true,
        scan_interval: environment.scan_interval ?? '',
        env_variables: Array.isArray(environment.env_variables) ? environment.env_variables : [],
      },
      health_check: {
        enabled: health.enabled ?? true,
        timeout: health.timeout ?? '',
        ai_health_endpoints: Array.isArray(health.ai_health_endpoints) ? health.ai_health_endpoints : [],
        standard_endpoints: Array.isArray(health.standard_endpoints) ? health.standard_endpoints : [],
      },
      service_paths: {
        enabled: servicePaths.enabled ?? true,
        service_paths: Array.isArray(servicePaths.service_paths) ? servicePaths.service_paths : [],
        model_file_patterns: Array.isArray(servicePaths.model_file_patterns) ? servicePaths.model_file_patterns : [],
        config_file_patterns: Array.isArray(servicePaths.config_file_patterns) ? servicePaths.config_file_patterns : [],
        max_depth: servicePaths.max_depth ?? '',
        follow_symlinks: servicePaths.follow_symlinks ?? false,
        scan_hidden_dirs: servicePaths.scan_hidden_dirs ?? false,
        max_file_size_mb: servicePaths.max_file_size_mb ?? '',
        timeout_seconds: servicePaths.timeout_seconds ?? '',
        max_concurrent_scans: servicePaths.max_concurrent_scans ?? '',
        enable_content_analysis: servicePaths.enable_content_analysis ?? true,
      },
      scan_targets: {
        hosts: Array.isArray(port.target_hosts) ? port.target_hosts : [],
        ports: Array.isArray(port.ports) ? port.ports : (Array.isArray(network.scan_ports) ? network.scan_ports : []),
        paths: [],
      },
    };
  };

  // Mapping: UI shape -> backend (system_config)
  const mapToBackend = (ui = {}) => {
    // Providers list to dict
    const providers = ui.http_scanner?.ai_providers || [];
    const ai_patterns = {};
    providers.forEach((p) => {
      ai_patterns[p.name || 'custom'] = Array.isArray(p.patterns) ? p.patterns : [];
    });

    // Framework list to dict
    const fwList = ui.process_scanner?.ai_frameworks || [];
    const ai_frameworks = {};
    fwList.forEach((f) => {
      ai_frameworks[f.name || 'custom'] = {
        patterns: Array.isArray(f.process_patterns) ? f.process_patterns : [],
        type: 'custom',
        framework: 'custom',
      };
    });

    return {
      http_log: {
        enabled: ui.http_scanner?.enabled ?? true,
        timeout: ui.http_scanner?.timeout ?? undefined,
        max_concurrent: ui.http_scanner?.max_concurrent ?? undefined,
        ai_patterns,
      },
      process: {
        enabled: ui.process_scanner?.enabled ?? true,
        scan_interval: ui.process_scanner?.scan_interval ?? undefined,
        ai_frameworks,
      },
      port: {
        enabled: ui.port_scanner?.enabled ?? true,
        max_ports: ui.port_scanner?.max_ports ?? undefined,
        scan_timeout: ui.port_scanner?.timeout ?? undefined,
        target_hosts: ui.port_scanner?.target_hosts || [],
        ip_ranges: ui.port_scanner?.ip_ranges || [],
        ports: ui.port_scanner?.ai_ports || [],
        service_endpoints: ui.port_scanner?.service_endpoints || [],
      },
      environment: {
        enabled: ui.env_scanner?.enabled ?? true,
        scan_interval: ui.env_scanner?.scan_interval ?? undefined,
        env_variables: ui.env_scanner?.env_variables || [],
      },
      health_check: {
        enabled: ui.health_check?.enabled ?? true,
        timeout: ui.health_check?.timeout ?? undefined,
        ai_health_endpoints: ui.health_check?.ai_health_endpoints || [],
        standard_endpoints: ui.health_check?.standard_endpoints || [],
      },
      service_paths: {
        enabled: ui.service_paths?.enabled ?? true,
        service_paths: ui.service_paths?.service_paths || [],
        model_file_patterns: ui.service_paths?.model_file_patterns || [],
        config_file_patterns: ui.service_paths?.config_file_patterns || [],
        max_depth: ui.service_paths?.max_depth ?? undefined,
        follow_symlinks: ui.service_paths?.follow_symlinks ?? false,
        scan_hidden_dirs: ui.service_paths?.scan_hidden_dirs ?? false,
        max_file_size_mb: ui.service_paths?.max_file_size_mb ?? undefined,
        timeout_seconds: ui.service_paths?.timeout_seconds ?? undefined,
        max_concurrent_scans: ui.service_paths?.max_concurrent_scans ?? undefined,
        enable_content_analysis: ui.service_paths?.enable_content_analysis ?? true,
      },
      network: {
        scan_ports: ui.scan_targets?.ports || [],
        port_timeout: ui.port_scanner?.timeout ?? undefined,
      },
      // preserve globals if present in future
    };
  };

  // Default configuration removed; values load from backend (MongoDB system_config)

  // Fetch configuration on component mount
  useEffect(() => {
    fetchConfiguration();
  }, []);

  const fetchConfiguration = async () => {
    try {
      setLoading(true);
      const data = await api.get('/config').catch(err => {
        if (err.isNotFound) {
          return { config: {} }; // Return empty config for 404, don't retry
        }
        throw err; // Re-throw other errors
      });
      const uiCfg = mapFromBackend(data.config || {});
      setConfig(uiCfg);
      setFormData(uiCfg);
    } catch (err) {
      setError(err.message);
      // Fallback to empty config if API fails
      setConfig({});
      setFormData({});
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    try {
      setSaving(true);
      const updates = mapToBackend(formData);
      await api.put('/config', { updates });
      setSuccess('Configuration saved successfully');
      setHasChanges(false);
        await fetchConfiguration();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleReset = () => {
    setFormData(config);
    setHasChanges(false);
  };

  const handleFieldChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
    setHasChanges(true);
  };

  const handleNestedFieldChange = (parent, field, value) => {
    setFormData(prev => ({
      ...prev,
      [parent]: {
        ...prev[parent],
        [field]: value
      }
    }));
    setHasChanges(true);
  };

  const handleArrayFieldChange = (parent, field, index, value) => {
    setFormData(prev => ({
      ...prev,
      [parent]: {
        ...prev[parent],
        [field]: prev[parent][field].map((item, i) => i === index ? value : item)
      }
    }));
    setHasChanges(true);
  };

  const handleAddArrayItem = (parent, field, defaultValue) => {
    setFormData(prev => ({
      ...prev,
      [parent]: {
        ...prev[parent],
        [field]: [...(prev[parent][field] || []), defaultValue]
      }
    }));
    setHasChanges(true);
  };

  const handleRemoveArrayItem = (parent, field, index) => {
    setFormData(prev => ({
      ...prev,
      [parent]: {
        ...prev[parent],
        [field]: prev[parent][field].filter((_, i) => i !== index)
      }
    }));
    setHasChanges(true);
  };

  const handleValidate = async () => {
    try {
      const result = await api.post('/config/validate');
      setValidationResults(result);
      setScanAllowed(result.valid);
      setScanErrors(result.errors || []);
        } catch (err) {
          setError(err.message);
      setScanAllowed(false);
      setScanErrors([err.message]);
    }
  };


  const handleExport = () => {
    const data = JSON.stringify(formData, null, 2);
    const blob = new Blob([data], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'configuration.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleMenuOpen = (event, index) => {
    setMenuAnchorEl(event.currentTarget);
    setSelectedProviderIndex(index);
  };

  const handleMenuClose = () => {
    setMenuAnchorEl(null);
    setSelectedProviderIndex(null);
  };

  const handleDeleteProvider = () => {
    if (selectedProviderIndex !== null) {
      handleRemoveArrayItem('http_scanner', 'ai_providers', selectedProviderIndex);
    }
    handleMenuClose();
  };

  const handleAddProvider = () => {
    const newIndex = formData.http_scanner?.ai_providers?.length || 0;
    handleAddArrayItem('http_scanner', 'ai_providers', {
      name: 'New Provider',
      patterns: []
    });
    setEditingProviderIndex(newIndex);
  };

  const handleFrameworkMenuOpen = (event, index) => {
    setFrameworkMenuAnchorEl(event.currentTarget);
    setSelectedFrameworkIndex(index);
  };

  const handleFrameworkMenuClose = () => {
    setFrameworkMenuAnchorEl(null);
    setSelectedFrameworkIndex(null);
  };

  const handleDeleteFramework = () => {
    if (selectedFrameworkIndex !== null) {
      handleRemoveArrayItem('process_scanner', 'ai_frameworks', selectedFrameworkIndex);
    }
    handleFrameworkMenuClose();
  };

  const handleAddFramework = () => {
    const newIndex = formData.process_scanner?.ai_frameworks?.length || 0;
    handleAddArrayItem('process_scanner', 'ai_frameworks', {
      name: 'New Framework',
      process_patterns: []
    });
    setEditingFrameworkIndex(newIndex);
  };

  // Helper functions for pattern inputs
  const getProviderPatternInput = (index) => {
    return providerPatternInputs[index] !== undefined 
      ? providerPatternInputs[index] 
      : (Array.isArray(formData.http_scanner?.ai_providers?.[index]?.patterns) 
          ? formData.http_scanner.ai_providers[index].patterns.join(', ') 
          : '');
  };

  const getFrameworkPatternInput = (index) => {
    return frameworkPatternInputs[index] !== undefined 
      ? frameworkPatternInputs[index] 
      : (Array.isArray(formData.process_scanner?.ai_frameworks?.[index]?.process_patterns) 
          ? formData.process_scanner.ai_frameworks[index].process_patterns.join(', ') 
          : '');
  };

  const handleProviderPatternChange = (index, value) => {
    setProviderPatternInputs(prev => ({
      ...prev,
      [index]: value
    }));
  };

  const handleFrameworkPatternChange = (index, value) => {
    setFrameworkPatternInputs(prev => ({
      ...prev,
      [index]: value
    }));
  };

  const handleProviderPatternBlur = (index) => {
    const inputValue = providerPatternInputs[index] || '';
    const patterns = inputValue ? inputValue.split(',').map(p => p.trim()).filter(p => p) : [];
    handleArrayFieldChange('http_scanner', 'ai_providers', index, {
      ...formData.http_scanner?.ai_providers?.[index],
      patterns: patterns
    });
  };

  const handleFrameworkPatternBlur = (index) => {
    const inputValue = frameworkPatternInputs[index] || '';
    const patterns = inputValue ? inputValue.split(',').map(p => p.trim()).filter(p => p) : [];
    handleArrayFieldChange('process_scanner', 'ai_frameworks', index, {
      ...formData.process_scanner?.ai_frameworks?.[index],
      process_patterns: patterns
    });
  };

  const handleProviderNameChange = (index, value) => {
    handleArrayFieldChange('http_scanner', 'ai_providers', index, {
      ...formData.http_scanner?.ai_providers?.[index],
      name: value
    });
  };

  const handleFrameworkNameChange = (index, value) => {
    handleArrayFieldChange('process_scanner', 'ai_frameworks', index, {
      ...formData.process_scanner?.ai_frameworks?.[index],
      name: value
    });
  };

  const handleProviderNameBlur = (index) => {
    setEditingProviderIndex(null);
  };

  const handleFrameworkNameBlur = (index) => {
    setEditingFrameworkIndex(null);
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '50vh' }}>
        <CircularProgress />
      </Box>
    );
  }

    return (
    <Box sx={{ width: '100%', minHeight: 'calc(100vh - 140px)', p: 3, margin: 0 }}>
      {/* Header */}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
        <Typography variant="h4" gutterBottom>
            Configuration
        </Typography>
          <Typography variant="body1" color="text.secondary">
            Manage scanner settings and system configuration
          </Typography>
        </Box>
        <Stack direction="row" spacing={2}>
          <Button
            variant="contained"
            startIcon={<SyncIcon />}
            onClick={fetchConfiguration}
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
            Refresh
          </Button>
          <Button
            variant="contained"
            startIcon={<DownloadIcon />}
            onClick={handleExport}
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
            Export
          </Button>
          <Tooltip title="Coming Soon - Configuration import will be available in a future update" arrow>
            <Box sx={{ position: 'relative' }}>
          <Button
            variant="contained"
            startIcon={<UploadIcon />}
                disabled={true}
                sx={{ 
                  background: `linear-gradient(45deg, ${theme.palette.primary.main}40, ${theme.palette.secondary.main}40)`,
                  minWidth: 120,
                  borderRadius: 2,
                  textTransform: 'none',
                  fontWeight: 600,
                  px: 3,
                  py: 1,
                  opacity: 0.6,
                  cursor: 'not-allowed',
                  '&:hover': {
                    background: `linear-gradient(45deg, ${theme.palette.primary.main}40, ${theme.palette.secondary.main}40)`,
                    opacity: 0.6,
                    transform: 'none',
                    boxShadow: 'none'
                  }
                }}
          >
            Import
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
          <Button
            variant="contained"
            startIcon={<SaveIcon />}
            onClick={handleSave}
            disabled={!hasChanges || saving}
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
            {saving ? 'Saving...' : 'Save Changes'}
          </Button>
        </Stack>
      </Box>

      {/* Scan Validation Status */}
      <Card sx={{ mb: 3 }}>
        <CardHeader 
          title="Scan Validation Status" 
          avatar={
            <Avatar sx={{ bgcolor: scanAllowed ? 'success.main' : 'error.main' }}>
              {scanAllowed ? <CheckCircleIcon /> : <ErrorIcon />}
            </Avatar>
          }
        />
        <CardContent>
          {scanAllowed ? (
            <Alert severity="success">
              <AlertTitle>Scan Allowed</AlertTitle>
              Configuration is valid and scanning is allowed.
        </Alert>
          ) : (
            <Alert severity="error">
              <AlertTitle>Scan Not Allowed</AlertTitle>
              {scanErrors.length > 0 ? (
                <List>
                  {scanErrors.map((error, index) => (
                    <ListItem key={index}>
                      <ListItemIcon>
                        <ErrorIcon color="error" />
                      </ListItemIcon>
                      <ListItemText primary={error} />
                    </ListItem>
                  ))}
                </List>
              ) : (
                'Configuration has errors that prevent scanning.'
              )}
            </Alert>
          )}
          <Button
            variant="contained"
            startIcon={<CheckCircleIcon />}
            onClick={handleValidate}
            sx={{ 
              mt: 2,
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
            Validate Configuration
          </Button>
        </CardContent>
      </Card>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          {/* Scanner Configuration Tabs */}
          <Card sx={{ mb: 3 }}>
            <CardHeader title="Scanner Configuration" />
            <CardContent>
              <Tabs value={activeTab} onChange={(e, newValue) => setActiveTab(newValue)} sx={{ mb: 3 }}>
                <Tab label="HTTP Scanner" />
                <Tab label="Port Scanner" />
                <Tab label="Process Scanner" />
                <Tab label="Environment Scanner" />
                <Tab label="Health Check Scanner" />
                <Tab label="Service Paths" />
                <Tab label="Scan Targets" />
            </Tabs>
            
              {/* HTTP Scanner Tab */}
              {activeTab === 0 && (
                <Box>
                  <Grid container spacing={3}>
                    <Grid item xs={12}>
                      <Grid container spacing={2} alignItems="center">
                        <Grid item xs={12} sm={4}>
                          <FormControlLabel
                            control={
                              <Switch
                                checked={formData.http_scanner?.enabled || false}
                                onChange={(e) => handleNestedFieldChange('http_scanner', 'enabled', e.target.checked)}
                              />
                            }
                            label="Enabled"
                          />
                        </Grid>
                        <Grid item xs={12} sm={4}>
                          <TextField
                            fullWidth
                            label="Timeout (seconds)"
                            type="number"
                            value={formData.http_scanner?.timeout || ''}
                            onChange={(e) => handleNestedFieldChange('http_scanner', 'timeout', parseInt(e.target.value))}
                          />
                        </Grid>
                        <Grid item xs={12} sm={4}>
                          <TextField
                            fullWidth
                            label="Max Concurrent Requests"
                            type="number"
                            value={formData.http_scanner?.max_concurrent || ''}
                            onChange={(e) => handleNestedFieldChange('http_scanner', 'max_concurrent', parseInt(e.target.value))}
                          />
                        </Grid>
                      </Grid>
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        AI Provider Patterns
                      </Typography>
                      <TableContainer component={Paper} sx={{ mb: 2 }}>
                        <Table size="small">
                          <TableHead>
                            <TableRow>
                              <TableCell sx={{ fontWeight: 'bold', width: '200px' }}>Provider Name</TableCell>
                              <TableCell sx={{ fontWeight: 'bold' }}>API Patterns</TableCell>
                              <TableCell sx={{ fontWeight: 'bold', width: '60px' }} align="center">Actions</TableCell>
                            </TableRow>
                          </TableHead>
                          <TableBody>
                            {formData.http_scanner?.ai_providers?.map((provider, index) => (
                              <TableRow key={index} hover>
                                <TableCell>
                                  {editingProviderIndex === index ? (
                                    <TextField
                                      fullWidth
                                      variant="outlined"
                                      size="small"
                                      value={provider.name || ''}
                                      onChange={(e) => handleProviderNameChange(index, e.target.value)}
                                      onBlur={() => handleProviderNameBlur(index)}
                                      autoFocus
                                      placeholder="Enter provider name"
                                    />
                                  ) : (
                                    <Typography variant="body2" sx={{ fontWeight: 500, color: 'text.primary' }}>
                                      {provider.name || 'Unnamed Provider'}
                                    </Typography>
                                  )}
                                </TableCell>
                                <TableCell>
                                  <TextField
                                    fullWidth
                                    multiline
                                    rows={1}
                                    variant="outlined"
                                    size="small"
                                    label="API Patterns (comma separated)"
                                    value={getProviderPatternInput(index)}
                                    onChange={(e) => handleProviderPatternChange(index, e.target.value)}
                                    onBlur={() => handleProviderPatternBlur(index)}
                                    placeholder="Enter API patterns, comma separated"
                                  />
                                </TableCell>
                                <TableCell align="center">
                                  <IconButton
                                    size="small"
                                    onClick={(e) => handleMenuOpen(e, index)}
                                    sx={{ color: 'text.secondary' }}
                                  >
                                    <MoreVertIcon />
                                  </IconButton>
                                </TableCell>
                              </TableRow>
                            ))}
                          </TableBody>
                        </Table>
                      </TableContainer>
                      <Button
                        startIcon={<AddIcon />}
                        onClick={handleAddProvider}
                        sx={{ 
                          background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
                          color: 'white',
                          borderRadius: 2,
                          textTransform: 'none',
                          fontWeight: 600,
                          px: 2,
                          py: 1,
                          '&:hover': {
                            background: `linear-gradient(45deg, ${theme.palette.primary.dark}, ${theme.palette.secondary.dark})`,
                            color: 'white',
                          }
                        }}
                      >
                        Add Provider
                      </Button>
                      
                      {/* Provider Actions Menu */}
                      <Menu
                        anchorEl={menuAnchorEl}
                        open={Boolean(menuAnchorEl)}
                        onClose={handleMenuClose}
                        anchorOrigin={{
                          vertical: 'bottom',
                          horizontal: 'right',
                        }}
                        transformOrigin={{
                          vertical: 'top',
                          horizontal: 'right',
                        }}
                      >
                        <MenuItem onClick={handleDeleteProvider} sx={{ color: 'error.main' }}>
                          <DeleteIcon sx={{ mr: 1 }} />
                          Delete Provider
                        </MenuItem>
                      </Menu>
                    </Grid>
                  </Grid>
                            </Box>
              )}

              {/* Port Scanner Tab */}
              {activeTab === 1 && (
                <Box>
                  <Grid container spacing={3}>
                    <Grid item xs={12} md={6}>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={formData.port_scanner?.enabled || false}
                            onChange={(e) => handleNestedFieldChange('port_scanner', 'enabled', e.target.checked)}
                          />
                        }
                        label="Enabled"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Max Ports"
                        type="number"
                        value={formData.port_scanner?.max_ports || ''}
                        onChange={(e) => handleNestedFieldChange('port_scanner', 'max_ports', parseInt(e.target.value))}
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Timeout (seconds)"
                        type="number"
                        value={formData.port_scanner?.timeout || ''}
                        onChange={(e) => handleNestedFieldChange('port_scanner', 'timeout', parseInt(e.target.value))}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        Target Hosts
                            </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={3}
                        label="Individual Hosts (one per line)"
                        placeholder="localhost&#10;127.0.0.1&#10;192.168.1.100"
                        value={asLines(formData.port_scanner?.target_hosts)}
                        onChange={(e) => handleNestedFieldChange('port_scanner', 'target_hosts', e.target.value.split('\n').filter(item => item.trim()))}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        IP Ranges
                              </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={3}
                        label="IP Ranges (one per line)"
                        placeholder="192.168.1.0/24&#10;10.0.0.1-10.0.0.100&#10;172.16.0.0/16"
                        value={asLines(formData.port_scanner?.ip_ranges)}
                        onChange={(e) => handleNestedFieldChange('port_scanner', 'ip_ranges', e.target.value.split('\n').filter(item => item.trim()))}
                        helperText="Supports CIDR notation (192.168.1.0/24) and range notation (10.0.0.1-10.0.0.100)"
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        AI/ML Specific Ports
                            </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={6}
                        label="Ports (comma-separated)"
                        value={asCSV(formData.port_scanner?.ai_ports)}
                        onChange={(e) => handleNestedFieldChange('port_scanner', 'ai_ports', e.target.value.split(',').map(p => parseInt(p.trim())).filter(p => !isNaN(p)))}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        Service Endpoints
                              </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={8}
                        label="Endpoints (one per line)"
                        value={asLines(formData.port_scanner?.service_endpoints)}
                        onChange={(e) => handleNestedFieldChange('port_scanner', 'service_endpoints', e.target.value.split('\n').filter(item => item.trim()))}
                      />
                    </Grid>
                  </Grid>
                          </Box>
              )}

              {/* Process Scanner Tab */}
              {activeTab === 2 && (
                <Box>
                  <Grid container spacing={3}>
                    <Grid item xs={12} md={6}>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={formData.process_scanner?.enabled || false}
                            onChange={(e) => handleNestedFieldChange('process_scanner', 'enabled', e.target.checked)}
                          />
                        }
                        label="Enabled"
                      />
        </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Scan Interval (seconds)"
                        type="number"
                        value={formData.process_scanner?.scan_interval || ''}
                        onChange={(e) => handleNestedFieldChange('process_scanner', 'scan_interval', parseInt(e.target.value))}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        AI Framework Patterns
                      </Typography>
                      <TableContainer component={Paper} sx={{ mb: 2 }}>
                        <Table>
                          <TableHead>
                            <TableRow>
                              <TableCell>Framework Name</TableCell>
                              <TableCell>Process Patterns</TableCell>
                              <TableCell align="right">Actions</TableCell>
                            </TableRow>
                          </TableHead>
                          <TableBody>
                            {formData.process_scanner?.ai_frameworks?.map((framework, index) => (
                              <TableRow key={index}>
                                <TableCell>
                                  {editingFrameworkIndex === index ? (
                                    <TextField
                                      fullWidth
                                      variant="outlined"
                                      size="small"
                                      value={framework.name || ''}
                                      onChange={(e) => handleFrameworkNameChange(index, e.target.value)}
                                      onBlur={() => handleFrameworkNameBlur(index)}
                                      autoFocus
                                      placeholder="Enter framework name"
                                    />
                                  ) : (
                                    <Typography variant="body2" sx={{ fontWeight: 500 }}>
                                      {framework.name}
                                    </Typography>
                                  )}
                                </TableCell>
                                <TableCell>
                                  <TextField
                                    fullWidth
                                    multiline
                                    rows={1}
                                    variant="outlined"
                                    size="small"
                                    value={getFrameworkPatternInput(index)}
                                    onChange={(e) => handleFrameworkPatternChange(index, e.target.value)}
                                    onBlur={() => handleFrameworkPatternBlur(index)}
                                    placeholder="Enter process patterns separated by commas"
                                  />
                                </TableCell>
                                <TableCell align="right">
                                  <IconButton
                                    onClick={(e) => handleFrameworkMenuOpen(e, index)}
                                    size="small"
                                  >
                                    <MoreVertIcon />
                                  </IconButton>
                                </TableCell>
                              </TableRow>
                            ))}
                          </TableBody>
                        </Table>
                      </TableContainer>
                      <Button
                        startIcon={<AddIcon />}
                        onClick={handleAddFramework}
                        sx={{ 
                          background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
                          color: 'white',
                          borderRadius: 2,
                          textTransform: 'none',
                          fontWeight: 600,
                          px: 2,
                          py: 1,
                          '&:hover': {
                            background: `linear-gradient(45deg, ${theme.palette.primary.dark}, ${theme.palette.secondary.dark})`,
                            color: 'white',
                          }
                        }}
                      >
                        Add Framework
                      </Button>
                      
                      {/* Framework Actions Menu */}
                      <Menu
                        anchorEl={frameworkMenuAnchorEl}
                        open={Boolean(frameworkMenuAnchorEl)}
                        onClose={handleFrameworkMenuClose}
                        anchorOrigin={{
                          vertical: 'top',
                          horizontal: 'right',
                        }}
                        transformOrigin={{
                          vertical: 'top',
                          horizontal: 'right',
                        }}
                      >
                        <MenuItem onClick={handleDeleteFramework} sx={{ color: 'error.main' }}>
                          <DeleteIcon sx={{ mr: 1 }} />
                          Delete Framework
                        </MenuItem>
                      </Menu>
                    </Grid>
                  </Grid>
                </Box>
              )}

              {/* Environment Scanner Tab */}
              {activeTab === 3 && (
                <Box>
                  <Grid container spacing={3}>
                    <Grid item xs={12} md={6}>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={formData.env_scanner?.enabled || false}
                            onChange={(e) => handleNestedFieldChange('env_scanner', 'enabled', e.target.checked)}
                          />
                        }
                        label="Enabled"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Scan Interval (seconds)"
                        type="number"
                        value={formData.env_scanner?.scan_interval || ''}
                        onChange={(e) => handleNestedFieldChange('env_scanner', 'scan_interval', parseInt(e.target.value))}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        Environment Variables
                </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={8}
                        label="Environment Variables (one per line)"
                        value={asLines(formData.env_scanner?.env_variables)}
                        onChange={(e) => handleNestedFieldChange('env_scanner', 'env_variables', e.target.value.split('\n').filter(item => item.trim()))}
                      />
                    </Grid>
                  </Grid>
                </Box>
              )}

              {/* Health Check Scanner Tab */}
              {activeTab === 4 && (
                <Box>
                  <Grid container spacing={3}>
                    <Grid item xs={12} md={6}>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={formData.health_check?.enabled || false}
                            onChange={(e) => handleNestedFieldChange('health_check', 'enabled', e.target.checked)}
                          />
                        }
                        label="Enabled"
                      />
        </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Timeout (seconds)"
                        type="number"
                        value={formData.health_check?.timeout || ''}
                        onChange={(e) => handleNestedFieldChange('health_check', 'timeout', parseInt(e.target.value))}
                      />
      </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        AI Health Endpoints
                      </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="AI Health Endpoints (one per line)"
                        value={asLines(formData.health_check?.ai_health_endpoints)}
                        onChange={(e) => handleNestedFieldChange('health_check', 'ai_health_endpoints', e.target.value.split('\n').filter(item => item.trim()))}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        Standard Endpoints
                      </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="Standard Endpoints (one per line)"
                        value={asLines(formData.health_check?.standard_endpoints)}
                        onChange={(e) => handleNestedFieldChange('health_check', 'standard_endpoints', e.target.value.split('\n').filter(item => item.trim()))}
                      />
                    </Grid>
                  </Grid>
                </Box>
              )}

              {/* Service Paths Tab */}
              {activeTab === 5 && (
                <Box>
                  <Grid container spacing={3}>
                    <Grid item xs={12} md={6}>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={formData.service_paths?.enabled || false}
                            onChange={(e) => handleNestedFieldChange('service_paths', 'enabled', e.target.checked)}
                          />
                        }
                        label="Enabled"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
          <TextField
            fullWidth
                        label="Max Directory Depth"
                        type="number"
                        value={formData.service_paths?.max_depth || ''}
                        onChange={(e) => handleNestedFieldChange('service_paths', 'max_depth', parseInt(e.target.value))}
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Timeout (seconds)"
                        type="number"
                        value={formData.service_paths?.timeout_seconds || ''}
                        onChange={(e) => handleNestedFieldChange('service_paths', 'timeout_seconds', parseInt(e.target.value))}
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Max File Size (MB)"
                        type="number"
                        value={formData.service_paths?.max_file_size_mb || ''}
                        onChange={(e) => handleNestedFieldChange('service_paths', 'max_file_size_mb', parseInt(e.target.value))}
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={formData.service_paths?.follow_symlinks || false}
                            onChange={(e) => handleNestedFieldChange('service_paths', 'follow_symlinks', e.target.checked)}
                          />
                        }
                        label="Follow Symbolic Links"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={formData.service_paths?.scan_hidden_dirs || false}
                            onChange={(e) => handleNestedFieldChange('service_paths', 'scan_hidden_dirs', e.target.checked)}
                          />
                        }
                        label="Scan Hidden Directories"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={formData.service_paths?.enable_content_analysis || false}
                            onChange={(e) => handleNestedFieldChange('service_paths', 'enable_content_analysis', e.target.checked)}
                          />
                        }
                        label="Enable Content Analysis"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Max Concurrent Scans"
                        type="number"
                        value={formData.service_paths?.max_concurrent_scans || ''}
                        onChange={(e) => handleNestedFieldChange('service_paths', 'max_concurrent_scans', parseInt(e.target.value))}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        🛤️ Service Paths to Scan
                      </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="Service Paths (one per line)"
                        placeholder="/opt/ai-services&#10;/usr/local/ai&#10;/var/lib/ai-models"
                        value={asLines(formData.service_paths?.service_paths)}
                        onChange={(e) => handleNestedFieldChange('service_paths', 'service_paths', e.target.value.split('\n').filter(item => item.trim()))}
                        helperText="Enter filesystem paths where AI services and models might be located"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <Typography variant="h6" gutterBottom>
                        📄 Model File Patterns
                      </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="Model File Patterns (one per line)"
                        value={asLines(formData.service_paths?.model_file_patterns)}
                        onChange={(e) => handleNestedFieldChange('service_paths', 'model_file_patterns', e.target.value.split('\n').filter(item => item.trim()))}
                        helperText="File patterns to identify AI model files"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <Typography variant="h6" gutterBottom>
                        ⚙️ Config File Patterns
                      </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="Config File Patterns (one per line)"
                        value={asLines(formData.service_paths?.config_file_patterns)}
                        onChange={(e) => handleNestedFieldChange('service_paths', 'config_file_patterns', e.target.value.split('\n').filter(item => item.trim()))}
                        helperText="File patterns to identify configuration files"
                      />
                    </Grid>
                  </Grid>
                </Box>
              )}

              {/* Scan Targets Tab */}
              {activeTab === 6 && (
                <Box>
                  <Grid container spacing={3}>
                    <Grid item xs={12}>
                      <Typography variant="h6" gutterBottom>
                        Target Hosts
                      </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="Hosts/IPs (one per line)"
                        value={asLines(formData.scan_targets?.hosts)}
                        onChange={(e) => handleNestedFieldChange('scan_targets', 'hosts', e.target.value.split('\n').filter(h => h.trim()))}
                        helperText="Enter IP addresses, hostnames, or CIDR ranges (e.g., 192.168.1.0/24)"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <Typography variant="h6" gutterBottom>
                        Target Ports
                      </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="Ports (comma-separated)"
                        value={asCSV(formData.scan_targets?.ports)}
                        onChange={(e) => handleNestedFieldChange('scan_targets', 'ports', e.target.value.split(',').map(p => parseInt(p.trim())).filter(p => !isNaN(p)))}
                        helperText="Enter port numbers separated by commas"
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <Typography variant="h6" gutterBottom>
                        Target Paths
                </Typography>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="Paths (one per line)"
                        value={asLines(formData.scan_targets?.paths)}
                        onChange={(e) => handleNestedFieldChange('scan_targets', 'paths', e.target.value.split('\n').filter(p => p.trim()))}
                        helperText="Enter API paths to scan"
                      />
                    </Grid>
                  </Grid>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

      </Grid>


      {/* Success/Error Snackbars */}
      <Snackbar
        open={!!success}
        autoHideDuration={6000}
        onClose={() => setSuccess(null)}
      >
        <Alert onClose={() => setSuccess(null)} severity="success">
          {success}
        </Alert>
      </Snackbar>

      <Snackbar
        open={!!error}
        autoHideDuration={6000}
        onClose={() => setError(null)}
      >
        <Alert onClose={() => setError(null)} severity="error">
          {error}
        </Alert>
      </Snackbar>
    </Box>
  );
}

export default Configuration;