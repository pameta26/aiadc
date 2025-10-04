// MongoDB Collection Creation Script for AI Models
// This script creates collections for storing discovered AI models with comprehensive metadata

// =============================================================================
// MODELS COLLECTION
// =============================================================================

// Create the main models collection
db.createCollection("models", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["model_id", "name", "type", "provider", "discovered_at", "last_seen"],
      properties: {
        model_id: {
          bsonType: "string",
          description: "Unique identifier for the model"
        },
        name: {
          bsonType: "string",
          description: "Name of the model"
        },
        type: {
          bsonType: "string",
          enum: ["llm", "embedding", "classification", "generation", "api_model", "local_model", "served_model", "configured_model", "fine_tuned", "custom"],
          description: "Type of AI model"
        },
        provider: {
          bsonType: "string",
          enum: ["openai", "anthropic", "huggingface", "azure_openai", "google_ai", "aws", "tensorflow", "pytorch", "cohere", "replicate", "together", "aleph_alpha", "custom", "unknown"],
          description: "Provider of the model"
        },
        version: {
          bsonType: "string",
          description: "Model version"
        },
        status: {
          bsonType: "string",
          enum: ["active", "inactive", "error", "unknown"],
          description: "Current status of the model"
        },
        
        // Model Specifications
        specifications: {
          bsonType: "object",
          properties: {
            size_mb: {
              bsonType: "double",
              description: "Model size in MB"
            },
            parameters: {
              bsonType: "long",
              description: "Number of parameters"
            },
            context_length: {
              bsonType: "int",
              description: "Context window length"
            },
            input_format: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Supported input formats"
            },
            output_format: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Supported output formats"
            },
            max_tokens: {
              bsonType: "int",
              description: "Maximum tokens per request"
            },
            temperature_range: {
              bsonType: "object",
              properties: {
                min: { bsonType: "double" },
                max: { bsonType: "double" },
                default: { bsonType: "double" }
              }
            }
          }
        },
        
        // Discovery Information
        discovered_at: {
          bsonType: "date",
          description: "When the model was first discovered"
        },
        last_seen: {
          bsonType: "date",
          description: "When the model was last detected"
        },
        discovery_method: {
          bsonType: "string",
          enum: ["http_log", "process", "port", "environment", "file_system", "network", "api_call"],
          description: "Method used to discover the model"
        },
        discovery_confidence: {
          bsonType: "double",
          minimum: 0,
          maximum: 1,
          description: "Confidence score for the discovery (0-1)"
        },
        
        // Endpoints and Access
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
              auth_type: {
                bsonType: "string",
                description: "Authentication type (api_key, oauth, none)"
              },
              rate_limit: {
                bsonType: "object",
                properties: {
                  requests_per_minute: { bsonType: "int" },
                  requests_per_hour: { bsonType: "int" },
                  tokens_per_minute: { bsonType: "int" }
                }
              },
              status: {
                bsonType: "string",
                description: "Endpoint status"
              },
              last_checked: {
                bsonType: "date",
                description: "When endpoint was last checked"
              }
            }
          }
        },
        
        // API Configuration
        api_config: {
          bsonType: "object",
          properties: {
            base_url: {
              bsonType: "string",
              description: "Base API URL"
            },
            api_version: {
              bsonType: "string",
              description: "API version"
            },
            authentication: {
              bsonType: "object",
              properties: {
                type: {
                  bsonType: "string",
                  enum: ["api_key", "oauth", "bearer", "basic", "none"]
                },
                header_name: {
                  bsonType: "string",
                  description: "Header name for authentication"
                },
                env_var_name: {
                  bsonType: "string",
                  description: "Environment variable name for API key"
                }
              }
            },
            request_format: {
              bsonType: "object",
              properties: {
                input_field: { bsonType: "string" },
                output_field: { bsonType: "string" },
                parameters: {
                  bsonType: "array",
                  items: { bsonType: "string" }
                }
              }
            }
          }
        },
        
        // Model Files and Storage
        storage_info: {
          bsonType: "object",
          properties: {
            file_path: {
              bsonType: "string",
              description: "Local file path if applicable"
            },
            file_size_bytes: {
              bsonType: "long",
              description: "File size in bytes"
            },
            file_format: {
              bsonType: "string",
              description: "File format (pkl, h5, onnx, pt, etc.)"
            },
            checksum: {
              bsonType: "string",
              description: "File checksum for integrity"
            },
            storage_type: {
              bsonType: "string",
              enum: ["local", "remote", "cloud", "registry", "api"],
              description: "Where the model is stored"
            },
            download_url: {
              bsonType: "string",
              description: "URL to download the model"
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
            tokens_processed: {
              bsonType: "long",
              description: "Total tokens processed"
            },
            cost_usd: {
              bsonType: "double",
              description: "Estimated cost in USD"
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
        
        // Performance Metrics
        performance_metrics: {
          bsonType: "object",
          properties: {
            latency_p50: {
              bsonType: "double",
              description: "50th percentile latency"
            },
            latency_p95: {
              bsonType: "double",
              description: "95th percentile latency"
            },
            latency_p99: {
              bsonType: "double",
              description: "99th percentile latency"
            },
            throughput_rps: {
              bsonType: "double",
              description: "Throughput in requests per second"
            },
            memory_usage_mb: {
              bsonType: "double",
              description: "Memory usage in MB"
            },
            cpu_usage_percent: {
              bsonType: "double",
              description: "CPU usage percentage"
            }
          }
        },
        
        // Associated Agents
        associated_agents: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              agent_id: {
                bsonType: "string",
                description: "Reference to agent document"
              },
              agent_name: {
                bsonType: "string",
                description: "Name of the agent"
              },
              usage_type: {
                bsonType: "string",
                description: "How the model is used by the agent"
              },
              priority: {
                bsonType: "int",
                description: "Priority level (1-10)"
              }
            }
          }
        },
        
        // Model Capabilities
        capabilities: {
          bsonType: "object",
          properties: {
            languages: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Supported languages"
            },
            tasks: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Supported tasks (chat, completion, embedding, etc.)"
            },
            domains: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Knowledge domains"
            },
            modalities: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Input/output modalities (text, image, audio)"
            },
            features: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Special features (function calling, vision, etc.)"
            }
          }
        },
        
        // Cost Information
        cost_info: {
          bsonType: "object",
          properties: {
            pricing_model: {
              bsonType: "string",
              enum: ["per_token", "per_request", "per_hour", "per_month", "free", "unknown"],
              description: "Pricing model"
            },
            input_cost_per_1k: {
              bsonType: "double",
              description: "Cost per 1K input tokens"
            },
            output_cost_per_1k: {
              bsonType: "double",
              description: "Cost per 1K output tokens"
            },
            currency: {
              bsonType: "string",
              description: "Currency for pricing"
            },
            free_tier_limit: {
              bsonType: "int",
              description: "Free tier usage limit"
            }
          }
        },
        
        // Detection Patterns
        detection_patterns: {
          bsonType: "object",
          properties: {
            api_patterns: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "API patterns that identified this model"
            },
            model_names: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Known model names/aliases"
            },
            environment_vars: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Environment variables related to this model"
            },
            config_patterns: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Configuration patterns that identified this model"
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
          description: "Tags for categorizing the model"
        },
        
        // Ownership and Contact Information
        ownership: {
          bsonType: "object",
          properties: {
            owner: {
              bsonType: "string",
              description: "Owner of the model"
            },
            team: {
              bsonType: "string",
              description: "Team responsible for the model"
            },
            contact_email: {
              bsonType: "string",
              description: "Contact email for the model"
            },
            documentation_url: {
              bsonType: "string",
              description: "URL to documentation"
            },
            license: {
              bsonType: "string",
              description: "Model license"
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
db.models.createIndex({ "model_id": 1 }, { unique: true });
db.models.createIndex({ "name": 1 });
db.models.createIndex({ "type": 1 });
db.models.createIndex({ "provider": 1 });
db.models.createIndex({ "status": 1 });
db.models.createIndex({ "discovered_at": 1 });
db.models.createIndex({ "last_seen": 1 });
db.models.createIndex({ "discovery_method": 1 });
db.models.createIndex({ "specifications.size_mb": 1 });
db.models.createIndex({ "specifications.parameters": 1 });
db.models.createIndex({ "tags": 1 });
db.models.createIndex({ "ownership.owner": 1 });
db.models.createIndex({ "ownership.team": 1 });
db.models.createIndex({ "capabilities.tasks": 1 });
db.models.createIndex({ "cost_info.pricing_model": 1 });

// Compound indexes for common queries
db.models.createIndex({ "type": 1, "provider": 1 });
db.models.createIndex({ "provider": 1, "status": 1 });
db.models.createIndex({ "discovery_method": 1, "discovered_at": 1 });
db.models.createIndex({ "last_seen": -1, "status": 1 });
db.models.createIndex({ "usage_stats.last_activity": -1 });

// Text index for full-text search
db.models.createIndex({
  "name": "text",
  "provider": "text",
  "type": "text",
  "tags": "text",
  "capabilities.tasks": "text",
  "metadata": "text"
});

print("✅ Models collection created with validation and indexes");
