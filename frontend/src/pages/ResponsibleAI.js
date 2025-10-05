import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  LinearProgress,
  Alert,
  AlertTitle,
  CircularProgress,
  IconButton,
  Tooltip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Tabs,
  Tab,
  Avatar,
  Stack,
  Divider,
} from '@mui/material';
import {
  Psychology as PsychologyIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Visibility as ViewIcon,
  Assessment as AssessmentIcon,
  Security as SecurityIcon,
  TrendingUp as TrendingUpIcon,
  Close as CloseIcon,
  Sync as SyncIcon,
} from '@mui/icons-material';
import { useTheme } from '@mui/material/styles';
import { useApi } from '../services/api';

function ResponsibleAI() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [prompts, setPrompts] = useState([]);
  const [selectedPrompt, setSelectedPrompt] = useState(null);
  const [activeTab, setActiveTab] = useState(0);
  const [overallScore, setOverallScore] = useState(null);
  const [categoryScores, setCategoryScores] = useState({});
  
  const theme = useTheme();
  const api = useApi();

  useEffect(() => {
    // Feature is under development - show placeholder
    setLoading(false);
  }, []);

  const fetchPrompts = async () => {
    // Feature is under development
    setLoading(false);
  };

  const getGradeColor = (grade) => {
    switch (grade?.toUpperCase()) {
      case 'A': return 'success';
      case 'B': return 'info';
      case 'C': return 'warning';
      case 'D':
      case 'F': return 'error';
      default: return 'default';
    }
  };

  const getScoreColor = (score) => {
    if (score >= 90) return theme.palette.success.main;
    if (score >= 75) return theme.palette.info.main;
    if (score >= 60) return theme.palette.warning.main;
    return theme.palette.error.main;
  };

  const MetricCard = ({ title, value, icon, color, subtitle }) => (
    <Card sx={{ 
      height: 140,
      background: `linear-gradient(135deg, ${theme.palette[color].main}15, ${theme.palette[color].main}05)`,
      border: `3px solid #87CEEB`,
      borderRadius: 2,
      boxShadow: '0 8px 25px rgba(135, 206, 235, 0.3), 0 4px 10px rgba(135, 206, 235, 0.2)',
      transform: 'translateY(0)',
      transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
      '&:hover': {
        transform: 'translateY(-4px)',
        boxShadow: '0 12px 35px rgba(135, 206, 235, 0.4), 0 8px 15px rgba(135, 206, 235, 0.3)',
        border: `3px solid #4682B4`,
      },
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
          </Box>
          <Avatar sx={{ bgcolor: `${color}.main`, width: 56, height: 56 }}>
            {icon}
          </Avatar>
        </Box>
      </CardContent>
    </Card>
  );

  const TabPanel = ({ children, value, index }) => (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`rai-tabpanel-${index}`}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" gutterBottom sx={{ 
            background: `linear-gradient(45deg, ${theme.palette.primary.main}, ${theme.palette.secondary.main})`,
            backgroundClip: 'text',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            fontWeight: 700
          }}>
            Responsible AI
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Evaluate AI agent prompts for bias, safety, transparency, and ethical usage
          </Typography>
        </Box>
      </Box>

      {/* Coming Soon Feature */}
      <Card sx={{ 
        border: '3px solid #87CEEB', 
        borderRadius: 2,
        background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
        minHeight: '60vh',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        position: 'relative',
        overflow: 'hidden'
      }}>
        <CardContent sx={{ textAlign: 'center', zIndex: 1, maxWidth: 800, p: 4 }}>
          {/* Icon */}
          <Box
            sx={{
              bgcolor: 'primary.main',
              borderRadius: '50%',
              width: 120,
              height: 120,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 2rem',
              boxShadow: '0 8px 25px rgba(0,0,0,0.15)',
            }}
          >
            <SecurityIcon sx={{ fontSize: 60, color: 'white' }} />
          </Box>

          {/* Title */}
          <Typography variant="h3" gutterBottom sx={{ fontWeight: 700, color: 'primary.main' }}>
            Coming Soon
          </Typography>

          <Typography variant="h6" gutterBottom sx={{ color: 'text.secondary', mb: 3 }}>
            Responsible AI Evaluation
          </Typography>

          {/* Description */}
          <Typography variant="body1" paragraph sx={{ color: 'text.secondary', mb: 4, lineHeight: 1.8 }}>
            This feature is currently under development. Once available, you'll be able to:
          </Typography>

          {/* Feature List */}
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} md={6}>
              <Paper sx={{ p: 3, height: '100%', bgcolor: 'rgba(255,255,255,0.8)' }}>
                <CheckCircleIcon sx={{ fontSize: 40, color: 'success.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Prompt Analysis
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Automatically analyze all AI agent prompts for bias, safety concerns, and ethical considerations
                </Typography>
              </Paper>
            </Grid>
            <Grid item xs={12} md={6}>
              <Paper sx={{ p: 3, height: '100%', bgcolor: 'rgba(255,255,255,0.8)' }}>
                <AssessmentIcon sx={{ fontSize: 40, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Risk Assessment
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Get detailed risk scores and grades for each prompt with actionable recommendations
                </Typography>
              </Paper>
            </Grid>
            <Grid item xs={12} md={6}>
              <Paper sx={{ p: 3, height: '100%', bgcolor: 'rgba(255,255,255,0.8)' }}>
                <TrendingUpIcon sx={{ fontSize: 40, color: 'info.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Best Practices
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Ensure compliance with responsible AI principles including transparency and privacy protection
                </Typography>
              </Paper>
            </Grid>
            <Grid item xs={12} md={6}>
              <Paper sx={{ p: 3, height: '100%', bgcolor: 'rgba(255,255,255,0.8)' }}>
                <WarningIcon sx={{ fontSize: 40, color: 'warning.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Issue Detection
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Identify and categorize issues across multiple dimensions: bias, safety, ethics, and privacy
                </Typography>
              </Paper>
            </Grid>
          </Grid>

          {/* CTA */}
          <Alert severity="info" sx={{ mt: 4, textAlign: 'left' }}>
            <AlertTitle>Future Development</AlertTitle>
            This feature is part of our roadmap to provide comprehensive responsible AI governance. 
            Stay tuned for updates!
          </Alert>
        </CardContent>

        {/* Background Decoration */}
        <Box
          sx={{
            position: 'absolute',
            top: -50,
            right: -50,
            width: 300,
            height: 300,
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(135, 206, 235, 0.2), transparent)',
            zIndex: 0,
          }}
        />
        <Box
          sx={{
            position: 'absolute',
            bottom: -100,
            left: -100,
            width: 400,
            height: 400,
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(135, 206, 235, 0.15), transparent)',
            zIndex: 0,
          }}
        />
      </Card>

    </Box>
  );
}

export default ResponsibleAI;

