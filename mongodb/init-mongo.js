// MongoDB initialization script for AI Agent Discovery
// This script runs when the MongoDB container starts for the first time

// Switch to the application database
db = db.getSiblingDB('ai_agent_discovery');

// Create application user
db.createUser({
  user: 'aadc_user',
  pwd: 'aadc_password',
  roles: [
    {
      role: 'readWrite',
      db: 'ai_agent_discovery'
    }
  ]
});

// Create collections with validation
db.createCollection('agents', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['agent_id', 'name', 'type', 'status'],
      properties: {
        agent_id: { bsonType: 'string' },
        name: { bsonType: 'string' },
        type: { bsonType: 'string' },
        status: { bsonType: 'string', enum: ['active', 'inactive', 'error'] },
        created_at: { bsonType: 'date' },
        updated_at: { bsonType: 'date' }
      }
    }
  }
});

db.createCollection('models', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['model_id', 'name', 'type', 'status'],
      properties: {
        model_id: { bsonType: 'string' },
        name: { bsonType: 'string' },
        type: { bsonType: 'string' },
        status: { bsonType: 'string', enum: ['active', 'inactive', 'error'] },
        created_at: { bsonType: 'date' },
        updated_at: { bsonType: 'date' }
      }
    }
  }
});

db.createCollection('discovery_sessions', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['session_id', 'status', 'started_at'],
      properties: {
        session_id: { bsonType: 'string' },
        status: { bsonType: 'string', enum: ['running', 'completed', 'failed'] },
        started_at: { bsonType: 'date' },
        completed_at: { bsonType: 'date' }
      }
    }
  }
});

db.createCollection('detection_patterns');
db.createCollection('system_config');
db.createCollection('audit_log');
db.createCollection('scan_execution_logs');
db.createCollection('monitoring');

// Create indexes for better performance
db.agents.createIndex({ 'agent_id': 1 }, { unique: true });
db.agents.createIndex({ 'status': 1 });
db.agents.createIndex({ 'created_at': -1 });
db.agents.createIndex({ 'type': 1 });
db.agents.createIndex({ 'framework': 1 });

db.models.createIndex({ 'model_id': 1 }, { unique: true });
db.models.createIndex({ 'status': 1 });
db.models.createIndex({ 'created_at': -1 });
db.models.createIndex({ 'type': 1 });
db.models.createIndex({ 'provider': 1 });

db.discovery_sessions.createIndex({ 'session_id': 1 }, { unique: true });
db.discovery_sessions.createIndex({ 'status': 1 });
db.discovery_sessions.createIndex({ 'started_at': -1 });
db.discovery_sessions.createIndex({ 'completed_at': -1 });

db.scan_execution_logs.createIndex({ 'session_id': 1 });
db.scan_execution_logs.createIndex({ 'timestamp': -1 });
db.scan_execution_logs.createIndex({ 'scanner_type': 1 });
db.scan_execution_logs.createIndex({ 'status': 1 });

db.system_config.createIndex({ 'config_key': 1 }, { unique: true });

// Insert initial system configuration
db.system_config.insertOne({
  config_key: 'system_info',
  config_value: {
    version: '1.0.0',
    initialized_at: new Date(),
    database_version: '7.0',
    features: ['agent_discovery', 'model_discovery', 'monitoring']
  },
  created_at: new Date(),
  updated_at: new Date()
});

print('MongoDB initialization completed successfully');
