-- Initialize AI Agent Discovery & Catalog Database
-- This script sets up the initial database schema and configuration

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create database user (if not exists)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'aadc_user') THEN
        CREATE ROLE aadc_user WITH LOGIN PASSWORD 'aadc_password';
    END IF;
END
$$;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE ai_discovery TO aadc_user;

-- Create tables (these will be created by SQLAlchemy, but we can add custom indexes)
-- The actual table creation is handled by the application's Alembic migrations

-- Create indexes for better performance (will be added after tables are created by the app)
-- These will be created by the application, but documented here for reference

/*
-- Indexes for agents table
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agents_name ON agents USING gin (name gin_trgm_ops);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agents_type ON agents (type);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agents_framework ON agents (framework);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agents_status ON agents (status);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agents_last_seen ON agents (last_seen DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agents_created_at ON agents (created_at DESC);

-- Indexes for models table
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_models_name ON models USING gin (name gin_trgm_ops);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_models_provider ON models (provider);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_models_type ON models (type);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_models_version ON models (version);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_models_last_seen ON models (last_seen DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_models_created_at ON models (created_at DESC);

-- Composite indexes for common queries
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agents_status_framework ON agents (status, framework);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_models_provider_type ON models (provider, type);
*/

-- Create a function to automatically update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Grant execute permission to the function
GRANT EXECUTE ON FUNCTION update_updated_at_column() TO aadc_user;

-- Create a view for agent statistics
CREATE OR REPLACE VIEW agent_stats AS
SELECT 
    status,
    framework,
    type,
    COUNT(*) as count,
    MAX(last_seen) as latest_activity,
    MIN(created_at) as first_discovered
FROM agents 
GROUP BY status, framework, type;

-- Create a view for model statistics
CREATE OR REPLACE VIEW model_stats AS
SELECT 
    provider,
    type,
    COUNT(*) as count,
    AVG(size) as avg_size,
    SUM(size) as total_size,
    MAX(last_seen) as latest_activity,
    MIN(created_at) as first_discovered
FROM models 
GROUP BY provider, type;

-- Grant permissions on views
GRANT SELECT ON agent_stats TO aadc_user;
GRANT SELECT ON model_stats TO aadc_user;

-- Create a function to clean up old records (optional)
CREATE OR REPLACE FUNCTION cleanup_old_records(days_old INTEGER DEFAULT 90)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    -- Delete old inactive agents
    DELETE FROM agents 
    WHERE status = 'inactive' 
    AND last_seen < CURRENT_TIMESTAMP - INTERVAL '1 day' * days_old;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    -- Delete old models with no recent activity
    DELETE FROM models 
    WHERE last_seen < CURRENT_TIMESTAMP - INTERVAL '1 day' * days_old;
    
    GET DIAGNOSTICS deleted_count = deleted_count + ROW_COUNT;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Grant execute permission to the cleanup function
GRANT EXECUTE ON FUNCTION cleanup_old_records(INTEGER) TO aadc_user;

-- Insert initial configuration data
INSERT INTO configuration (key, value, description) VALUES 
('scanner_interval', '300', 'Default scanner interval in seconds'),
('max_scan_results', '1000', 'Maximum number of results per scan'),
('cleanup_interval', '86400', 'Cleanup interval in seconds'),
('retention_days', '90', 'Data retention period in days')
ON CONFLICT (key) DO NOTHING;

-- Create a table for storing configuration
CREATE TABLE IF NOT EXISTS configuration (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    key VARCHAR(255) UNIQUE NOT NULL,
    value TEXT NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create trigger for configuration table
CREATE TRIGGER update_configuration_updated_at 
    BEFORE UPDATE ON configuration 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Grant permissions
GRANT ALL PRIVILEGES ON configuration TO aadc_user;
GRANT USAGE, SELECT ON SEQUENCE configuration_id_seq TO aadc_user;
