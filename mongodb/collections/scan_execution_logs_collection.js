// Scan Execution Logs Collection Setup
// This collection stores detailed scan execution logs and steps

// Create the scan_execution_logs collection
db.createCollection("scan_execution_logs", {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["session_id", "timestamp", "created_at"],
            properties: {
                session_id: {
                    bsonType: "string",
                    description: "Discovery session ID - required"
                },
                execution_id: {
                    bsonType: "string",
                    description: "Unique execution ID for this log entry"
                },
                timestamp: {
                    bsonType: "date",
                    description: "When this log entry was created - required"
                },
                status: {
                    bsonType: "string",
                    enum: ["starting", "running", "completed", "failed", "cancelled"],
                    description: "Execution status"
                },
                scanner_type: {
                    bsonType: "string",
                    enum: ["http_log", "process", "port", "environment", "health_check"],
                    description: "Type of scanner that generated this log"
                },
                step_type: {
                    bsonType: "string",
                    enum: ["scanner_step", "execution_log"],
                    description: "Type of log entry"
                },
                execution_details: {
                    bsonType: "object",
                    description: "Detailed execution data and results"
                },
                step_data: {
                    bsonType: "object", 
                    description: "Individual step execution data"
                },
                created_at: {
                    bsonType: "date",
                    description: "When this record was created - required"
                },
                updated_at: {
                    bsonType: "date",
                    description: "When this record was last updated"
                }
            }
        }
    }
});

// Create indexes for efficient querying
print("Creating indexes for scan_execution_logs collection...");

// Index on session_id for fast session-based queries
db.scan_execution_logs.createIndex(
    { "session_id": 1 },
    { 
        name: "idx_session_id",
        background: true
    }
);

// Compound index on session_id and timestamp for chronological queries
db.scan_execution_logs.createIndex(
    { "session_id": 1, "timestamp": 1 },
    { 
        name: "idx_session_timestamp",
        background: true
    }
);

// Index on scanner_type for scanner-specific queries
db.scan_execution_logs.createIndex(
    { "scanner_type": 1 },
    { 
        name: "idx_scanner_type",
        background: true
    }
);

// Index on status for status-based filtering
db.scan_execution_logs.createIndex(
    { "status": 1 },
    { 
        name: "idx_status",
        background: true
    }
);

// Compound index for scanner performance queries
db.scan_execution_logs.createIndex(
    { "scanner_type": 1, "status": 1, "timestamp": -1 },
    { 
        name: "idx_scanner_performance",
        background: true
    }
);

// TTL index for automatic cleanup of old logs (90 days)
db.scan_execution_logs.createIndex(
    { "created_at": 1 },
    { 
        name: "idx_ttl_cleanup",
        expireAfterSeconds: 7776000, // 90 days
        background: true
    }
);

// Text index for searching in execution details
db.scan_execution_logs.createIndex(
    { 
        "execution_details.discovered_items.agents.name": "text",
        "execution_details.discovered_items.models.name": "text",
        "step_data.description": "text"
    },
    { 
        name: "idx_text_search",
        background: true
    }
);

print("Scan execution logs collection and indexes created successfully!");

// Insert a sample document to validate the schema
print("Inserting sample document...");

db.scan_execution_logs.insertOne({
    session_id: "sample_session_" + new Date().getTime(),
    execution_id: "sample_execution_" + new Date().getTime(),
    timestamp: new Date(),
    status: "completed",
    scanner_type: "health_check",
    step_type: "execution_log",
    execution_details: {
        execution_duration: 2.5,
        items_found: 3,
        agents_found: 2,
        models_found: 1,
        started_at: new Date().toISOString(),
        completed_at: new Date().toISOString(),
        performance_metrics: {
            endpoints_tested: 10,
            successful_requests: 8,
            failed_requests: 2
        },
        discovered_items: {
            agents: [
                {
                    id: "agent_1",
                    name: "OpenAI GPT Service",
                    type: "ai_service"
                },
                {
                    id: "agent_2", 
                    name: "Local ML Model",
                    type: "ml_model"
                }
            ],
            models: [
                {
                    id: "model_1",
                    name: "GPT-4",
                    provider: "openai"
                }
            ]
        }
    },
    created_at: new Date(),
    updated_at: new Date()
});

print("Sample document inserted successfully!");

// Display collection stats
print("\nCollection statistics:");
print(db.scan_execution_logs.stats());

print("\nIndexes created:");
db.scan_execution_logs.getIndexes().forEach(function(index) {
    print("- " + index.name + ": " + JSON.stringify(index.key));
});

print("\nScan execution logs collection setup complete!");
