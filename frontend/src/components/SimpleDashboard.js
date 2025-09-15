import React, { useState, useEffect } from 'react';
import './SimpleDashboard.css';

const SimpleDashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 10000); // Refresh every 10 seconds
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      
      // Fetch data from our backend
      const [carbonResponse, regionsResponse, jobsResponse, statsResponse] = await Promise.all([
        fetch('http://127.0.0.1:5000/api/carbon/current'),
        fetch('http://127.0.0.1:5000/api/regions'),
        fetch('http://127.0.0.1:5000/api/jobs'),
        fetch('http://127.0.0.1:5000/api/stats')
      ]);

      const carbon = await carbonResponse.json();
      const regions = await regionsResponse.json();
      const jobs = await jobsResponse.json();
      const stats = await statsResponse.json();

      setData({ carbon, regions, jobs, stats });
      setError(null);
    } catch (err) {
      setError('Failed to connect to backend API. Make sure the backend is running on port 5000.');
      console.error('Dashboard error:', err);
    } finally {
      setLoading(false);
    }
  };

  const scheduleTestJob = async () => {
    try {
      const response = await fetch('http://127.0.0.1:5000/api/schedule/job', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: `test-job-${Date.now()}`,
          cpu_cores: Math.floor(Math.random() * 4) + 1,
          memory_gb: Math.floor(Math.random() * 8) + 2,
          deadline: new Date(Date.now() + 86400000).toISOString() // 24 hours from now
        })
      });
      
      const result = await response.json();
      console.log('Job scheduled:', result);
      loadData(); // Refresh data
    } catch (err) {
      console.error('Failed to schedule job:', err);
    }
  };

  if (loading && !data) {
    return (
      <div className="dashboard">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading Carbon-Aware Scheduler Dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard">
        <div className="error">
          <h2>🚨 Connection Error</h2>
          <p>{error}</p>
          <button onClick={loadData} className="retry-btn">Retry Connection</button>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>🌱 Carbon-Aware Cloud Scheduler</h1>
        <p>Intelligently scheduling workloads to minimize carbon footprint</p>
        <button onClick={loadData} className="refresh-btn">🔄 Refresh</button>
      </header>

      {/* Summary Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <h3>💾 Total Jobs</h3>
          <div className="stat-value">{data?.stats?.data?.total_jobs || 0}</div>
        </div>
        <div className="stat-card green">
          <h3>🌱 CO₂ Saved</h3>
          <div className="stat-value">{data?.stats?.data?.total_co2_saved || 0} kg</div>
        </div>
        <div className="stat-card blue">
          <h3>⚡ Avg Carbon</h3>
          <div className="stat-value">{data?.stats?.data?.avg_carbon_intensity || 0} g/kWh</div>
        </div>
        <div className="stat-card purple">
          <h3>🏆 Best Region</h3>
          <div className="stat-value">{data?.stats?.data?.best_region || 'N/A'}</div>
        </div>
      </div>

      {/* Carbon Intensity by Region */}
      <div className="section">
        <h2>🌍 Carbon Intensity by Region</h2>
        <div className="regions-grid">
          {data?.regions?.regions?.map(region => (
            <div key={region.id} className="region-card">
              <h4>{region.name}</h4>
              <div className="carbon-value" style={{
                color: region.carbon_intensity < 200 ? '#4CAF50' : 
                       region.carbon_intensity < 400 ? '#FF9800' : '#F44336'
              }}>
                {region.carbon_intensity} g CO₂/kWh
              </div>
              <div className="region-status">{region.status}</div>
              <div className="provider">{region.provider?.toUpperCase()}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Jobs */}
      <div className="section">
        <h2>📋 Recent Jobs</h2>
        <div className="jobs-actions">
          <button onClick={scheduleTestJob} className="schedule-btn">
            ⚡ Schedule Test Job
          </button>
        </div>
        
        {data?.jobs?.jobs?.length > 0 ? (
          <div className="jobs-table">
            <div className="table-header">
              <div>Job ID</div>
              <div>Name</div>
              <div>Region</div>
              <div>Carbon (g/kWh)</div>
              <div>CO₂ Saved (kg)</div>
              <div>Status</div>
            </div>
            {data.jobs.jobs.slice(-10).reverse().map(job => (
              <div key={job.job_id} className="table-row">
                <div>{job.job_id}</div>
                <div>{job.name}</div>
                <div>{job.scheduled_region}</div>
                <div>{job.carbon_intensity}</div>
                <div className="co2-saved">+{job.co2_saved_kg}</div>
                <div className="status-badge">{job.status}</div>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <p>No jobs scheduled yet. Click "Schedule Test Job" to get started!</p>
          </div>
        )}
      </div>

      {/* Carbon Data */}
      <div className="section">
        <h2>📊 Raw Carbon Data</h2>
        <div className="carbon-data">
          {Object.entries(data?.carbon?.data || {}).map(([region, info]) => (
            <div key={region} className="carbon-item">
              <strong>{region}:</strong> {info.intensity} g CO₂/kWh
              <small>({info.timestamp})</small>
            </div>
          ))}
        </div>
      </div>

      <footer className="dashboard-footer">
        <p>🌱 Reducing cloud carbon footprint one job at a time | Last updated: {new Date().toLocaleString()}</p>
      </footer>
    </div>
  );
};

export default SimpleDashboard;
