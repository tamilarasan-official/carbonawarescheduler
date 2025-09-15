import io from 'socket.io-client';

class WebSocketService {
  constructor() {
    this.socket = null;
    this.listeners = new Map();
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.reconnectDelay = 1000;
  }

  connect() {
    const wsUrl = process.env.REACT_APP_WS_URL || 'http://localhost:5000';
    
    this.socket = io(wsUrl, {
      transports: ['websocket', 'polling'],
      timeout: 20000,
      forceNew: true
    });

    this.socket.on('connect', () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
      this.emit('connect');
    });

    this.socket.on('disconnect', (reason) => {
      console.log('WebSocket disconnected:', reason);
      this.emit('disconnect', reason);
      
      if (reason === 'io server disconnect') {
        // Server disconnected, try to reconnect
        this.handleReconnect();
      }
    });

    this.socket.on('connect_error', (error) => {
      console.error('WebSocket connection error:', error);
      this.handleReconnect();
    });

    // Set up default event listeners
    this.setupDefaultListeners();
  }

  setupDefaultListeners() {
    // System health updates
    this.socket.on('system_health', (data) => {
      this.emit('system_health', data);
    });

    // Job status updates
    this.socket.on('job_status_update', (data) => {
      this.emit('job_status_update', data);
    });

    // Carbon data updates
    this.socket.on('carbon_data_update', (data) => {
      this.emit('carbon_data_update', data);
    });

    // Metrics updates
    this.socket.on('metrics_update', (data) => {
      this.emit('metrics_update', data);
    });

    // Error notifications
    this.socket.on('error', (error) => {
      console.error('WebSocket error:', error);
      this.emit('error', error);
    });
  }

  handleReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1);
      
      console.log(`Attempting to reconnect in ${delay}ms (attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
      
      setTimeout(() => {
        if (this.socket && !this.socket.connected) {
          this.socket.connect();
        }
      }, delay);
    } else {
      console.error('Max reconnection attempts reached');
      this.emit('max_reconnect_attempts');
    }
  }

  disconnect() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
    }
    this.listeners.clear();
  }

  on(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event).add(callback);
  }

  off(event, callback) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).delete(callback);
    }
  }

  emit(event, data) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error(`Error in event listener for ${event}:`, error);
        }
      });
    }
  }

  // Specific event subscriptions
  subscribeToJobUpdates(jobId) {
    if (this.socket && this.socket.connected) {
      this.socket.emit('subscribe_job', jobId);
    }
  }

  unsubscribeFromJobUpdates(jobId) {
    if (this.socket && this.socket.connected) {
      this.socket.emit('unsubscribe_job', jobId);
    }
  }

  subscribeToRegionUpdates(regionId) {
    if (this.socket && this.socket.connected) {
      this.socket.emit('subscribe_region', regionId);
    }
  }

  unsubscribeFromRegionUpdates(regionId) {
    if (this.socket && this.socket.connected) {
      this.socket.emit('unsubscribe_region', regionId);
    }
  }

  // Send data to server
  send(event, data) {
    if (this.socket && this.socket.connected) {
      this.socket.emit(event, data);
    } else {
      console.warn('WebSocket not connected, cannot send:', event, data);
    }
  }

  // Request data from server
  request(event, data) {
    return new Promise((resolve, reject) => {
      if (!this.socket || !this.socket.connected) {
        reject(new Error('WebSocket not connected'));
        return;
      }

      const timeout = setTimeout(() => {
        reject(new Error('Request timeout'));
      }, 10000);

      this.socket.emit(event, data, (response) => {
        clearTimeout(timeout);
        if (response.error) {
          reject(new Error(response.error));
        } else {
          resolve(response.data);
        }
      });
    });
  }

  // Connection status
  isConnected() {
    return this.socket && this.socket.connected;
  }

  // Get connection info
  getConnectionInfo() {
    if (!this.socket) {
      return { connected: false, id: null };
    }

    return {
      connected: this.socket.connected,
      id: this.socket.id,
      transport: this.socket.io.engine.transport.name
    };
  }
}

export const websocketService = new WebSocketService();
export default websocketService;
