import React, { useState, useEffect, useCallback } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Button,
  Alert,
  CircularProgress,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  IconButton,
} from '@mui/material';
import {
  ArrowBack as ArrowBackIcon,
  Link as LinkIcon,
  Code as CodeIcon,
  Info as InfoIcon,
} from '@mui/icons-material';
import { useParams, useNavigate } from 'react-router-dom';
import { useApi } from '../services/api';

function AgentDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [agent, setAgent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { getAgent } = useApi();

  const fetchAgent = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getAgent(id).catch(err => {
        if (err.isNotFound) {
          return null; // Return null for 404, don't retry
        }
        throw err; // Re-throw other errors
      });
      setAgent(data);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching agent:', err);
      // Set agent to null to prevent further retries
      setAgent(null);
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    fetchAgent();
  }, [fetchAgent]);


  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'success';
      case 'inactive': return 'default';
      case 'error': return 'error';
      default: return 'default';
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" action={
        <Button color="inherit" size="small" onClick={fetchAgent}>
          Retry
        </Button>
      }>
        Error loading agent: {error}
      </Alert>
    );
  }

  if (!agent) {
    return (
      <Alert severity="warning">
        Agent not found
      </Alert>
    );
  }

  return (
    <Box>
      {/* Header */}
      <Box display="flex" alignItems="center" mb={3}>
        <IconButton onClick={() => navigate('/agents')} sx={{ mr: 2 }}>
          <ArrowBackIcon />
        </IconButton>
        <Box flexGrow={1}>
          <Typography variant="h4" gutterBottom>
            {agent.name}
          </Typography>
          <Box display="flex" alignItems="center" gap={2}>
            <Chip
              label={agent.status}
              color={getStatusColor(agent.status)}
              size="small"
            />
            <Typography variant="body2" color="text.secondary">
              Last seen: {agent.last_seen ? new Date(agent.last_seen).toLocaleString() : 'Never'}
            </Typography>
          </Box>
        </Box>
      </Box>

      <Grid container spacing={3}>
        {/* Basic Information */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Basic Information
              </Typography>
              <List dense>
                <ListItem>
                  <ListItemIcon>
                    <InfoIcon />
                  </ListItemIcon>
                  <ListItemText
                    primary="Name"
                    secondary={agent.name}
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon>
                    <CodeIcon />
                  </ListItemIcon>
                  <ListItemText
                    primary="Type"
                    secondary={agent.type}
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon>
                    <CodeIcon />
                  </ListItemIcon>
                  <ListItemText
                    primary="Framework"
                    secondary={agent.framework || 'N/A'}
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon>
                    <InfoIcon />
                  </ListItemIcon>
                  <ListItemText
                    primary="Status"
                    secondary={
                      <Chip
                        label={agent.status}
                        color={getStatusColor(agent.status)}
                        size="small"
                      />
                    }
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon>
                    <LinkIcon />
                  </ListItemIcon>
                  <ListItemText
                    primary="File Path"
                    secondary={
                      <Typography 
                        variant="body2" 
                        sx={{ 
                          fontFamily: 'monospace',
                          wordBreak: 'break-all',
                          backgroundColor: 'grey.100',
                          padding: 1,
                          borderRadius: 1,
                          fontSize: '0.875rem'
                        }}
                      >
                        {agent.path || 'N/A'}
                      </Typography>
                    }
                  />
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Endpoints */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Endpoints
              </Typography>
              {agent.endpoints && agent.endpoints.length > 0 ? (
                <List dense>
                  {agent.endpoints.map((endpoint, index) => (
                    <ListItem key={index}>
                      <ListItemIcon>
                        <LinkIcon />
                      </ListItemIcon>
                      <ListItemText
                        primary={endpoint}
                        secondary="Endpoint URL"
                      />
                    </ListItem>
                  ))}
                </List>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No endpoints configured
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Associated Models */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Associated Models
              </Typography>
              {agent.models && agent.models.length > 0 ? (
                <List dense>
                  {agent.models.map((modelId, index) => (
                    <ListItem key={index}>
                      <ListItemText
                        primary={modelId}
                        secondary="Model ID"
                      />
                    </ListItem>
                  ))}
                </List>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No models associated
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Metadata */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Metadata
              </Typography>
              {agent.metadata && Object.keys(agent.metadata).length > 0 ? (
                <Box>
                  <pre style={{ 
                    fontSize: '0.875rem', 
                    backgroundColor: '#f5f5f5', 
                    padding: '1rem', 
                    borderRadius: '4px',
                    overflow: 'auto',
                    maxHeight: '300px'
                  }}>
                    {JSON.stringify(agent.metadata, null, 2)}
                  </pre>
                </Box>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No metadata available
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

      </Grid>
    </Box>
  );
}

export default AgentDetail;
