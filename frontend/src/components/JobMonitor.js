import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  IconButton,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
  CircularProgress,
  Tooltip
} from '@mui/material';
import {
  PlayArrow,
  Stop,
  Refresh,
  Add,
  Visibility,
  Cancel,
  CheckCircle,
  Error,
  Schedule,
  Eco
} from '@mui/icons-material';

import { apiService } from '../services/apiService';

const JobMonitor = () => {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedJob, setSelectedJob] = useState(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [newJob, setNewJob] = useState({
    name: '',
    cpu_cores: 1,
    memory_gb: 1,
    deadline: '',
    priority: 'medium',
    constraints: {}
  });

  useEffect(() => {
    loadJobs();
    const interval = setInterval(loadJobs, 10000); // Refresh every 10 seconds
    return () => clearInterval(interval);
  }, []);

  const loadJobs = async () => {
    try {
      setLoading(true);
      const data = await apiService.getJobs();
      setJobs(data);
      setError(null);
    } catch (err) {
      setError('Failed to load jobs');
      console.error('Jobs error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateJob = async () => {
    try {
      const jobData = {
        ...newJob,
        deadline: new Date(newJob.deadline).toISOString()
      };
      
      const result = await apiService.scheduleJob(jobData);
      if (result.success) {
        setDialogOpen(false);
        setNewJob({
          name: '',
          cpu_cores: 1,
          memory_gb: 1,
          deadline: '',
          priority: 'medium',
          constraints: {}
        });
        loadJobs();
      } else {
        setError(result.error || 'Failed to create job');
      }
    } catch (err) {
      setError('Failed to create job');
      console.error('Create job error:', err);
    }
  };

  const handleCancelJob = async (jobId) => {
    try {
      await apiService.cancelJob(jobId);
      loadJobs();
    } catch (err) {
      setError('Failed to cancel job');
      console.error('Cancel job error:', err);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed': return 'success';
      case 'running': return 'primary';
      case 'failed': return 'error';
      case 'pending': return 'warning';
      case 'scheduled': return 'info';
      default: return 'default';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed': return <CheckCircle />;
      case 'running': return <PlayArrow />;
      case 'failed': return <Error />;
      case 'pending': return <Schedule />;
      case 'scheduled': return <Schedule />;
      default: return <Schedule />;
    }
  };

  const formatDuration = (seconds) => {
    if (!seconds) return 'N/A';
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return `${hours}h ${minutes}m`;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleString();
  };

  if (loading && jobs.length === 0) {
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
          Job Monitor
        </Typography>
        <Box>
          <Button
            variant="outlined"
            startIcon={<Refresh />}
            onClick={loadJobs}
            sx={{ mr: 2 }}
          >
            Refresh
          </Button>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => setDialogOpen(true)}
          >
            New Job
          </Button>
        </Box>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Job Statistics */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Jobs
              </Typography>
              <Typography variant="h4">
                {jobs.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Running
              </Typography>
              <Typography variant="h4" color="primary">
                {jobs.filter(job => job.status === 'running').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Completed
              </Typography>
              <Typography variant="h4" color="success.main">
                {jobs.filter(job => job.status === 'completed').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Failed
              </Typography>
              <Typography variant="h4" color="error.main">
                {jobs.filter(job => job.status === 'failed').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Jobs Table */}
      <Card>
        <CardContent>
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Job Name</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Region</TableCell>
                  <TableCell>Resources</TableCell>
                  <TableCell>Priority</TableCell>
                  <TableCell>CO₂ Saved</TableCell>
                  <TableCell>Created</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {jobs.map((job) => (
                  <TableRow key={job.id}>
                    <TableCell>
                      <Typography variant="body2" fontWeight="medium">
                        {job.name}
                      </Typography>
                      <Typography variant="caption" color="textSecondary">
                        ID: {job.id}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Chip
                        icon={getStatusIcon(job.status)}
                        label={job.status}
                        color={getStatusColor(job.status)}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      <Box>
                        <Typography variant="body2">
                          {job.region || 'N/A'}
                        </Typography>
                        <Typography variant="caption" color="textSecondary">
                          {job.provider || 'N/A'}
                        </Typography>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {job.cpu_cores} CPU, {job.memory_gb}GB RAM
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Chip
                        label={job.priority}
                        size="small"
                        variant="outlined"
                      />
                    </TableCell>
                    <TableCell>
                      {job.co2_saved ? (
                        <Box display="flex" alignItems="center" gap={0.5}>
                          <Eco color="success" fontSize="small" />
                          <Typography variant="body2" color="success.main">
                            {job.co2_saved.toFixed(2)}kg
                          </Typography>
                        </Box>
                      ) : (
                        'N/A'
                      )}
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {formatDate(job.created_at)}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Box display="flex" gap={1}>
                        <Tooltip title="View Details">
                          <IconButton
                            size="small"
                            onClick={() => setSelectedJob(job)}
                          >
                            <Visibility />
                          </IconButton>
                        </Tooltip>
                        {job.status === 'running' && (
                          <Tooltip title="Cancel Job">
                            <IconButton
                              size="small"
                              color="error"
                              onClick={() => handleCancelJob(job.id)}
                            >
                              <Cancel />
                            </IconButton>
                          </Tooltip>
                        )}
                      </Box>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      {/* Create Job Dialog */}
      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>Create New Job</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Job Name"
                value={newJob.name}
                onChange={(e) => setNewJob({ ...newJob, name: e.target.value })}
                required
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth>
                <InputLabel>Priority</InputLabel>
                <Select
                  value={newJob.priority}
                  label="Priority"
                  onChange={(e) => setNewJob({ ...newJob, priority: e.target.value })}
                >
                  <MenuItem value="low">Low</MenuItem>
                  <MenuItem value="medium">Medium</MenuItem>
                  <MenuItem value="high">High</MenuItem>
                  <MenuItem value="critical">Critical</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="CPU Cores"
                type="number"
                value={newJob.cpu_cores}
                onChange={(e) => setNewJob({ ...newJob, cpu_cores: parseFloat(e.target.value) })}
                inputProps={{ min: 0.1, step: 0.1 }}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Memory (GB)"
                type="number"
                value={newJob.memory_gb}
                onChange={(e) => setNewJob({ ...newJob, memory_gb: parseFloat(e.target.value) })}
                inputProps={{ min: 0.1, step: 0.1 }}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Deadline"
                type="datetime-local"
                value={newJob.deadline}
                onChange={(e) => setNewJob({ ...newJob, deadline: e.target.value })}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleCreateJob} variant="contained">
            Create Job
          </Button>
        </DialogActions>
      </Dialog>

      {/* Job Details Dialog */}
      {selectedJob && (
        <Dialog open={!!selectedJob} onClose={() => setSelectedJob(null)} maxWidth="md" fullWidth>
          <DialogTitle>Job Details - {selectedJob.name}</DialogTitle>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Job ID</Typography>
                <Typography variant="body2">{selectedJob.id}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Status</Typography>
                <Chip
                  icon={getStatusIcon(selectedJob.status)}
                  label={selectedJob.status}
                  color={getStatusColor(selectedJob.status)}
                  size="small"
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Region</Typography>
                <Typography variant="body2">{selectedJob.region || 'N/A'}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Provider</Typography>
                <Typography variant="body2">{selectedJob.provider || 'N/A'}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>CPU Cores</Typography>
                <Typography variant="body2">{selectedJob.cpu_cores}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Memory</Typography>
                <Typography variant="body2">{selectedJob.memory_gb} GB</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Priority</Typography>
                <Typography variant="body2">{selectedJob.priority}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>CO₂ Saved</Typography>
                <Typography variant="body2">
                  {selectedJob.co2_saved ? `${selectedJob.co2_saved.toFixed(2)} kg` : 'N/A'}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Created</Typography>
                <Typography variant="body2">{formatDate(selectedJob.created_at)}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Scheduled</Typography>
                <Typography variant="body2">{formatDate(selectedJob.scheduled_at)}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Completed</Typography>
                <Typography variant="body2">{formatDate(selectedJob.completed_at)}</Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" gutterBottom>Duration</Typography>
                <Typography variant="body2">
                  {selectedJob.actual_duration ? formatDuration(selectedJob.actual_duration) : 'N/A'}
                </Typography>
              </Grid>
              {selectedJob.error_message && (
                <Grid item xs={12}>
                  <Typography variant="subtitle2" gutterBottom>Error Message</Typography>
                  <Typography variant="body2" color="error">
                    {selectedJob.error_message}
                  </Typography>
                </Grid>
              )}
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setSelectedJob(null)}>Close</Button>
            {selectedJob.status === 'running' && (
              <Button
                onClick={() => handleCancelJob(selectedJob.id)}
                color="error"
                variant="outlined"
              >
                Cancel Job
              </Button>
            )}
          </DialogActions>
        </Dialog>
      )}
    </Box>
  );
};

export default JobMonitor;
