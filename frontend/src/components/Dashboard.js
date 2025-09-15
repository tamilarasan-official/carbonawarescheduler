import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  LinearProgress,
  Chip,
  Button,
  Alert,
  CircularProgress
} from '@mui/material';
import {
  TrendingUp,
  Eco,
  Speed,
  AttachMoney,
  Schedule,
  CheckCircle,
  Error,
  Warning
} from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts';

import { apiService } from '../services/apiService';

const Dashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(loadDashboardData, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const data = await apiService.getDashboardData();
      setDashboardData(data);
      setError(null);
    } catch (err) {
      setError('Failed to load dashboard data');
      console.error('Dashboard error:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'healthy': return 'success';
      case 'warning': return 'warning';
      case 'error': return 'error';
      default: return 'default';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'healthy': return <CheckCircle />;
      case 'warning': return <Warning />;
      case 'error': return <Error />;
      default: return <Schedule />;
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
    return <Alert severity="error">{error}</Alert>;
  }

  if (!dashboardData) {
    return <Alert severity="info">No data available</Alert>;
  }

  const { metrics, charts, regions, jobs } = dashboardData;

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Carbon-Aware Scheduler Dashboard
      </Typography>
      
      {/* Key Metrics Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total CO₂ Saved
                  </Typography>
                  <Typography variant="h4" color="primary">
                    {metrics.total_co2_saved?.toFixed(2)} kg
                  </Typography>
                </Box>
                <Eco color="primary" sx={{ fontSize: 40 }} />
              </Box>
              <Box mt={2}>
                <LinearProgress 
                  variant="determinate" 
                  value={Math.min(100, (metrics.total_co2_saved / 1000) * 100)} 
                  sx={{ height: 8, borderRadius: 4 }}
                />
                <Typography variant="caption" color="textSecondary">
                  Target: 1000 kg
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Active Jobs
                  </Typography>
                  <Typography variant="h4" color="secondary">
                    {metrics.active_jobs}
                  </Typography>
                </Box>
                <Schedule color="secondary" sx={{ fontSize: 40 }} />
              </Box>
              <Box mt={2}>
                <Typography variant="body2" color="textSecondary">
                  {metrics.completed_jobs} completed today
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Cost Savings
                  </Typography>
                  <Typography variant="h4" color="success.main">
                    ${metrics.cost_savings?.toFixed(2)}
                  </Typography>
                </Box>
                <AttachMoney color="success" sx={{ fontSize: 40 }} />
              </Box>
              <Box mt={2}>
                <Typography variant="body2" color="textSecondary">
                  {metrics.cost_efficiency?.toFixed(1)}% efficiency
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Avg Carbon Intensity
                  </Typography>
                  <Typography variant="h4" color="warning.main">
                    {metrics.avg_carbon_intensity?.toFixed(0)} gCO₂/kWh
                  </Typography>
                </Box>
                <TrendingUp color="warning" sx={{ fontSize: 40 }} />
              </Box>
              <Box mt={2}>
                <Chip 
                  label={metrics.carbon_grade || 'B'} 
                  color={getStatusColor(metrics.carbon_grade === 'A' ? 'healthy' : 'warning')}
                  size="small"
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                CO₂ Savings Over Time
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={charts.co2_savings_timeline}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="time" />
                  <YAxis />
                  <Tooltip />
                  <Line 
                    type="monotone" 
                    dataKey="co2_saved" 
                    stroke="#4caf50" 
                    strokeWidth={2}
                    name="CO₂ Saved (kg)"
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
                    data={charts.job_status_distribution}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {charts.job_status_distribution.map((entry, index) => (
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

      {/* Regions and Jobs Row */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Regional Carbon Intensity
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={charts.regional_carbon_intensity}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="region" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="carbon_intensity" fill="#ff9800" name="gCO₂/kWh" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recent Jobs
              </Typography>
              <Box>
                {jobs.recent?.map((job, index) => (
                  <Box key={index} display="flex" alignItems="center" justifyContent="space-between" py={1}>
                    <Box>
                      <Typography variant="body2" fontWeight="medium">
                        {job.name}
                      </Typography>
                      <Typography variant="caption" color="textSecondary">
                        {job.region} • {job.status}
                      </Typography>
                    </Box>
                    <Box display="flex" alignItems="center" gap={1}>
                      <Chip 
                        label={job.status} 
                        size="small" 
                        color={getStatusColor(job.status === 'completed' ? 'healthy' : 'warning')}
                        icon={getStatusIcon(job.status === 'completed' ? 'healthy' : 'warning')}
                      />
                      {job.co2_saved && (
                        <Typography variant="caption" color="primary">
                          {job.co2_saved.toFixed(2)}kg saved
                        </Typography>
                      )}
                    </Box>
                  </Box>
                ))}
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* System Status */}
      <Box mt={4}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              System Status
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={4}>
                <Box display="flex" alignItems="center" gap={1}>
                  {getStatusIcon(metrics.prometheus_status)}
                  <Typography variant="body2">Prometheus</Typography>
                  <Chip 
                    label={metrics.prometheus_status} 
                    size="small" 
                    color={getStatusColor(metrics.prometheus_status)}
                  />
                </Box>
              </Grid>
              <Grid item xs={12} sm={4}>
                <Box display="flex" alignItems="center" gap={1}>
                  {getStatusIcon(metrics.grafana_status)}
                  <Typography variant="body2">Grafana</Typography>
                  <Chip 
                    label={metrics.grafana_status} 
                    size="small" 
                    color={getStatusColor(metrics.grafana_status)}
                  />
                </Box>
              </Grid>
              <Grid item xs={12} sm={4}>
                <Box display="flex" alignItems="center" gap={1}>
                  {getStatusIcon(metrics.scheduler_status)}
                  <Typography variant="body2">Scheduler</Typography>
                  <Chip 
                    label={metrics.scheduler_status} 
                    size="small" 
                    color={getStatusColor(metrics.scheduler_status)}
                  />
                </Box>
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      </Box>
    </Box>
  );
};

export default Dashboard;
