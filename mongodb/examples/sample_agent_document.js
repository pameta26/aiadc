// Sample Agent Document for MongoDB
// This document shows the structure of an AI agent stored in the agents collection

const sampleAgent = {
  // Basic Identification
  agent_id: "agent_openai_chat_001",
  name: "Customer Support Chatbot",
  type: "http_api",
  status: "active",
  framework: "langchain",
  provider: "openai",
  version: "1.0.0",
  
  // Discovery Information
  discovered_at: new Date("2024-12-01T10:30:00Z"),
  last_seen: new Date("2024-12-01T14:45:00Z"),
  discovery_method: "http_log",
  discovery_confidence: 0.95,
  
  // Endpoints and Connections
  endpoints: [
    {
      url: "https://api.openai.com/v1/chat/completions",
      method: "POST",
      status: "active",
      last_checked: new Date("2024-12-01T14:45:00Z"),
      response_time_ms: 1250
    },
    {
      url: "http://localhost:8000/chat",
      method: "POST",
      status: "active",
      last_checked: new Date("2024-12-01T14:44:00Z"),
      response_time_ms: 450
    }
  ],
  
  // Process Information
  process_info: {
    pid: 12345,
    name: "python",
    cmdline: [
      "python",
      "-m",
      "langchain.agents",
      "--port", "8000",
      "--model", "gpt-4"
    ],
    username: "appuser",
    cpu_percent: 15.5,
    memory_mb: 512.3,
    create_time: new Date("2024-12-01T09:00:00Z")
  },
  
  // Environment Variables
  environment_variables: [
    {
      name: "OPENAI_API_KEY",
      value: "sk-***masked***",
      masked: true,
      sensitive: true,
      source: "system"
    },
    {
      name: "LANGCHAIN_TRACING_V2",
      value: "true",
      masked: false,
      sensitive: false,
      source: "system"
    },
    {
      name: "CHATBOT_MODEL",
      value: "gpt-4",
      masked: false,
      sensitive: false,
      source: "user"
    },
    {
      name: "CUSTOMER_SERVICE_PROMPT",
      value: "You are a helpful customer service agent...",
      masked: false,
      sensitive: false,
      source: "config_file"
    }
  ],
  
  // Associated Models
  associated_models: [
    {
      model_id: "model_openai_gpt4_001",
      model_name: "gpt-4",
      model_type: "llm",
      usage_type: "primary"
    },
    {
      model_id: "model_openai_embedding_001",
      model_name: "text-embedding-ada-002",
      model_type: "embedding",
      usage_type: "supporting"
    }
  ],
  
  // Configuration Files
  config_files: [
    {
      path: "/opt/chatbot/config.json",
      type: "json",
      size_bytes: 2048,
      last_modified: new Date("2024-11-30T16:20:00Z"),
      key_configs: [
        "model_name",
        "temperature",
        "max_tokens",
        "system_prompt"
      ]
    },
    {
      path: "/opt/chatbot/.env",
      type: "env",
      size_bytes: 512,
      last_modified: new Date("2024-11-30T16:25:00Z"),
      key_configs: [
        "OPENAI_API_KEY",
        "LANGCHAIN_TRACING_V2",
        "CHATBOT_MODEL"
      ]
    },
    {
      path: "/opt/chatbot/requirements.txt",
      type: "txt",
      size_bytes: 1024,
      last_modified: new Date("2024-11-30T16:30:00Z"),
      key_configs: [
        "langchain==0.1.0",
        "openai==1.3.0",
        "fastapi==0.104.0"
      ]
    }
  ],
  
  // Network Information
  network_info: {
    host: "production-server-01",
    ports: [8000, 8001],
    protocols: ["http", "https"],
    ssl_enabled: true
  },
  
  // Usage Statistics
  usage_stats: {
    requests_total: 15420,
    requests_per_hour: 125.5,
    avg_response_time_ms: 850,
    error_rate: 0.02,
    last_activity: new Date("2024-12-01T14:45:00Z")
  },
  
  // Detection Patterns
  detection_patterns: {
    matched_patterns: [
      "/v1/chat/completions",
      "langchain",
      "gpt-4"
    ],
    log_entries: [
      {
        log_file: "/var/log/nginx/access.log",
        line_number: 15420,
        timestamp: new Date("2024-12-01T14:45:00Z"),
        pattern_matched: "/v1/chat/completions"
      },
      {
        log_file: "/var/log/nginx/access.log",
        line_number: 15421,
        timestamp: new Date("2024-12-01T14:44:30Z"),
        pattern_matched: "/v1/chat/completions"
      }
    ],
    process_patterns: [
      "langchain",
      "python",
      "gpt-4"
    ],
    port_patterns: [
      "8000",
      "python"
    ]
  },
  
  // Metadata
  metadata: {
    description: "Customer support chatbot powered by LangChain and OpenAI GPT-4",
    deployment_environment: "production",
    team: "customer-success",
    monitoring_enabled: true,
    health_check_url: "http://localhost:8000/health",
    documentation_url: "https://docs.company.com/chatbot",
    source_repository: "https://github.com/company/customer-support-chatbot",
    deployment_date: new Date("2024-11-15T10:00:00Z"),
    last_deployment: new Date("2024-11-30T16:30:00Z"),
    custom_fields: {
      business_unit: "customer_support",
      sla_response_time: 5000,
      escalation_threshold: 3,
      supported_languages: ["en", "es", "fr"]
    }
  },
  
  // Tags for categorization
  tags: [
    "customer-support",
    "chatbot",
    "langchain",
    "openai",
    "production",
    "nlp",
    "conversational-ai"
  ],
  
  // Ownership and Contact Information
  ownership: {
    owner: "customer-success-team",
    team: "ai-platform",
    contact_email: "ai-platform@company.com",
    documentation_url: "https://docs.company.com/chatbot"
  },
  
  // Audit Information
  created_at: new Date("2024-12-01T10:30:00Z"),
  updated_at: new Date("2024-12-01T14:45:00Z"),
  created_by: "discovery-scanner",
  updated_by: "discovery-scanner"
};

// Example queries for this agent document

// 1. Insert the agent
// db.agents.insertOne(sampleAgent);

// 2. Find agents by framework
// db.agents.find({ framework: "langchain" });

// 3. Find agents with specific environment variables
// db.agents.find({ "environment_variables.name": "OPENAI_API_KEY" });

// 4. Find agents by usage statistics
// db.agents.find({ "usage_stats.requests_per_hour": { $gt: 100 } });

// 5. Find agents by detection patterns
// db.agents.find({ "detection_patterns.matched_patterns": "langchain" });

// 6. Aggregate agents by type
// db.agents.aggregate([
//   { $group: { _id: "$type", count: { $sum: 1 } } }
// ]);

// 7. Find agents with high confidence discovery
// db.agents.find({ discovery_confidence: { $gte: 0.9 } });

// 8. Update agent status
// db.agents.updateOne(
//   { agent_id: "agent_openai_chat_001" },
//   { 
//     $set: { 
//       status: "inactive",
//       updated_at: new Date(),
//       updated_by: "admin"
//     }
//   }
// );

// 9. Find agents with specific endpoints
// db.agents.find({ "endpoints.url": { $regex: "openai.com" } });

// 10. Complex aggregation - agents by provider and usage
// db.agents.aggregate([
//   {
//     $group: {
//       _id: "$provider",
//       total_agents: { $sum: 1 },
//       avg_requests_per_hour: { $avg: "$usage_stats.requests_per_hour" },
//       total_requests: { $sum: "$usage_stats.requests_total" }
//     }
//   },
//   { $sort: { total_requests: -1 } }
// ]);

print("Sample agent document structure created");
print("Use this as a template for storing discovered AI agents in MongoDB");
