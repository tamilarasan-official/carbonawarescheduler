import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Box, AppBar, Toolbar, Typography, Container, Tabs, Tab } from '@mui/material';
import { green, blue } from '@mui/material/colors';

// Components
import Dashboard from './components/Dashboard';
import CarbonMap from './components/CarbonMap';
import JobMonitor from './components/JobMonitor';
import Metrics from './components/Metrics';
import Settings from './components/Settings';

// Services
import { apiService } from './services/apiService';
import { websocketService } from './services/websocketService';

// Create theme
const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: green[600],
    },
    secondary: {
      main: blue[600],
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    h4: {
      fontWeight: 600,
    },
    h6: {
      fontWeight: 500,
    },
  },
});

function App() {
  const [currentTab, setCurrentTab] = useState(0);
  const [systemHealth, setSystemHealth] = useState(null);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    // Initialize services
    initializeServices();
    
    // Set up WebSocket connection
    websocketService.connect();
    websocketService.on('connect', () => setIsConnected(true));
    websocketService.on('disconnect', () => setIsConnected(false));
    websocketService.on('system_health', setSystemHealth);

    return () => {
      websocketService.disconnect();
    };
  }, []);

  const initializeServices = async () => {
    try {
      // Check system health
      const health = await apiService.getSystemHealth();
      setSystemHealth(health);
    } catch (error) {
      console.error('Failed to initialize services:', error);
    }
  };

  const handleTabChange = (event, newValue) => {
    setCurrentTab(newValue);
  };

  const TabPanel = ({ children, value, index, ...other }) => (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`tabpanel-${index}`}
      aria-labelledby={`tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Box sx={{ flexGrow: 1 }}>
          <AppBar position="static" elevation={2}>
            <Toolbar>
              <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
                🌱 Carbon-Aware Cloud Scheduler
              </Typography>
              <Typography variant="body2" sx={{ mr: 2 }}>
                {isConnected ? '🟢 Connected' : '🔴 Disconnected'}
              </Typography>
              {systemHealth && (
                <Typography variant="body2">
                  Jobs: {systemHealth.total_jobs} | CO₂ Saved: {systemHealth.total_co2_saved?.toFixed(2)}kg
                </Typography>
              )}
            </Toolbar>
          </AppBar>

          <Container maxWidth="xl" sx={{ mt: 2 }}>
            <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 2 }}>
              <Tabs value={currentTab} onChange={handleTabChange} aria-label="dashboard tabs">
                <Tab label="Dashboard" />
                <Tab label="Carbon Map" />
                <Tab label="Job Monitor" />
                <Tab label="Metrics" />
                <Tab label="Settings" />
              </Tabs>
            </Box>

            <TabPanel value={currentTab} index={0}>
              <Dashboard />
            </TabPanel>
            <TabPanel value={currentTab} index={1}>
              <CarbonMap />
            </TabPanel>
            <TabPanel value={currentTab} index={2}>
              <JobMonitor />
            </TabPanel>
            <TabPanel value={currentTab} index={3}>
              <Metrics />
            </TabPanel>
            <TabPanel value={currentTab} index={4}>
              <Settings />
            </TabPanel>
          </Container>
        </Box>
      </Router>
    </ThemeProvider>
  );
}

export default App;
