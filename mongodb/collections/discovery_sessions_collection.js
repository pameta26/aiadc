// MongoDB Collection Creation Script for Discovery Sessions
// This script creates collections for tracking discovery sessions and results

// =============================================================================
// DISCOVERY SESSIONS COLLECTION
// =============================================================================

// Create the discovery sessions collection
db.createCollection("discovery_sessions", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["session_id", "started_at", "status"],
      properties: {
        session_id: {
          bsonType: "string",
          description: "Unique identifier for the discovery session"
        },
        started_at: {
          bsonType: "date",
          description: "When the discovery session started"
        },
        completed_at: {
          bsonType: "date",
          description: "When the discovery session completed"
        },
        status: {
          bsonType: "string",
          enum: ["running", "completed", "failed", "cancelled"],
          description: "Status of the discovery session"
        },
        
        // Session Configuration
        config: {
          bsonType: "object",
          properties: {
            scanner_types: {
              bsonType: "array",
              items: { 
                bsonType: "string",
                enum: ["http_log", "process", "port", "environment", "file_system", "network"]
              },
              description: "Types of scanners to run"
            },
            target_hosts: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Target hosts to scan"
            },
            scan_depth: {
              bsonType: "string",
              enum: ["shallow", "medium", "deep"],
              description: "Depth of scanning"
            },
            parallel_scans: {
              bsonType: "bool",
              description: "Whether to run scans in parallel"
            },
            timeout_seconds: {
              bsonType: "int",
              description: "Timeout for the entire session"
            }
          }
        },
        
        // Scanner Results
        scanner_results: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              scanner_type: {
                bsonType: "string",
                enum: ["http_log", "process", "port", "environment", "file_system", "network"]
              },
              started_at: {
                bsonType: "date"
              },
              completed_at: {
                bsonType: "date"
              },
              status: {
                bsonType: "string",
                enum: ["running", "completed", "failed", "skipped"]
              },
              items_found: {
                bsonType: "int",
                description: "Number of items discovered"
              },
              errors: {
                bsonType: "array",
                items: { bsonType: "string" }
              },
              warnings: {
                bsonType: "array",
                items: { bsonType: "string" }
              }
            }
          }
        },
        
        // Discovery Results
        results: {
          bsonType: "object",
          properties: {
            agents_found: {
              bsonType: "int",
              description: "Number of agents discovered"
            },
            models_found: {
              bsonType: "int",
              description: "Number of models discovered"
            },
            new_agents: {
              bsonType: "int",
              description: "Number of new agents (not previously known)"
            },
            new_models: {
              bsonType: "int",
              description: "Number of new models (not previously known)"
            },
            updated_agents: {
              bsonType: "int",
              description: "Number of existing agents that were updated"
            },
            updated_models: {
              bsonType: "int",
              description: "Number of existing models that were updated"
            }
          }
        },
        
        // Performance Metrics
        performance: {
          bsonType: "object",
          properties: {
            total_duration_seconds: {
              bsonType: "double",
              description: "Total session duration"
            },
            scanner_durations: {
              bsonType: "object",
              description: "Duration for each scanner type"
            },
            cpu_usage_percent: {
              bsonType: "double",
              description: "Average CPU usage during scan"
            },
            memory_usage_mb: {
              bsonType: "double",
              description: "Peak memory usage during scan"
            },
            network_requests: {
              bsonType: "int",
              description: "Number of network requests made"
            },
            files_scanned: {
              bsonType: "int",
              description: "Number of files scanned"
            },
            processes_checked: {
              bsonType: "int",
              description: "Number of processes checked"
            },
            ports_scanned: {
              bsonType: "int",
              description: "Number of ports scanned"
            }
          }
        },
        
        // Error and Warning Information
        errors: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              timestamp: { bsonType: "date" },
              scanner_type: { bsonType: "string" },
              error_type: { bsonType: "string" },
              message: { bsonType: "string" },
              details: { bsonType: "object" }
            }
          }
        },
        warnings: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              timestamp: { bsonType: "date" },
              scanner_type: { bsonType: "string" },
              warning_type: { bsonType: "string" },
              message: { bsonType: "string" },
              details: { bsonType: "object" }
            }
          }
        },
        
        // Trigger Information
        trigger: {
          bsonType: "object",
          properties: {
            type: {
              bsonType: "string",
              enum: ["manual", "scheduled", "api", "event"],
              description: "How the session was triggered"
            },
            triggered_by: {
              bsonType: "string",
              description: "Who or what triggered the session"
            },
            trigger_data: {
              bsonType: "object",
              description: "Additional trigger information"
            }
          }
        },
        
        // Metadata
        metadata: {
          bsonType: "object",
          description: "Additional metadata for the session"
        },
        
        // Audit Information
        created_at: {
          bsonType: "date",
          description: "When the session record was created"
        },
        updated_at: {
          bsonType: "date",
          description: "When the session record was last updated"
        }
      }
    }
  }
});

// Create indexes for efficient querying
db.discovery_sessions.createIndex({ "session_id": 1 }, { unique: true });
db.discovery_sessions.createIndex({ "started_at": -1 });
db.discovery_sessions.createIndex({ "status": 1 });
db.discovery_sessions.createIndex({ "trigger.type": 1 });
db.discovery_sessions.createIndex({ "trigger.triggered_by": 1 });

// Compound indexes for common queries
db.discovery_sessions.createIndex({ "status": 1, "started_at": -1 });
db.discovery_sessions.createIndex({ "trigger.type": 1, "started_at": -1 });
db.discovery_sessions.createIndex({ "completed_at": -1 });

print("✅ Discovery sessions collection created with validation and indexes");
