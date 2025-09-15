import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Button,
  Alert,
  CircularProgress,
  Tabs,
  Tab
} from '@mui/material';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  AreaChart,
  Area,
  PieChart,
  Pie,
  Cell,
  ScatterChart,
  Scatter
} from 'recharts';

import { apiService } from '../services/apiService';

const Metrics = () => {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedTab, setSelectedTab] = useState(0);
  const [timeRange, setTimeRange] = useState('24h');
  const [selectedRegion, setSelectedRegion] = useState('all');

  useEffect(() => {
    loadMetrics();
    const interval = setInterval(loadMetrics, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, [timeRange, selectedRegion]);

  const loadMetrics = async () => {
    try {
      setLoading(true);
      const [co2Savings, efficiency, performance, cost] = await Promise.all([
        apiService.getCo2Savings(),
        apiService.getEfficiencyMetrics(),
        apiService.getPerformanceMetrics(),
        apiService.getCostMetrics()
      ]);

      setMetrics({
        co2Savings,
        efficiency,
        performance,
        cost
      });
      setError(null);
    } catch (err) {
      setError('Failed to load metrics');
      console.error('Metrics error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleTabChange = (event, newValue) => {
    setSelectedTab(newValue);
  };

  const getTimeRangeData = () => {
    // Mock data for different time ranges
    const baseData = [
      { time: '00:00', value: 120, co2: 15.2, cost: 45.3, efficiency: 85 },
      { time: '04:00', value: 95, co2: 12.8, cost: 38.7, efficiency: 78 },
      { time: '08:00', value: 180, co2: 22.1, cost: 67.2, efficiency: 92 },
      { time: '12:00', value: 220, co2: 28.5, cost: 82.1, efficiency: 88 },
      { time: '16:00', value: 195, co2: 25.3, cost: 74.6, efficiency: 90 },
      { time: '20:00', value: 150, co2: 18.7, cost: 58.9, efficiency: 82 }
    ];

    switch (timeRange) {
      case '1h':
        return baseData.slice(0, 6);
      case '24h':
        return baseData;
      case '7d':
        return baseData.map((item, index) => ({
          ...item,
          time: `Day ${index + 1}`,
          value: item.value * (0.8 + Math.random() * 0.4)
        }));
      case '30d':
        return baseData.map((item, index) => ({
          ...item,
          time: `Week ${index + 1}`,
          value: item.value * (0.7 + Math.random() * 0.6)
        }));
      default:
        return baseData;
    }
  };

  const getRegionalData = () => {
    return [
      { region: 'us-west-2', co2: 150, cost: 0.12, efficiency: 92, jobs: 45 },
      { region: 'us-east-1', co2: 300, cost: 0.10, efficiency: 78, jobs: 38 },
      { region: 'eu-west-1', co2: 250, cost: 0.15, efficiency: 85, jobs: 32 },
      { region: 'ap-southeast-1', co2: 500, cost: 0.08, efficiency: 65, jobs: 28 },
      { region: 'ca-central-1', co2: 100, cost: 0.18, efficiency: 95, jobs: 15 }
    ];
  };

  const getJobStatusData = () => {
    return [
      { name: 'Completed', value: 156, color: '#4caf50' },
      { name: 'Running', value: 23, color: '#2196f3' },
      { name: 'Pending', value: 8, color: '#ff9800' },
      { name: 'Failed', value: 3, color: '#f44336' }
    ];
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  const timeRangeData = getTimeRangeData();
  const regionalData = getRegionalData();
  const jobStatusData = getJobStatusData();

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">
          Performance Metrics
        </Typography>
        <Box display="flex" gap={2}>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Time Range</InputLabel>
            <Select
              value={timeRange}
              label="Time Range"
              onChange={(e) => setTimeRange(e.target.value)}
            >
              <MenuItem value="1h">Last Hour</MenuItem>
              <MenuItem value="24h">Last 24 Hours</MenuItem>
              <MenuItem value="7d">Last 7 Days</MenuItem>
              <MenuItem value="30d">Last 30 Days</MenuItem>
            </Select>
          </FormControl>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Region</InputLabel>
            <Select
              value={selectedRegion}
              label="Region"
              onChange={(e) => setSelectedRegion(e.target.value)}
            >
              <MenuItem value="all">All Regions</MenuItem>
              <MenuItem value="us-west-2">US West 2</MenuItem>
              <MenuItem value="us-east-1">US East 1</MenuItem>
              <MenuItem value="eu-west-1">EU West 1</MenuItem>
              <MenuItem value="ap-southeast-1">AP Southeast 1</MenuItem>
            </Select>
          </FormControl>
          <Button variant="outlined" onClick={loadMetrics}>
            Refresh
          </Button>
        </Box>
      </Box>

      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={selectedTab} onChange={handleTabChange}>
          <Tab label="Overview" />
          <Tab label="Carbon Metrics" />
          <Tab label="Performance" />
          <Tab label="Cost Analysis" />
          <Tab label="Regional Comparison" />
        </Tabs>
      </Box>

      {/* Overview Tab */}
      {selectedTab === 0 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  System Performance Over Time
                </Typography>
                <ResponsiveContainer width="100%" height={400}>
                  <LineChart data={timeRangeData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="time" />
                    <YAxis yAxisId="left" />
                    <YAxis yAxisId="right" orientation="right" />
                    <Tooltip />
                    <Line
                      yAxisId="left"
                      type="monotone"
                      dataKey="value"
                      stroke="#2196f3"
                      strokeWidth={2}
                      name="Active Jobs"
                    />
                    <Line
                      yAxisId="right"
                      type="monotone"
                      dataKey="efficiency"
                      stroke="#4caf50"
                      strokeWidth={2}
                      name="Efficiency %"
                    />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Job Status Distribution
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={jobStatusData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {jobStatusData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Carbon Metrics Tab */}
      {selectedTab === 1 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  CO₂ Savings Over Time
                </Typography>
                <ResponsiveContainer width="100%" height={400}>
                  <AreaChart data={timeRangeData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="time" />
                    <YAxis />
                    <Tooltip />
                    <Area
                      type="monotone"
                      dataKey="co2"
                      stroke="#4caf50"
                      fill="#4caf50"
                      fillOpacity={0.3}
                      name="CO₂ Saved (kg)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Total CO₂ Saved
                </Typography>
                <Typography variant="h3" color="primary" gutterBottom>
                  {metrics?.co2Savings?.total_co2_saved?.toFixed(2) || '0.00'} kg
                </Typography>
                <Typography variant="body2" color="textSecondary">
                  Equivalent to planting {Math.round((metrics?.co2Savings?.total_co2_saved || 0) / 22)} trees
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Performance Tab */}
      {selectedTab === 2 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Scheduling Efficiency
                </Typography>
                <ResponsiveContainer width="100%" height={400}>
                  <LineChart data={timeRangeData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="time" />
                    <YAxis domain={[0, 100]} />
                    <Tooltip />
                    <Line
                      type="monotone"
                      dataKey="efficiency"
                      stroke="#ff9800"
                      strokeWidth={2}
                      name="Efficiency %"
                    />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Performance Metrics
                </Typography>
                <Box mb={2}>
                  <Typography variant="body2" color="textSecondary">
                    Success Rate
                  </Typography>
                  <Typography variant="h4" color="success.main">
                    {metrics?.efficiency?.success_rate?.toFixed(1) || '0.0'}%
                  </Typography>
                </Box>
                <Box mb={2}>
                  <Typography variant="body2" color="textSecondary">
                    Avg Completion Time
                  </Typography>
                  <Typography variant="h4" color="primary">
                    {metrics?.efficiency?.average_completion_time_seconds ? 
                      `${Math.round(metrics.efficiency.average_completion_time_seconds / 60)}m` : '0m'}
                  </Typography>
                </Box>
                <Box>
                  <Typography variant="body2" color="textSecondary">
                    Total Jobs
                  </Typography>
                  <Typography variant="h4" color="secondary">
                    {metrics?.efficiency?.total_jobs || 0}
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Cost Analysis Tab */}
      {selectedTab === 3 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Cost Analysis Over Time
                </Typography>
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={timeRangeData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="time" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="cost" fill="#9c27b0" name="Cost ($)" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Cost Savings
                </Typography>
                <Typography variant="h3" color="success.main" gutterBottom>
                  ${metrics?.cost?.total_savings?.toFixed(2) || '0.00'}
                </Typography>
                <Typography variant="body2" color="textSecondary">
                  Savings from carbon-aware scheduling
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Regional Comparison Tab */}
      {selectedTab === 4 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Regional Performance Comparison
                </Typography>
                <ResponsiveContainer width="100%" height={400}>
                  <ScatterChart data={regionalData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="co2" name="Carbon Intensity" />
                    <YAxis dataKey="efficiency" name="Efficiency" />
                    <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                    <Scatter dataKey="jobs" fill="#2196f3" name="Job Count" />
                  </ScatterChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Regional Metrics
                </Typography>
                {regionalData.map((region, index) => (
                  <Box key={index} mb={2} p={2} sx={{ border: 1, borderColor: 'divider', borderRadius: 1 }}>
                    <Typography variant="subtitle2" gutterBottom>
                      {region.region}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      CO₂: {region.co2} g/kWh
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      Efficiency: {region.efficiency}%
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      Jobs: {region.jobs}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      Cost: ${region.cost}/hr
                    </Typography>
                  </Box>
                ))}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}
    </Box>
  );
};

export default Metrics;
