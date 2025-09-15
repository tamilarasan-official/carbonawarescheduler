import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  Slider,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Switch,
  FormControlLabel,
  Alert
} from '@mui/material';
import { MapContainer, TileLayer, CircleMarker, Popup, Tooltip } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

import { apiService } from '../services/apiService';

// Fix for default markers in react-leaflet
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});

const CarbonMap = () => {
  const [carbonData, setCarbonData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedRegion, setSelectedRegion] = useState('all');
  const [carbonThreshold, setCarbonThreshold] = useState([0, 1000]);
  const [showRenewable, setShowRenewable] = useState(true);
  const [mapCenter, setMapCenter] = useState([20, 0]);
  const [mapZoom, setMapZoom] = useState(2);

  useEffect(() => {
    loadCarbonData();
    const interval = setInterval(loadCarbonData, 60000); // Refresh every minute
    return () => clearInterval(interval);
  }, []);

  const loadCarbonData = async () => {
    try {
      setLoading(true);
      const data = await apiService.getCarbonData();
      setCarbonData(data);
      setError(null);
    } catch (err) {
      setError('Failed to load carbon data');
      console.error('Carbon data error:', err);
    } finally {
      setLoading(false);
    }
  };

  const getCarbonColor = (intensity) => {
    if (intensity <= 100) return '#4caf50'; // Green - Excellent
    if (intensity <= 200) return '#8bc34a'; // Light Green - Good
    if (intensity <= 300) return '#ffeb3b'; // Yellow - Fair
    if (intensity <= 500) return '#ff9800'; // Orange - Poor
    return '#f44336'; // Red - Very Poor
  };

  const getCarbonGrade = (intensity) => {
    if (intensity <= 100) return 'A';
    if (intensity <= 200) return 'B';
    if (intensity <= 300) return 'C';
    if (intensity <= 500) return 'D';
    return 'F';
  };

  const getMarkerSize = (intensity) => {
    // Scale marker size based on carbon intensity
    const minSize = 5;
    const maxSize = 20;
    const normalizedIntensity = Math.min(intensity / 1000, 1);
    return minSize + (maxSize - minSize) * normalizedIntensity;
  };

  const filteredData = carbonData.filter(region => {
    const intensity = region.carbon_intensity || 0;
    const renewable = region.renewable_percentage || 0;
    
    // Filter by region
    if (selectedRegion !== 'all' && region.region !== selectedRegion) {
      return false;
    }
    
    // Filter by carbon threshold
    if (intensity < carbonThreshold[0] || intensity > carbonThreshold[1]) {
      return false;
    }
    
    // Filter by renewable percentage
    if (showRenewable && renewable < 50) {
      return false;
    }
    
    return true;
  });

  const regions = [...new Set(carbonData.map(region => region.region))];

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <Typography>Loading carbon intensity data...</Typography>
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Carbon Intensity Heatmap
      </Typography>
      
      {/* Controls */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={3} alignItems="center">
            <Grid item xs={12} sm={6} md={3}>
              <FormControl fullWidth>
                <InputLabel>Region</InputLabel>
                <Select
                  value={selectedRegion}
                  label="Region"
                  onChange={(e) => setSelectedRegion(e.target.value)}
                >
                  <MenuItem value="all">All Regions</MenuItem>
                  {regions.map(region => (
                    <MenuItem key={region} value={region}>{region}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            
            <Grid item xs={12} sm={6} md={4}>
              <Typography gutterBottom>Carbon Intensity Range (gCO₂/kWh)</Typography>
              <Slider
                value={carbonThreshold}
                onChange={(e, newValue) => setCarbonThreshold(newValue)}
                valueLabelDisplay="auto"
                min={0}
                max={1000}
                step={10}
              />
            </Grid>
            
            <Grid item xs={12} sm={6} md={3}>
              <FormControlLabel
                control={
                  <Switch
                    checked={showRenewable}
                    onChange={(e) => setShowRenewable(e.target.checked)}
                  />
                }
                label="Show only renewable-heavy regions (>50%)"
              />
            </Grid>
            
            <Grid item xs={12} sm={6} md={2}>
              <Typography variant="body2" color="textSecondary">
                {filteredData.length} regions shown
              </Typography>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Map */}
      <Card>
        <CardContent>
          <Box height="600px">
            <MapContainer
              center={mapCenter}
              zoom={mapZoom}
              style={{ height: '100%', width: '100%' }}
            >
              <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              />
              
              {filteredData.map((region, index) => (
                <CircleMarker
                  key={index}
                  center={[region.latitude || 0, region.longitude || 0]}
                  radius={getMarkerSize(region.carbon_intensity)}
                  fillColor={getCarbonColor(region.carbon_intensity)}
                  color="#000"
                  weight={1}
                  opacity={0.8}
                  fillOpacity={0.6}
                >
                  <Popup>
                    <Box>
                      <Typography variant="h6" gutterBottom>
                        {region.region}
                      </Typography>
                      <Typography variant="body2" gutterBottom>
                        <strong>Provider:</strong> {region.provider}
                      </Typography>
                      <Typography variant="body2" gutterBottom>
                        <strong>Location:</strong> {region.location}
                      </Typography>
                      <Typography variant="body2" gutterBottom>
                        <strong>Carbon Intensity:</strong> {region.carbon_intensity?.toFixed(0)} gCO₂/kWh
                      </Typography>
                      <Typography variant="body2" gutterBottom>
                        <strong>Renewable:</strong> {region.renewable_percentage?.toFixed(1)}%
                      </Typography>
                      <Box mt={1}>
                        <Chip 
                          label={`Grade: ${getCarbonGrade(region.carbon_intensity)}`}
                          color={getCarbonGrade(region.carbon_intensity) === 'A' ? 'success' : 'warning'}
                          size="small"
                        />
                      </Box>
                    </Box>
                  </Popup>
                  
                  <Tooltip>
                    <Box>
                      <Typography variant="subtitle2">{region.region}</Typography>
                      <Typography variant="body2">
                        {region.carbon_intensity?.toFixed(0)} gCO₂/kWh
                      </Typography>
                      <Typography variant="body2">
                        {region.renewable_percentage?.toFixed(1)}% renewable
                      </Typography>
                    </Box>
                  </Tooltip>
                </CircleMarker>
              ))}
            </MapContainer>
          </Box>
        </CardContent>
      </Card>

      {/* Legend */}
      <Card sx={{ mt: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Carbon Intensity Legend
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} md={2}>
              <Box display="flex" alignItems="center" gap={1}>
                <Box 
                  width={20} 
                  height={20} 
                  bgcolor="#4caf50" 
                  borderRadius="50%"
                />
                <Typography variant="body2">A (0-100 gCO₂/kWh)</Typography>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={2}>
              <Box display="flex" alignItems="center" gap={1}>
                <Box 
                  width={20} 
                  height={20} 
                  bgcolor="#8bc34a" 
                  borderRadius="50%"
                />
                <Typography variant="body2">B (100-200 gCO₂/kWh)</Typography>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={2}>
              <Box display="flex" alignItems="center" gap={1}>
                <Box 
                  width={20} 
                  height={20} 
                  bgcolor="#ffeb3b" 
                  borderRadius="50%"
                />
                <Typography variant="body2">C (200-300 gCO₂/kWh)</Typography>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={2}>
              <Box display="flex" alignItems="center" gap={1}>
                <Box 
                  width={20} 
                  height={20} 
                  bgcolor="#ff9800" 
                  borderRadius="50%"
                />
                <Typography variant="body2">D (300-500 gCO₂/kWh)</Typography>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={2}>
              <Box display="flex" alignItems="center" gap={1}>
                <Box 
                  width={20} 
                  height={20} 
                  bgcolor="#f44336" 
                  borderRadius="50%"
                />
                <Typography variant="body2">F (500+ gCO₂/kWh)</Typography>
              </Box>
            </Grid>
          </Grid>
        </CardContent>
      </Card>
    </Box>
  );
};

export default CarbonMap;
