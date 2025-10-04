// MongoDB Database Setup Script for AI Agent Discovery & Catalog
// This script sets up the complete database schema with collections and indexes

// =============================================================================
// DATABASE SETUP
// =============================================================================

// Switch to the AI discovery database
db = db.getSiblingDB('ai_agent_discovery');

print("🚀 Setting up AI Agent Discovery & Catalog Database...");
print("Database: " + db.getName());

// =============================================================================
// OPTIONAL: DROP AND RE-CREATE (DANGER: DATA LOSS)
// =============================================================================

// Set to true to drop existing collections/views before re-creating
const DROP_AND_RECREATE = false;

if (DROP_AND_RECREATE) {
  print("\n⚠️  DROP_AND_RECREATE is ENABLED - existing data will be removed");

  const collectionsToDrop = [
    'agents',
    'models',
    'discovery_sessions',
    'detection_patterns',
    'scan_execution_logs',
    'system_config',
    'audit_log',
    'workers',
    'monitoring',
    'monitoring_data'
  ];

  const existing = db.getCollectionNames();
  collectionsToDrop.forEach(function(c) {
    if (existing.includes(c)) {
      try { db[c].drop(); print("Dropped collection: " + c); } catch (e) { print("Drop failed for " + c + ": " + e); }
    }
  });

  // Drop views if they exist
  const viewsToDrop = ['active_agents', 'recent_discoveries', 'model_usage_stats'];
  viewsToDrop.forEach(function(v) {
    try { if (db.getCollectionNames().includes(v)) { db[v].drop(); print("Dropped view: " + v); } } catch (e) {}
  });
}

// =============================================================================
// CREATE COLLECTIONS
// =============================================================================

// Load and execute collection creation scripts
print("\n📋 Creating collections...");

// Execute collection creation scripts if available (safe no-op if missing)
try { load('collections/agents_collection.js'); } catch (e) { print('Skipping agents_collection.js: ' + e); }
try { load('collections/models_collection.js'); } catch (e) { print('Skipping models_collection.js: ' + e); }
try { load('collections/discovery_sessions_collection.js'); } catch (e) { print('Skipping discovery_sessions_collection.js: ' + e); }
try { load('collections/detection_patterns_collection.js'); } catch (e) { print('Skipping detection_patterns_collection.js: ' + e); }
try { load('collections/scan_execution_logs_collection.js'); } catch (e) { print('Skipping scan_execution_logs_collection.js: ' + e); }

// =============================================================================
// APPLY EXPORTED SCHEMA AND SYSTEM CONFIG (if exports present)
// =============================================================================

// Toggle applying the latest exported schema/indexes + system_config import
const APPLY_EXPORTED_SCHEMA = true;

if (APPLY_EXPORTED_SCHEMA) {
  print("\n🔄 Applying exported schema/indexes and importing system_config (if available)...");

  function _getLatestExportDir() {
    try {
      // List directories under mongodb/exports and pick the latest by name
      const base = 'mongodb/exports';
      const entries = ls(base) || [];
      const dirs = entries.filter(function (p) {
        // mongosh ls returns strings; keep timestamp-like names
        return /\d{8}-\d{6}$/.test(String(p));
      }).sort();
      if (!dirs.length) return null;
      return base + '/' + dirs[dirs.length - 1];
    } catch (e) {
      print('⚠️  Failed to list exports: ' + e);
      return null;
    }
  }

  function _safeJsonRead(path) {
    try {
      const content = cat(path);
      if (!content) return null;
      return JSON.parse(content);
    } catch (e) {
      print('⚠️  Failed to read JSON ' + path + ': ' + e);
      return null;
    }
  }

  const latestDir = _getLatestExportDir();
  if (latestDir) {
    const schemaPath = latestDir + '/schema_indexes.json';
    const syscfgPath = latestDir + '/system_config.json';

    // 1) Apply validators and indexes
    const schemaJson = _safeJsonRead(schemaPath);
    if (schemaJson && typeof schemaJson === 'object') {
      Object.keys(schemaJson).forEach(function (collName) {
        const def = schemaJson[collName] || {};
        const validator = def.validator || {};
        const idxs = def.indexes || [];

        // Ensure collection exists or update validator
        const exists = db.getCollectionNames().includes(collName);
        try {
          if (!exists) {
            if (validator && Object.keys(validator).length > 0) {
              db.createCollection(collName, { validator: validator });
            } else {
              db.createCollection(collName);
            }
            print('✅ Created collection: ' + collName);
          } else if (validator && Object.keys(validator).length > 0) {
            try {
              db.runCommand({
                collMod: collName,
                validator: validator,
                validationLevel: 'moderate',
                validationAction: 'error'
              });
              print('🔧 Updated validator for: ' + collName);
            } catch (e) {
              print('⚠️  collMod failed for ' + collName + ': ' + e);
            }
          }
        } catch (e) {
          print('⚠️  createCollection failed for ' + collName + ': ' + e);
        }

        // Ensure indexes
        idxs.forEach(function (idx) {
          try {
            if (!idx || idx.name === '_id_') return;
            const key = idx.key || {};
            const opts = Object.assign({}, idx);
            delete opts.v; delete opts.key; delete opts.ns;
            db[collName].createIndex(key, opts);
          } catch (e) {
            print('⚠️  createIndex failed for ' + collName + ': ' + e);
          }
        });
      });
    } else {
      print('ℹ️  No schema_indexes.json found or invalid JSON. Skipping schema apply.');
    }

    // 2) Import system_config data (upsert by config_key)
    const sysDocs = _safeJsonRead(syscfgPath);
    if (sysDocs) {
      const arr = Array.isArray(sysDocs) ? sysDocs : [sysDocs];
      arr.forEach(function (doc) {
        try {
          if (!doc || typeof doc !== 'object') return;
          // Prefer upsert by config_key
          if (doc.config_key !== undefined && doc.config_key !== null) {
            const body = Object.assign({}, doc);
            // Normalize ObjectId placeholder from Extended JSON
            if (body._id && body._id.$oid) { body._id = ObjectId(body._id.$oid); }
            delete body._id; // avoid _id conflicts when matching by config_key
            body.updated_at = new Date();
            db.system_config.updateOne({ config_key: doc.config_key }, { $set: body }, { upsert: true });
            return;
          }
          // Else try replace by _id
          if (doc._id && doc._id.$oid) { doc._id = ObjectId(doc._id.$oid); }
          if (doc._id) {
            db.system_config.replaceOne({ _id: doc._id }, doc, { upsert: true });
            return;
          }
          // Fallback insert
          db.system_config.insertOne(doc);
        } catch (e) {
          print('⚠️  system_config upsert failed: ' + e);
        }
      });
      print('✅ system_config import completed');
    } else {
      print('ℹ️  No system_config.json found. Skipping system_config import.');
    }
  } else {
    print('ℹ️  No exports directory found. Skipping exported schema apply.');
  }
}

// =============================================================================
// CREATE ADDITIONAL UTILITY COLLECTIONS
// =============================================================================

// Configuration collection for storing system configuration
db.createCollection("system_config", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["config_key", "config_value", "updated_at"],
      properties: {
        config_key: {
          bsonType: "string",
          description: "Configuration key"
        },
        config_value: {
          description: "Configuration value (can be any type)"
        },
        description: {
          bsonType: "string",
          description: "Description of the configuration"
        },
        category: {
          bsonType: "string",
          description: "Configuration category"
        },
        updated_at: {
          bsonType: "date",
          description: "When configuration was last updated"
        },
        updated_by: {
          bsonType: "string",
          description: "Who updated the configuration"
        }
      }
    }
  }
});

db.system_config.createIndex({ "config_key": 1 }, { unique: true });
db.system_config.createIndex({ "category": 1 });

print("✅ System config collection created");

// =============================================================================
// DISCOVERY_SESSIONS VALIDATOR (allow current writer payload)
// =============================================================================

try {
  print("\nUpdating discovery_sessions validator (enum + types)...");
  const collModResult = db.runCommand({
    collMod: "discovery_sessions",
    validator: {
      $jsonSchema: {
        bsonType: "object",
        properties: {
          config: {
            bsonType: "object",
            properties: {
              scanner_types: {
                bsonType: "array",
                // Allow any string to avoid validation errors from dynamic scanner types
                items: { bsonType: ["string"] }
              }
            }
          },
          trigger: {
            bsonType: "object",
            properties: {
              type: { enum: ["manual","scheduled","api","event","celery_task"] }
            }
          },
          performance: {
            bsonType: "object",
            properties: {
              total_duration_seconds: { bsonType: ["double","int","long"] }
            }
          }
        }
      }
    },
    validationLevel: "moderate",
    validationAction: "error"
  });
  printjson(collModResult);
} catch (e) { print("⚠️  discovery_sessions collMod failed:", e); }

// =============================================================================
// WORKERS COLLECTION (ensure collection and indexes)
// =============================================================================

if (!db.getCollectionNames().includes('workers')) {
  db.createCollection('workers', {
    validator: {
      $jsonSchema: {
        bsonType: 'object',
        required: ['worker_id', 'name', 'status', 'created_at'],
        properties: {
          worker_id: { bsonType: 'string' },
          name: { bsonType: 'string' },
          hostname: { bsonType: 'string' },
          status: { bsonType: 'string', enum: ['online', 'offline', 'idle', 'busy', 'unknown'] },
          last_seen: { bsonType: 'date' },
          created_at: { bsonType: 'date' },
          updated_at: { bsonType: 'date' },
          active_tasks: { bsonType: 'int' },
          total_tasks: { bsonType: 'int' }
        }
      }
    }
  });
}

try { db.workers.createIndex({ hostname: 1 }, { unique: true, name: 'hostname_1' }); } catch (e) {}
try { db.workers.createIndex({ status: 1, last_seen: -1 }, { name: 'status_last_seen' }); } catch (e) {}
try { db.workers.createIndex({ last_seen: -1 }, { name: 'last_seen_desc' }); } catch (e) {}
try { db.workers.createIndex({ created_at: -1 }, { name: 'created_at_desc' }); } catch (e) {}
try { db.workers.createIndex({ name: 1, hostname: 1 }, { unique: true, name: 'name_hostname' }); } catch (e) {}
try { db.workers.createIndex({ status: 1 }, { name: 'status_1' }); } catch (e) {}
try { db.workers.createIndex({ active_tasks: -1 }, { name: 'active_tasks_desc' }); } catch (e) {}
try { db.workers.createIndex({ total_tasks: -1 }, { name: 'total_tasks_desc' }); } catch (e) {}

// =============================================================================
// MONITORING COLLECTIONS (ensure both legacy monitoring_data and current monitoring)
// =============================================================================

(function ensureMonitoringCollections() {
  const cols = db.getCollectionNames();
  // Ensure modern collection name
  if (!cols.includes('monitoring')) {
    db.createCollection('monitoring');
  }
  // Ensure legacy collection name (if some parts of the app expect it)
  if (!cols.includes('monitoring_data')) {
    db.createCollection('monitoring_data');
  }
  // Indexes for monitoring (modern)
  try { db.monitoring.createIndex({ session_id: 1 }); } catch (e) {}
  try { db.monitoring.createIndex({ timestamp: -1 }); } catch (e) {}
  try { db.monitoring.createIndex({ data_source: 1 }); } catch (e) {}
  try { db.monitoring.createIndex({ update_type: 1 }); } catch (e) {}
  try { db.monitoring.createIndex({ created_at: -1 }); } catch (e) {}
  // Indexes for monitoring_data (legacy)
  try { db.monitoring_data.createIndex({ session_id: 1 }); } catch (e) {}
  try { db.monitoring_data.createIndex({ timestamp: -1 }); } catch (e) {}
  try { db.monitoring_data.createIndex({ data_source: 1 }); } catch (e) {}
  try { db.monitoring_data.createIndex({ update_type: 1 }); } catch (e) {}
  try { db.monitoring_data.createIndex({ created_at: -1 }); } catch (e) {}
})();

// =============================================================================
// ENSURE ADDITIONAL INDEXES ON AGENTS/MODELS (unique compound + performance)
// =============================================================================

try { db.agents.createIndex({ name: 1, server_ip: 1, port: 1 }, { unique: true, name: 'unique_agent_name_server_port' }); } catch (e) {}
try { db.models.createIndex({ name: 1, server_ip: 1, port: 1 }, { unique: true, name: 'unique_model_name_server_port' }); } catch (e) {}

try { db.agents.createIndex({ provider: 1 }); } catch (e) {}
try { db.agents.createIndex({ discovery_method: 1 }); } catch (e) {}
try { db.agents.createIndex({ discovered_at: 1 }); } catch (e) {}
try { db.agents.createIndex({ 'network_info.host': 1 }); } catch (e) {}
try { db.agents.createIndex({ tags: 1 }); } catch (e) {}
try { db.agents.createIndex({ 'ownership.owner': 1 }); } catch (e) {}
try { db.agents.createIndex({ 'ownership.team': 1 }); } catch (e) {}
try { db.agents.createIndex({ type: 1, status: 1 }); } catch (e) {}
try { db.agents.createIndex({ framework: 1, provider: 1 }); } catch (e) {}
try { db.agents.createIndex({ discovery_method: 1, discovered_at: 1 }); } catch (e) {}
try { db.agents.createIndex({ last_seen: -1, status: 1 }); } catch (e) {}
try { db.agents.createIndex({ name: 'text', framework: 'text', provider: 'text', tags: 'text', metadata: 'text' }, { name: 'agents_text' }); } catch (e) {}

try { db.models.createIndex({ type: 1 }); } catch (e) {}
try { db.models.createIndex({ provider: 1 }); } catch (e) {}
try { db.models.createIndex({ status: 1 }); } catch (e) {}
try { db.models.createIndex({ discovered_at: 1 }); } catch (e) {}
try { db.models.createIndex({ last_seen: 1 }); } catch (e) {}
try { db.models.createIndex({ discovery_method: 1 }); } catch (e) {}
try { db.models.createIndex({ 'specifications.size_mb': 1 }); } catch (e) {}
try { db.models.createIndex({ 'specifications.parameters': 1 }); } catch (e) {}
try { db.models.createIndex({ tags: 1 }); } catch (e) {}
try { db.models.createIndex({ 'ownership.owner': 1 }); } catch (e) {}
try { db.models.createIndex({ 'ownership.team': 1 }); } catch (e) {}
try { db.models.createIndex({ 'capabilities.tasks': 1 }); } catch (e) {}
try { db.models.createIndex({ 'cost_info.pricing_model': 1 }); } catch (e) {}
try { db.models.createIndex({ type: 1, provider: 1 }); } catch (e) {}
try { db.models.createIndex({ provider: 1, status: 1 }); } catch (e) {}
try { db.models.createIndex({ discovery_method: 1, discovered_at: 1 }); } catch (e) {}
try { db.models.createIndex({ last_seen: -1, status: 1 }); } catch (e) {}
try { db.models.createIndex({ 'usage_stats.last_activity': -1 }); } catch (e) {}
try { db.models.createIndex({ name: 'text', provider: 'text', type: 'text', tags: 'text', 'capabilities.tasks': 'text', metadata: 'text' }, { name: 'models_text' }); } catch (e) {}

// Audit log collection for tracking all changes
db.createCollection("audit_log", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["action", "collection", "timestamp", "user"],
      properties: {
        action: {
          bsonType: "string",
          enum: ["create", "update", "delete", "read"],
          description: "Action performed"
        },
        collection: {
          bsonType: "string",
          description: "Collection name"
        },
        document_id: {
          bsonType: "string",
          description: "Document ID affected"
        },
        user: {
          bsonType: "string",
          description: "User who performed the action"
        },
        timestamp: {
          bsonType: "date",
          description: "When the action occurred"
        },
        changes: {
          bsonType: "object",
          description: "Details of changes made"
        },
        ip_address: {
          bsonType: "string",
          description: "IP address of the user"
        },
        user_agent: {
          bsonType: "string",
          description: "User agent string"
        }
      }
    }
  }
});

db.audit_log.createIndex({ "timestamp": -1 });
db.audit_log.createIndex({ "action": 1, "timestamp": -1 });
db.audit_log.createIndex({ "collection": 1, "timestamp": -1 });
db.audit_log.createIndex({ "user": 1, "timestamp": -1 });
db.audit_log.createIndex({ "document_id": 1, "timestamp": -1 });

print("✅ Audit log collection created");

// =============================================================================
// INSERT INITIAL DATA
// =============================================================================

print("\n📊 Inserting initial data...");

// Insert default system configuration
db.system_config.insertMany([
  {
    config_key: "scanner.interval",
    config_value: 300,
    description: "Default scanner interval in seconds",
    category: "scanner",
    updated_at: new Date(),
    updated_by: "system"
  },
  {
    config_key: "scanner.timeout",
    config_value: 30,
    description: "Default scanner timeout in seconds",
    category: "scanner",
    updated_at: new Date(),
    updated_by: "system"
  },
  {
    config_key: "discovery.max_concurrent_scans",
    config_value: 5,
    description: "Maximum number of concurrent discovery scans",
    category: "discovery",
    updated_at: new Date(),
    updated_by: "system"
  },
  {
    config_key: "retention.days",
    config_value: 90,
    description: "Number of days to retain discovery data",
    category: "retention",
    updated_at: new Date(),
    updated_by: "system"
  }
]);

print("✅ Default system configuration inserted");

// Insert sample detection patterns
db.detection_patterns.insertMany([
  {
    pattern_id: "openai_chat_completions",
    name: "OpenAI Chat Completions API",
    type: "regex",
    pattern: "/v1/chat/completions",
    category: "http_log",
    active: true,
    details: {
      description: "Detects OpenAI Chat Completions API calls",
      confidence_score: 0.95,
      priority: 9,
      case_sensitive: false,
      multiline: false
    },
    targets: {
      agent_types: ["http_api"],
      frameworks: ["openai"],
      providers: ["openai"],
      model_types: ["llm"]
    },
    extraction_rules: {
      agent_name: {
        extract: true,
        group: 1,
        transform: "openai_chat_{timestamp}"
      }
    },
    usage_stats: {
      matches_total: 0,
      matches_last_24h: 0,
      false_positives: 0,
      last_matched: null,
      effectiveness_score: 0.95
    },
    dependencies: [],
    tags: ["openai", "chat", "api", "llm"],
    ownership: {
      created_by: "system",
      maintained_by: "system",
      contact_email: "admin@example.com",
      documentation_url: "https://platform.openai.com/docs/api-reference/chat"
    },
    version_info: {
      version: "1.0.0",
      created_version: "1.0.0",
      last_updated_version: "1.0.0",
      changelog: [
        {
          version: "1.0.0",
          date: new Date(),
          changes: "Initial pattern creation",
          author: "system"
        }
      ]
    },
    testing: {
      test_cases: [
        {
          input: "POST /v1/chat/completions HTTP/1.1",
          expected_match: true,
          expected_extractions: {
            agent_name: "openai_chat_2024-12-01T12:00:00Z"
          }
        }
      ],
      last_tested: new Date(),
      test_results: {
        passed: 1,
        failed: 0,
        total: 1
      }
    },
    metadata: {
      source: "openai_documentation",
      verified: true
    },
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    pattern_id: "langchain_process",
    name: "LangChain Process Detection",
    type: "string",
    pattern: "langchain",
    category: "process",
    active: true,
    details: {
      description: "Detects LangChain framework processes",
      confidence_score: 0.85,
      priority: 8,
      case_sensitive: false,
      multiline: false
    },
    targets: {
      agent_types: ["agent_framework"],
      frameworks: ["langchain"],
      providers: ["langchain"],
      model_types: ["llm", "embedding"]
    },
    extraction_rules: {
      agent_name: {
        extract: true,
        group: 1,
        transform: "langchain_{pid}"
      }
    },
    usage_stats: {
      matches_total: 0,
      matches_last_24h: 0,
      false_positives: 0,
      last_matched: null,
      effectiveness_score: 0.85
    },
    dependencies: [],
    tags: ["langchain", "framework", "agent", "python"],
    ownership: {
      created_by: "system",
      maintained_by: "system",
      contact_email: "admin@example.com",
      documentation_url: "https://python.langchain.com/"
    },
    version_info: {
      version: "1.0.0",
      created_version: "1.0.0",
      last_updated_version: "1.0.0",
      changelog: [
        {
          version: "1.0.0",
          date: new Date(),
          changes: "Initial pattern creation",
          author: "system"
        }
      ]
    },
    testing: {
      test_cases: [
        {
          input: "python -m langchain.agents",
          expected_match: true,
          expected_extractions: {
            agent_name: "langchain_12345"
          }
        }
      ],
      last_tested: new Date(),
      test_results: {
        passed: 1,
        failed: 0,
        total: 1
      }
    },
    metadata: {
      source: "langchain_documentation",
      verified: true
    },
    created_at: new Date(),
    updated_at: new Date()
  }
]);

print("✅ Sample detection patterns inserted");

// =============================================================================
// CREATE VIEWS FOR COMMON QUERIES
// =============================================================================

print("\n👁️ Creating database views...");

// Active agents view
db.createView("active_agents", "agents", [
  { $match: { status: "active" } },
  { $sort: { last_seen: -1 } },
  {
    $project: {
      agent_id: 1,
      name: 1,
      type: 1,
      framework: 1,
      provider: 1,
      last_seen: 1,
      endpoints: { $size: "$endpoints" },
      associated_models: { $size: "$associated_models" }
    }
  }
]);

// Recent discoveries view
db.createView("recent_discoveries", "agents", [
  {
    $match: {
      discovered_at: {
        $gte: new Date(Date.now() - 24 * 60 * 60 * 1000) // Last 24 hours
      }
    }
  },
  { $sort: { discovered_at: -1 } },
  {
    $project: {
      agent_id: 1,
      name: 1,
      type: 1,
      discovery_method: 1,
      discovered_at: 1,
      discovery_confidence: 1
    }
  }
]);

// Model usage statistics view
db.createView("model_usage_stats", "models", [
  { $match: { status: "active" } },
  {
    $group: {
      _id: "$provider",
      total_models: { $sum: 1 },
      avg_size_mb: { $avg: "$specifications.size_mb" },
      total_requests: { $sum: "$usage_stats.requests_total" },
      avg_response_time: { $avg: "$usage_stats.avg_response_time_ms" }
    }
  },
  { $sort: { total_requests: -1 } }
]);

print("✅ Database views created");

// =============================================================================
// VERIFY SETUP
// =============================================================================

print("\n🔍 Verifying database setup...");

// List all collections
const collections = db.listCollectionNames();
print("Collections created:", collections);

// Verify indexes
print("\nIndexes created:");
collections.forEach(collectionName => {
  const indexes = db[collectionName].getIndexes();
  print(`${collectionName}: ${indexes.length} indexes`);
});

// Test queries
print("\nTesting queries...");

// Count documents in each collection
const counts = {};
collections.forEach(collectionName => {
  counts[collectionName] = db[collectionName].countDocuments();
});
print("Document counts:", counts);

// Test views
const activeAgentsCount = db.active_agents.countDocuments();
const recentDiscoveriesCount = db.recent_discoveries.countDocuments();
print(`Active agents view: ${activeAgentsCount} documents`);
print(`Recent discoveries view: ${recentDiscoveriesCount} documents`);

// Scan execution logs collection already created above

print("\n🎉 Database setup completed successfully!");
print("\n📚 Collections available:");
print("- agents: Store discovered AI agents with comprehensive metadata");
print("- models: Store discovered AI models with specifications and usage stats");
print("- discovery_sessions: Track discovery scan sessions and results");
print("- detection_patterns: Manage AI detection patterns and rules");
print("- system_config: Store system configuration settings");
print("- audit_log: Track all database changes and user actions");
print("- scan_execution_logs: Store detailed scan execution steps and results");

print("\n🔧 Next steps:");
print("1. Connect your application to MongoDB using connection string");
print("2. Use the collections to store discovered agents and models");
print("3. Query using the created indexes for optimal performance");
print("4. Monitor using the audit log for security and compliance");

print("\n💡 Example connection string:");
print("mongodb://localhost:27017/ai_agent_discovery");
