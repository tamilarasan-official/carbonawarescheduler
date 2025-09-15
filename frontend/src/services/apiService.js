import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

class ApiService {
  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add request interceptor for logging
    this.client.interceptors.request.use(
      (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        console.error('API Request Error:', error);
        return Promise.reject(error);
      }
    );

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => {
        return response;
      },
      (error) => {
        console.error('API Response Error:', error.response?.data || error.message);
        return Promise.reject(error);
      }
    );
  }

  // Health and system status
  async getHealth() {
    const response = await this.client.get('/health');
    return response.data;
  }

  async getSystemHealth() {
    const response = await this.client.get('/api/metrics/health');
    return response.data;
  }

  // Dashboard data
  async getDashboardData() {
    const response = await this.client.get('/api/dashboard');
    return response.data;
  }

  // Carbon data
  async getCarbonData() {
    const response = await this.client.get('/api/carbon/current');
    return response.data.data || [];
  }

  async getCarbonForecast(region, hours = 24) {
    const response = await this.client.get('/api/carbon/forecast', {
      params: { region, hours }
    });
    return response.data.data || [];
  }

  // Jobs
  async getJobs(params = {}) {
    const response = await this.client.get('/api/jobs', { params });
    return response.data.data || [];
  }

  async getJobStatus(jobId) {
    const response = await this.client.get(`/api/schedule/status/${jobId}`);
    return response.data;
  }

  async scheduleJob(jobData) {
    const response = await this.client.post('/api/schedule/job', jobData);
    return response.data;
  }

  async cancelJob(jobId) {
    const response = await this.client.delete(`/api/schedule/job/${jobId}`);
    return response.data;
  }

  // Regions
  async getRegions() {
    const response = await this.client.get('/api/regions');
    return response.data.data || [];
  }

  // Metrics
  async getCo2Savings() {
    const response = await this.client.get('/api/metrics/savings');
    return response.data;
  }

  async getEfficiencyMetrics() {
    const response = await this.client.get('/api/metrics/efficiency');
    return response.data;
  }

  async getCostMetrics() {
    const response = await this.client.get('/api/metrics/costs');
    return response.data;
  }

  async getPerformanceMetrics() {
    const response = await this.client.get('/api/metrics/performance');
    return response.data;
  }

  // Routes
  async optimizeRoute(routeData) {
    const response = await this.client.post('/api/routes/optimize', routeData);
    return response.data;
  }

  // Heatmap data
  async getHeatmapData() {
    const response = await this.client.get('/api/heatmap/congestion');
    return response.data.data || [];
  }

  // Analytics
  async getPeakHours(regionId = null) {
    const response = await this.client.get('/api/analytics/peak-hours', {
      params: regionId ? { region_id: regionId } : {}
    });
    return response.data.data || [];
  }

  async getAccidentHotspots() {
    const response = await this.client.get('/api/analytics/accident-hotspots');
    return response.data.data || [];
  }

  async getTrafficEfficiency() {
    const response = await this.client.get('/api/analytics/efficiency');
    return response.data.data || [];
  }

  async getTrafficTrends(days = 7, regionId = null) {
    const response = await this.client.get('/api/analytics/trends', {
      params: { days, region_id: regionId }
    });
    return response.data.data || [];
  }

  // Data collection
  async collectTrafficData() {
    const response = await this.client.post('/api/data/collect');
    return response.data;
  }

  // Model training
  async trainModels() {
    const response = await this.client.post('/api/models/train');
    return response.data;
  }

  // Prometheus metrics
  async getPrometheusMetrics() {
    const response = await this.client.get('/metrics');
    return response.data;
  }

  // Utility methods
  async retryRequest(requestFn, maxRetries = 3) {
    let lastError;
    
    for (let i = 0; i < maxRetries; i++) {
      try {
        return await requestFn();
      } catch (error) {
        lastError = error;
        if (i < maxRetries - 1) {
          await new Promise(resolve => setTimeout(resolve, 1000 * (i + 1)));
        }
      }
    }
    
    throw lastError;
  }

  // Batch requests
  async batchRequest(requests) {
    const promises = requests.map(request => 
      this.retryRequest(() => request())
    );
    
    return Promise.allSettled(promises);
  }
}

export const apiService = new ApiService();
export default apiService;
