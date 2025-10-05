import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { Box } from '@mui/material';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Agents from './pages/Agents';
import Models from './pages/Models';
import Vulnerabilities from './pages/Vulnerabilities';
import AgentDetail from './pages/AgentDetail';
import ModelDetail from './pages/ModelDetail';
import Monitoring from './pages/Monitoring';
import Configuration from './pages/Configuration';
import ResponsibleAI from './pages/ResponsibleAI';
import { PollingProvider } from './contexts/PollingContext';

function App() {
  return (
    <PollingProvider>
      <Box sx={{ display: 'flex', minHeight: '100vh' }}>
        <Layout>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/agents" element={<Agents />} />
            <Route path="/agents/:id" element={<AgentDetail />} />
            <Route path="/models" element={<Models />} />
            <Route path="/models/:id" element={<ModelDetail />} />
            <Route path="/vulnerabilities" element={<Vulnerabilities />} />
            <Route path="/monitoring" element={<Monitoring />} />
            <Route path="/configuration" element={<Configuration />} />
            <Route path="/responsible-ai" element={<ResponsibleAI />} />
          </Routes>
        </Layout>
      </Box>
    </PollingProvider>
  );
}

export default App;
