// MongoDB Collection Creation Script for AI Agents
// This script creates collections for storing discovered AI agents with comprehensive metadata

// =============================================================================
// AGENTS COLLECTION
// =============================================================================

// Create the main agents collection
db.createCollection("agents", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["agent_id", "name", "type", "status", "discovered_at", "last_seen"],
      properties: {
        agent_id: {
          bsonType: "string",
          description: "Unique identifier for the agent"
        },
        name: {
          bsonType: "string",
          description: "Human-readable name of the agent"
        },
        type: {
          bsonType: "string",
          enum: ["http_api", "ml_framework", "nlp_framework", "agent_framework", "ui_framework", "web_framework", "development_environment", "ml_platform", "task_queue", "model_serving", "distributed_framework", "api_client", "cloud_provider", "cache", "search_engine", "monitoring", "message_queue"],
          description: "Type/category of the AI agent"
        },
        status: {
          bsonType: "string",
          enum: ["active", "inactive", "error", "unknown"],
          description: "Current status of the agent"
        },
        framework: {
          bsonType: "string",
          description: "AI framework used (e.g., langchain, transformers, tensorflow)"
        },
        provider: {
          bsonType: "string",
          description: "Provider of the AI service (e.g., openai, anthropic, huggingface)"
        },
        version: {
          bsonType: "string",
          description: "Version of the agent/framework"
        },
        
        // Discovery Information
        discovered_at: {
          bsonType: "date",
          description: "When the agent was first discovered"
        },
        last_seen: {
          bsonType: "date",
          description: "When the agent was last detected"
        },
        discovery_method: {
          bsonType: "string",
          enum: ["http_log", "process", "port", "environment", "file_system", "network"],
          description: "Method used to discover the agent"
        },
        discovery_confidence: {
          bsonType: "double",
          minimum: 0,
          maximum: 1,
          description: "Confidence score for the discovery (0-1)"
        },
        
        // Endpoints and Connections
        endpoints: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              url: {
                bsonType: "string",
                description: "Endpoint URL"
              },
              method: {
                bsonType: "string",
                description: "HTTP method"
              },
              status: {
                bsonType: "string",
                description: "Endpoint status"
              },
              last_checked: {
                bsonType: "date",
                description: "When endpoint was last checked"
              },
              response_time_ms: {
                bsonType: "double",
                description: "Response time in milliseconds"
              }
            }
          }
        },
        
        // Process Information
        process_info: {
          bsonType: "object",
          properties: {
            pid: {
              bsonType: "int",
              description: "Process ID"
            },
            name: {
              bsonType: "string",
              description: "Process name"
            },
            cmdline: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Command line arguments"
            },
            username: {
              bsonType: "string",
              description: "Process owner"
            },
            cpu_percent: {
              bsonType: "double",
              description: "CPU usage percentage"
            },
            memory_mb: {
              bsonType: "double",
              description: "Memory usage in MB"
            },
            create_time: {
              bsonType: "date",
              description: "Process creation time"
            }
          }
        },
        
        // Environment Variables
        environment_variables: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              name: {
                bsonType: "string",
                description: "Environment variable name"
              },
              value: {
                bsonType: "string",
                description: "Environment variable value (may be masked)"
              },
              masked: {
                bsonType: "bool",
                description: "Whether the value is masked for security"
              },
              sensitive: {
                bsonType: "bool",
                description: "Whether this is a sensitive variable (API key, etc.)"
              },
              source: {
                bsonType: "string",
                description: "Source of the environment variable"
              }
            }
          }
        },
        
        // Associated Models
        associated_models: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              model_id: {
                bsonType: "string",
                description: "Reference to model document"
              },
              model_name: {
                bsonType: "string",
                description: "Name of the model"
              },
              model_type: {
                bsonType: "string",
                description: "Type of model (llm, embedding, etc.)"
              },
              usage_type: {
                bsonType: "string",
                description: "How the model is used (primary, fallback, etc.)"
              }
            }
          }
        },
        
        // Configuration Files
        config_files: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              path: {
                bsonType: "string",
                description: "Path to configuration file"
              },
              type: {
                bsonType: "string",
                description: "Type of config file (json, yaml, env, etc.)"
              },
              size_bytes: {
                bsonType: "int",
                description: "File size in bytes"
              },
              last_modified: {
                bsonType: "date",
                description: "Last modification time"
              },
              key_configs: {
                bsonType: "array",
                items: { bsonType: "string" },
                description: "Key configuration parameters found"
              }
            }
          }
        },
        
        // Network Information
        network_info: {
          bsonType: "object",
          properties: {
            host: {
              bsonType: "string",
              description: "Host where agent is running"
            },
            ports: {
              bsonType: "array",
              items: { bsonType: "int" },
              description: "Ports the agent is listening on"
            },
            protocols: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Network protocols used"
            },
            ssl_enabled: {
              bsonType: "bool",
              description: "Whether SSL/TLS is enabled"
            }
          }
        },
        
        // Usage Statistics
        usage_stats: {
          bsonType: "object",
          properties: {
            requests_total: {
              bsonType: "long",
              description: "Total number of requests"
            },
            requests_per_hour: {
              bsonType: "double",
              description: "Average requests per hour"
            },
            avg_response_time_ms: {
              bsonType: "double",
              description: "Average response time"
            },
            error_rate: {
              bsonType: "double",
              description: "Error rate percentage"
            },
            last_activity: {
              bsonType: "date",
              description: "Last activity timestamp"
            }
          }
        },
        
        // Detection Patterns
        detection_patterns: {
          bsonType: "object",
          properties: {
            matched_patterns: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Patterns that matched for detection"
            },
            log_entries: {
              bsonType: "array",
              items: {
                bsonType: "object",
                properties: {
                  log_file: { bsonType: "string" },
                  line_number: { bsonType: "int" },
                  timestamp: { bsonType: "date" },
                  pattern_matched: { bsonType: "string" }
                }
              }
            },
            process_patterns: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Process patterns that matched"
            },
            port_patterns: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Port patterns that matched"
            }
          }
        },
        
        // Metadata
        metadata: {
          bsonType: "object",
          description: "Additional metadata and custom fields"
        },
        
        // Tags for categorization
        tags: {
          bsonType: "array",
          items: { bsonType: "string" },
          description: "Tags for categorizing the agent"
        },
        
        // Owner and Contact Information
        ownership: {
          bsonType: "object",
          properties: {
            owner: {
              bsonType: "string",
              description: "Owner of the agent"
            },
            team: {
              bsonType: "string",
              description: "Team responsible for the agent"
            },
            contact_email: {
              bsonType: "string",
              description: "Contact email for the agent"
            },
            documentation_url: {
              bsonType: "string",
              description: "URL to documentation"
            }
          }
        },
        
        // Audit Information
        created_at: {
          bsonType: "date",
          description: "When the document was created"
        },
        updated_at: {
          bsonType: "date",
          description: "When the document was last updated"
        },
        created_by: {
          bsonType: "string",
          description: "Who created the record"
        },
        updated_by: {
          bsonType: "string",
          description: "Who last updated the record"
        }
      }
    }
  }
});

// Create indexes for efficient querying
db.agents.createIndex({ "agent_id": 1 }, { unique: true });
db.agents.createIndex({ "name": 1 });
db.agents.createIndex({ "type": 1 });
db.agents.createIndex({ "status": 1 });
db.agents.createIndex({ "framework": 1 });
db.agents.createIndex({ "provider": 1 });
db.agents.createIndex({ "discovered_at": 1 });
db.agents.createIndex({ "last_seen": 1 });
db.agents.createIndex({ "discovery_method": 1 });
db.agents.createIndex({ "process_info.pid": 1 });
db.agents.createIndex({ "network_info.host": 1 });
db.agents.createIndex({ "tags": 1 });
db.agents.createIndex({ "ownership.owner": 1 });
db.agents.createIndex({ "ownership.team": 1 });

// Compound indexes for common queries
db.agents.createIndex({ "type": 1, "status": 1 });
db.agents.createIndex({ "framework": 1, "provider": 1 });
db.agents.createIndex({ "discovery_method": 1, "discovered_at": 1 });
db.agents.createIndex({ "last_seen": -1, "status": 1 });

// Text index for full-text search
db.agents.createIndex({
  "name": "text",
  "framework": "text",
  "provider": "text",
  "tags": "text",
  "metadata": "text"
});

print("✅ Agents collection created with validation and indexes");
