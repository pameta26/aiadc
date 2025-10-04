// MongoDB Collection Creation Script for Detection Patterns
// This script creates collections for storing and managing AI detection patterns

// =============================================================================
// DETECTION PATTERNS COLLECTION
// =============================================================================

// Create the detection patterns collection
db.createCollection("detection_patterns", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["pattern_id", "name", "type", "pattern", "category", "active"],
      properties: {
        pattern_id: {
          bsonType: "string",
          description: "Unique identifier for the pattern"
        },
        name: {
          bsonType: "string",
          description: "Human-readable name of the pattern"
        },
        type: {
          bsonType: "string",
          enum: ["regex", "string", "glob", "json_path", "xpath"],
          description: "Type of pattern matching"
        },
        pattern: {
          bsonType: "string",
          description: "The actual pattern to match"
        },
        category: {
          bsonType: "string",
          enum: ["http_log", "process", "port", "environment", "file_system", "network", "api_call"],
          description: "Category of scanner this pattern applies to"
        },
        active: {
          bsonType: "bool",
          description: "Whether this pattern is active"
        },
        
        // Pattern Details
        details: {
          bsonType: "object",
          properties: {
            description: {
              bsonType: "string",
              description: "Description of what this pattern detects"
            },
            confidence_score: {
              bsonType: "double",
              minimum: 0,
              maximum: 1,
              description: "Confidence score for this pattern (0-1)"
            },
            priority: {
              bsonType: "int",
              minimum: 1,
              maximum: 10,
              description: "Priority of this pattern (1=lowest, 10=highest)"
            },
            case_sensitive: {
              bsonType: "bool",
              description: "Whether pattern matching is case sensitive"
            },
            multiline: {
              bsonType: "bool",
              description: "Whether pattern can match across multiple lines"
            }
          }
        },
        
        // Target Information
        targets: {
          bsonType: "object",
          properties: {
            agent_types: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Agent types this pattern can identify"
            },
            frameworks: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Frameworks this pattern can identify"
            },
            providers: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Providers this pattern can identify"
            },
            model_types: {
              bsonType: "array",
              items: { bsonType: "string" },
              description: "Model types this pattern can identify"
            }
          }
        },
        
        // Extraction Rules
        extraction_rules: {
          bsonType: "object",
          properties: {
            agent_name: {
              bsonType: "object",
              properties: {
                extract: { bsonType: "bool" },
                group: { bsonType: "int" },
                transform: { bsonType: "string" }
              }
            },
            version: {
              bsonType: "object",
              properties: {
                extract: { bsonType: "bool" },
                group: { bsonType: "int" },
                transform: { bsonType: "string" }
              }
            },
            endpoint: {
              bsonType: "object",
              properties: {
                extract: { bsonType: "bool" },
                group: { bsonType: "int" },
                transform: { bsonType: "string" }
              }
            },
            model_name: {
              bsonType: "object",
              properties: {
                extract: { bsonType: "bool" },
                group: { bsonType: "int" },
                transform: { bsonType: "string" }
              }
            }
          }
        },
        
        // Usage Statistics
        usage_stats: {
          bsonType: "object",
          properties: {
            matches_total: {
              bsonType: "long",
              description: "Total number of matches"
            },
            matches_last_24h: {
              bsonType: "int",
              description: "Matches in last 24 hours"
            },
            false_positives: {
              bsonType: "int",
              description: "Number of false positives reported"
            },
            last_matched: {
              bsonType: "date",
              description: "When this pattern was last matched"
            },
            effectiveness_score: {
              bsonType: "double",
              minimum: 0,
              maximum: 1,
              description: "Effectiveness score based on usage"
            }
          }
        },
        
        // Pattern Dependencies
        dependencies: {
          bsonType: "array",
          items: {
            bsonType: "object",
            properties: {
              pattern_id: {
                bsonType: "string",
                description: "ID of dependent pattern"
              },
              relationship: {
                bsonType: "string",
                enum: ["requires", "conflicts", "enhances"],
                description: "Type of dependency relationship"
              }
            }
          }
        },
        
        // Tags and Categories
        tags: {
          bsonType: "array",
          items: { bsonType: "string" },
          description: "Tags for categorizing the pattern"
        },
        
        // Ownership and Maintenance
        ownership: {
          bsonType: "object",
          properties: {
            created_by: {
              bsonType: "string",
              description: "Who created this pattern"
            },
            maintained_by: {
              bsonType: "string",
              description: "Who maintains this pattern"
            },
            contact_email: {
              bsonType: "string",
              description: "Contact email for pattern issues"
            },
            documentation_url: {
              bsonType: "string",
              description: "URL to pattern documentation"
            }
          }
        },
        
        // Version Information
        version_info: {
          bsonType: "object",
          properties: {
            version: {
              bsonType: "string",
              description: "Pattern version"
            },
            created_version: {
              bsonType: "string",
              description: "Version when pattern was created"
            },
            last_updated_version: {
              bsonType: "string",
              description: "Version when pattern was last updated"
            },
            changelog: {
              bsonType: "array",
              items: {
                bsonType: "object",
                properties: {
                  version: { bsonType: "string" },
                  date: { bsonType: "date" },
                  changes: { bsonType: "string" },
                  author: { bsonType: "string" }
                }
              }
            }
          }
        },
        
        // Testing Information
        testing: {
          bsonType: "object",
          properties: {
            test_cases: {
              bsonType: "array",
              items: {
                bsonType: "object",
                properties: {
                  input: { bsonType: "string" },
                  expected_match: { bsonType: "bool" },
                  expected_extractions: { bsonType: "object" }
                }
              }
            },
            last_tested: {
              bsonType: "date",
              description: "When pattern was last tested"
            },
            test_results: {
              bsonType: "object",
              properties: {
                passed: { bsonType: "int" },
                failed: { bsonType: "int" },
                total: { bsonType: "int" }
              }
            }
          }
        },
        
        // Metadata
        metadata: {
          bsonType: "object",
          description: "Additional metadata for the pattern"
        },
        
        // Audit Information
        created_at: {
          bsonType: "date",
          description: "When the pattern was created"
        },
        updated_at: {
          bsonType: "date",
          description: "When the pattern was last updated"
        }
      }
    }
  }
});

// Create indexes for efficient querying
db.detection_patterns.createIndex({ "pattern_id": 1 }, { unique: true });
db.detection_patterns.createIndex({ "name": 1 });
db.detection_patterns.createIndex({ "type": 1 });
db.detection_patterns.createIndex({ "category": 1 });
db.detection_patterns.createIndex({ "active": 1 });
db.detection_patterns.createIndex({ "details.priority": 1 });
db.detection_patterns.createIndex({ "targets.frameworks": 1 });
db.detection_patterns.createIndex({ "targets.providers": 1 });
db.detection_patterns.createIndex({ "tags": 1 });
db.detection_patterns.createIndex({ "ownership.created_by": 1 });
db.detection_patterns.createIndex({ "usage_stats.last_matched": -1 });

// Compound indexes for common queries
db.detection_patterns.createIndex({ "category": 1, "active": 1 });
db.detection_patterns.createIndex({ "active": 1, "details.priority": -1 });
db.detection_patterns.createIndex({ "category": 1, "details.priority": -1 });

// Text index for full-text search
db.detection_patterns.createIndex({
  "name": "text",
  "details.description": "text",
  "tags": "text",
  "metadata": "text"
});

print("✅ Detection patterns collection created with validation and indexes");
