-- Database initialization script for Carbon-Aware Cloud Scheduler

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS carbon_scheduler;

-- Use the database
\c carbon_scheduler;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Insert sample cloud regions
INSERT INTO cloud_regions (name, provider, location, country, latitude, longitude, cost_per_hour, baseline_carbon_intensity, renewable_percentage, status) VALUES
('us-east-1', 'aws', 'Virginia, USA', 'USA', 39.0458, -77.4413, 0.10, 300, 25, 'active'),
('us-west-2', 'aws', 'Oregon, USA', 'USA', 45.5152, -122.6784, 0.12, 150, 60, 'active'),
('us-west-1', 'aws', 'California, USA', 'USA', 37.7749, -122.4194, 0.15, 200, 45, 'active'),
('eu-west-1', 'aws', 'Ireland', 'Ireland', 53.3498, -6.2603, 0.18, 250, 40, 'active'),
('eu-central-1', 'aws', 'Germany', 'Germany', 51.1657, 10.4515, 0.20, 400, 30, 'active'),
('ap-southeast-1', 'aws', 'Singapore', 'Singapore', 1.3521, 103.8198, 0.08, 500, 15, 'active'),
('ca-central-1', 'aws', 'Canada', 'Canada', 45.5017, -73.5673, 0.22, 100, 80, 'active'),
('gcp-us-central1', 'gcp', 'Iowa, USA', 'USA', 41.8781, -93.0977, 0.11, 180, 50, 'active'),
('gcp-europe-west1', 'gcp', 'Belgium', 'Belgium', 50.8503, 4.3517, 0.19, 220, 35, 'active'),
('azure-eastus', 'azure', 'Virginia, USA', 'USA', 37.4316, -78.6569, 0.13, 280, 30, 'active'),
('azure-westeurope', 'azure', 'Netherlands', 'Netherlands', 52.1326, 5.2913, 0.21, 350, 25, 'active');

-- Insert sample carbon intensity data
INSERT INTO carbon_intensity (region_id, carbon_intensity, renewable_percentage, fossil_percentage, data_source, confidence_level, timestamp) 
SELECT 
    r.id,
    r.baseline_carbon_intensity + (RANDOM() - 0.5) * 50, -- Add some variation
    r.renewable_percentage + (RANDOM() - 0.5) * 10, -- Add some variation
    100 - (r.renewable_percentage + (RANDOM() - 0.5) * 10),
    'mock',
    0.8,
    NOW() - INTERVAL '1 hour' * (RANDOM() * 24)
FROM cloud_regions r;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_jobs_status_created ON jobs(status, created_at);
CREATE INDEX IF NOT EXISTS idx_carbon_region_timestamp ON carbon_intensity(region_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_regions_status_carbon ON cloud_regions(status, baseline_carbon_intensity);
