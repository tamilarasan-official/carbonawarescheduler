-- PostgreSQL Database Initialization Script for Carbon-Aware Scheduler

-- Create tables
CREATE TABLE IF NOT EXISTS cloud_regions (
    id SERIAL PRIMARY KEY,
    region_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    provider VARCHAR(50) NOT NULL,
    country VARCHAR(10) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    job_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    cpu_cores INTEGER NOT NULL DEFAULT 1,
    memory_gb FLOAT NOT NULL DEFAULT 1.0,
    storage_gb FLOAT DEFAULT 0,
    scheduled_region VARCHAR(50) NOT NULL,
    carbon_intensity FLOAT NOT NULL,
    co2_saved_kg FLOAT DEFAULT 0.0,
    status VARCHAR(20) DEFAULT 'pending',
    priority VARCHAR(20) DEFAULT 'medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    scheduled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    deadline TIMESTAMP,
    job_metadata JSONB
);

CREATE TABLE IF NOT EXISTS carbon_intensity (
    id SERIAL PRIMARY KEY,
    region VARCHAR(50) NOT NULL,
    intensity FLOAT NOT NULL,
    source VARCHAR(50),
    units VARCHAR(20) DEFAULT 'gCO2/kWh',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    carbon_metadata JSONB
);

CREATE TABLE IF NOT EXISTS carbon_savings (
    id SERIAL PRIMARY KEY,
    job_id VARCHAR(100) NOT NULL,
    baseline_intensity FLOAT NOT NULL,
    actual_intensity FLOAT NOT NULL,
    co2_saved_kg FLOAT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id)
);

-- Insert default cloud regions
INSERT INTO cloud_regions (region_id, name, provider, country) VALUES
    ('us-east-1', 'US East (Virginia)', 'aws', 'US'),
    ('us-west-2', 'US West (Oregon)', 'aws', 'US'),
    ('eu-west-1', 'EU West (Ireland)', 'aws', 'IE'),
    ('eu-north-1', 'EU North (Sweden)', 'aws', 'SE'),
    ('ap-southeast-2', 'AP Southeast (Sydney)', 'aws', 'AU'),
    ('us-central1', 'US Central (Iowa)', 'gcp', 'US'),
    ('europe-west1', 'Europe West (Belgium)', 'gcp', 'BE'),
    ('asia-southeast1', 'Asia Southeast (Singapore)', 'gcp', 'SG'),
    ('eastus', 'East US (Virginia)', 'azure', 'US'),
    ('westeurope', 'West Europe (Netherlands)', 'azure', 'NL')
ON CONFLICT (region_id) DO NOTHING;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_jobs_job_id ON jobs(job_id);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_region ON jobs(scheduled_region);
CREATE INDEX IF NOT EXISTS idx_carbon_region ON carbon_intensity(region);
CREATE INDEX IF NOT EXISTS idx_carbon_timestamp ON carbon_intensity(timestamp);

-- Verify the tables were created
SELECT 'Tables created successfully!' as status;
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';
