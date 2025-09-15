import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  TextField,
  Button,
  Switch,
  FormControlLabel,
  Divider,
  Alert,
  CircularProgress,
  Tabs,
  Tab,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
  Chip
} from '@mui/material';
import {
  Save,
  Refresh,
  Settings as SettingsIcon,
  Eco,
  Speed,
  AttachMoney,
  Security
} from '@mui/icons-material';

const Settings = () => {
  const [settings, setSettings] = useState({
    // Scheduler settings
    carbonWeight: 0.5,
    costWeight: 0.2,
    performanceWeight: 0.2,
    reliabilityWeight: 0.1,
    
    // Carbon thresholds
    excellentThreshold: 100,
    goodThreshold: 200,
    fairThreshold: 300,
    poorThreshold: 500,
    
    // Job settings
    defaultPriority: 'medium',
    maxRetries: 3,
    timeoutMinutes: 60,
    
    // Monitoring settings
    refreshInterval: 30,
    enableAlerts: true,
    alertThreshold: 80,
    
    // API settings
    electricityMapsEnabled: true,
    watttimeEnabled: true,
    mockDataEnabled: false,
    
    // Security settings
    enableAuth: false,
    sessionTimeout: 30,
    enableAuditLog: true
  });

  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [selectedTab, setSelectedTab] = useState(0);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      setLoading(true);
      // In a real app, this would load from the backend
      // const response = await apiService.getSettings();
      // setSettings(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to load settings');
      console.error('Settings error:', err);
    } finally {
      setLoading(false);
    }
  };

  const saveSettings = async () => {
    try {
      setSaving(true);
      // In a real app, this would save to the backend
      // await apiService.updateSettings(settings);
      setSuccess('Settings saved successfully');
      setTimeout(() => setSuccess(null), 3000);
    } catch (err) {
      setError('Failed to save settings');
      console.error('Save settings error:', err);
    } finally {
      setSaving(false);
    }
  };

  const handleChange = (field, value) => {
    setSettings(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleWeightChange = (field, value) => {
    const newSettings = { ...settings };
    newSettings[field] = value;
    
    // Ensure weights sum to 1.0
    const totalWeight = newSettings.carbonWeight + newSettings.costWeight + 
                       newSettings.performanceWeight + newSettings.reliabilityWeight;
    
    if (totalWeight > 1.0) {
      const scale = 1.0 / totalWeight;
      newSettings.carbonWeight *= scale;
      newSettings.costWeight *= scale;
      newSettings.performanceWeight *= scale;
      newSettings.reliabilityWeight *= scale;
    }
    
    setSettings(newSettings);
  };

  const resetToDefaults = () => {
    setSettings({
      carbonWeight: 0.5,
      costWeight: 0.2,
      performanceWeight: 0.2,
      reliabilityWeight: 0.1,
      excellentThreshold: 100,
      goodThreshold: 200,
      fairThreshold: 300,
      poorThreshold: 500,
      defaultPriority: 'medium',
      maxRetries: 3,
      timeoutMinutes: 60,
      refreshInterval: 30,
      enableAlerts: true,
      alertThreshold: 80,
      electricityMapsEnabled: true,
      watttimeEnabled: true,
      mockDataEnabled: false,
      enableAuth: false,
      sessionTimeout: 30,
      enableAuditLog: true
    });
  };

  const handleTabChange = (event, newValue) => {
    setSelectedTab(newValue);
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">
          Settings
        </Typography>
        <Box>
          <Button
            variant="outlined"
            startIcon={<Refresh />}
            onClick={loadSettings}
            sx={{ mr: 2 }}
          >
            Refresh
          </Button>
          <Button
            variant="contained"
            startIcon={<Save />}
            onClick={saveSettings}
            disabled={saving}
          >
            {saving ? 'Saving...' : 'Save Settings'}
          </Button>
        </Box>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {success && (
        <Alert severity="success" sx={{ mb: 3 }}>
          {success}
        </Alert>
      )}

      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={selectedTab} onChange={handleTabChange}>
          <Tab icon={<Eco />} label="Scheduler" />
          <Tab icon={<Speed />} label="Performance" />
          <Tab icon={<AttachMoney />} label="Costs" />
          <Tab icon={<Security />} label="Security" />
        </Tabs>
      </Box>

      {/* Scheduler Settings Tab */}
      {selectedTab === 0 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Scheduling Weights
                </Typography>
                <Typography variant="body2" color="textSecondary" gutterBottom>
                  Adjust the importance of different factors in scheduling decisions
                </Typography>
                
                <Box mt={3}>
                  <Typography gutterBottom>Carbon Intensity Weight</Typography>
                  <Slider
                    value={settings.carbonWeight}
                    onChange={(e, value) => handleWeightChange('carbonWeight', value)}
                    min={0}
                    max={1}
                    step={0.1}
                    valueLabelDisplay="auto"
                    valueLabelFormat={(value) => `${(value * 100).toFixed(0)}%`}
                  />
                </Box>
                
                <Box mt={3}>
                  <Typography gutterBottom>Cost Weight</Typography>
                  <Slider
                    value={settings.costWeight}
                    onChange={(e, value) => handleWeightChange('costWeight', value)}
                    min={0}
                    max={1}
                    step={0.1}
                    valueLabelDisplay="auto"
                    valueLabelFormat={(value) => `${(value * 100).toFixed(0)}%`}
                  />
                </Box>
                
                <Box mt={3}>
                  <Typography gutterBottom>Performance Weight</Typography>
                  <Slider
                    value={settings.performanceWeight}
                    onChange={(e, value) => handleWeightChange('performanceWeight', value)}
                    min={0}
                    max={1}
                    step={0.1}
                    valueLabelDisplay="auto"
                    valueLabelFormat={(value) => `${(value * 100).toFixed(0)}%`}
                  />
                </Box>
                
                <Box mt={3}>
                  <Typography gutterBottom>Reliability Weight</Typography>
                  <Slider
                    value={settings.reliabilityWeight}
                    onChange={(e, value) => handleWeightChange('reliabilityWeight', value)}
                    min={0}
                    max={1}
                    step={0.1}
                    valueLabelDisplay="auto"
                    valueLabelFormat={(value) => `${(value * 100).toFixed(0)}%`}
                  />
                </Box>
                
                <Box mt={2}>
                  <Typography variant="body2" color="textSecondary">
                    Total Weight: {(settings.carbonWeight + settings.costWeight + 
                      settings.performanceWeight + settings.reliabilityWeight) * 100}%
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Carbon Intensity Thresholds
                </Typography>
                <Typography variant="body2" color="textSecondary" gutterBottom>
                  Define carbon intensity grades (gCO₂/kWh)
                </Typography>
                
                <Box mt={3}>
                  <Typography gutterBottom>Excellent (Grade A)</Typography>
                  <Slider
                    value={settings.excellentThreshold}
                    onChange={(e, value) => handleChange('excellentThreshold', value)}
                    min={0}
                    max={200}
                    step={10}
                    valueLabelDisplay="auto"
                    valueLabelFormat={(value) => `${value} gCO₂/kWh`}
                  />
                </Box>
                
                <Box mt={3}>
                  <Typography gutterBottom>Good (Grade B)</Typography>
                  <Slider
                    value={settings.goodThreshold}
                    onChange={(e, value) => handleChange('goodThreshold', value)}
                    min={settings.excellentThreshold}
                    max={400}
                    step={10}
                    valueLabelDisplay="auto"
                    valueLabelFormat={(value) => `${value} gCO₂/kWh`}
                  />
                </Box>
                
                <Box mt={3}>
                  <Typography gutterBottom>Fair (Grade C)</Typography>
                  <Slider
                    value={settings.fairThreshold}
                    onChange={(e, value) => handleChange('fairThreshold', value)}
                    min={settings.goodThreshold}
                    max={600}
                    step={10}
                    valueLabelDisplay="auto"
                    valueLabelFormat={(value) => `${value} gCO₂/kWh`}
                  />
                </Box>
                
                <Box mt={3}>
                  <Typography gutterBottom>Poor (Grade D)</Typography>
                  <Slider
                    value={settings.poorThreshold}
                    onChange={(e, value) => handleChange('poorThreshold', value)}
                    min={settings.fairThreshold}
                    max={1000}
                    step={10}
                    valueLabelDisplay="auto"
                    valueLabelFormat={(value) => `${value} gCO₂/kWh`}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Performance Settings Tab */}
      {selectedTab === 1 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Job Settings
                </Typography>
                
                <FormControl fullWidth sx={{ mb: 3 }}>
                  <InputLabel>Default Priority</InputLabel>
                  <Select
                    value={settings.defaultPriority}
                    label="Default Priority"
                    onChange={(e) => handleChange('defaultPriority', e.target.value)}
                  >
                    <MenuItem value="low">Low</MenuItem>
                    <MenuItem value="medium">Medium</MenuItem>
                    <MenuItem value="high">High</MenuItem>
                    <MenuItem value="critical">Critical</MenuItem>
                  </Select>
                </FormControl>
                
                <TextField
                  fullWidth
                  label="Max Retries"
                  type="number"
                  value={settings.maxRetries}
                  onChange={(e) => handleChange('maxRetries', parseInt(e.target.value))}
                  sx={{ mb: 3 }}
                  inputProps={{ min: 0, max: 10 }}
                />
                
                <TextField
                  fullWidth
                  label="Timeout (minutes)"
                  type="number"
                  value={settings.timeoutMinutes}
                  onChange={(e) => handleChange('timeoutMinutes', parseInt(e.target.value))}
                  sx={{ mb: 3 }}
                  inputProps={{ min: 1, max: 1440 }}
                />
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Monitoring Settings
                </Typography>
                
                <TextField
                  fullWidth
                  label="Refresh Interval (seconds)"
                  type="number"
                  value={settings.refreshInterval}
                  onChange={(e) => handleChange('refreshInterval', parseInt(e.target.value))}
                  sx={{ mb: 3 }}
                  inputProps={{ min: 5, max: 300 }}
                />
                
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableAlerts}
                      onChange={(e) => handleChange('enableAlerts', e.target.checked)}
                    />
                  }
                  label="Enable Alerts"
                  sx={{ mb: 3 }}
                />
                
                {settings.enableAlerts && (
                  <Box>
                    <Typography gutterBottom>Alert Threshold (%)</Typography>
                    <Slider
                      value={settings.alertThreshold}
                      onChange={(e, value) => handleChange('alertThreshold', value)}
                      min={0}
                      max={100}
                      step={5}
                      valueLabelDisplay="auto"
                      valueLabelFormat={(value) => `${value}%`}
                    />
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Cost Settings Tab */}
      {selectedTab === 2 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Cost Optimization
                </Typography>
                <Typography variant="body2" color="textSecondary" gutterBottom>
                  Configure cost-related settings for scheduling decisions
                </Typography>
                
                <Box mt={3}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={settings.electricityMapsEnabled}
                        onChange={(e) => handleChange('electricityMapsEnabled', e.target.checked)}
                      />
                    }
                    label="Enable ElectricityMaps API"
                    sx={{ mb: 2 }}
                  />
                </Box>
                
                <Box>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={settings.watttimeEnabled}
                        onChange={(e) => handleChange('watttimeEnabled', e.target.checked)}
                      />
                    }
                    label="Enable WattTime API"
                    sx={{ mb: 2 }}
                  />
                </Box>
                
                <Box>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={settings.mockDataEnabled}
                        onChange={(e) => handleChange('mockDataEnabled', e.target.checked)}
                      />
                    }
                    label="Use Mock Data (for testing)"
                    sx={{ mb: 2 }}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  API Configuration
                </Typography>
                <Typography variant="body2" color="textSecondary" gutterBottom>
                  Configure external API integrations
                </Typography>
                
                <Box mt={3}>
                  <Chip
                    label={settings.electricityMapsEnabled ? 'Enabled' : 'Disabled'}
                    color={settings.electricityMapsEnabled ? 'success' : 'default'}
                    sx={{ mb: 1 }}
                  />
                  <Typography variant="body2" color="textSecondary">
                    ElectricityMaps API for carbon intensity data
                  </Typography>
                </Box>
                
                <Box mt={2}>
                  <Chip
                    label={settings.watttimeEnabled ? 'Enabled' : 'Disabled'}
                    color={settings.watttimeEnabled ? 'success' : 'default'}
                    sx={{ mb: 1 }}
                  />
                  <Typography variant="body2" color="textSecondary">
                    WattTime API for real-time carbon data
                  </Typography>
                </Box>
                
                <Box mt={2}>
                  <Chip
                    label={settings.mockDataEnabled ? 'Enabled' : 'Disabled'}
                    color={settings.mockDataEnabled ? 'warning' : 'default'}
                    sx={{ mb: 1 }}
                  />
                  <Typography variant="body2" color="textSecondary">
                    Mock data for testing and development
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Security Settings Tab */}
      {selectedTab === 3 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Authentication
                </Typography>
                
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableAuth}
                      onChange={(e) => handleChange('enableAuth', e.target.checked)}
                    />
                  }
                  label="Enable Authentication"
                  sx={{ mb: 3 }}
                />
                
                {settings.enableAuth && (
                  <TextField
                    fullWidth
                    label="Session Timeout (minutes)"
                    type="number"
                    value={settings.sessionTimeout}
                    onChange={(e) => handleChange('sessionTimeout', parseInt(e.target.value))}
                    sx={{ mb: 3 }}
                    inputProps={{ min: 5, max: 1440 }}
                  />
                )}
                
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableAuditLog}
                      onChange={(e) => handleChange('enableAuditLog', e.target.checked)}
                    />
                  }
                  label="Enable Audit Logging"
                />
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Security Status
                </Typography>
                
                <Box mt={2}>
                  <Chip
                    label={settings.enableAuth ? 'Enabled' : 'Disabled'}
                    color={settings.enableAuth ? 'success' : 'default'}
                    sx={{ mb: 1 }}
                  />
                  <Typography variant="body2" color="textSecondary">
                    User Authentication
                  </Typography>
                </Box>
                
                <Box mt={2}>
                  <Chip
                    label={settings.enableAuditLog ? 'Enabled' : 'Disabled'}
                    color={settings.enableAuditLog ? 'success' : 'default'}
                    sx={{ mb: 1 }}
                  />
                  <Typography variant="body2" color="textSecondary">
                    Audit Logging
                  </Typography>
                </Box>
                
                <Box mt={2}>
                  <Chip
                    label={`${settings.sessionTimeout} min`}
                    color="info"
                    sx={{ mb: 1 }}
                  />
                  <Typography variant="body2" color="textSecondary">
                    Session Timeout
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Reset Button */}
      <Box mt={4} display="flex" justifyContent="center">
        <Button
          variant="outlined"
          color="warning"
          onClick={resetToDefaults}
        >
          Reset to Defaults
        </Button>
      </Box>
    </Box>
  );
};

export default Settings;
