// Sample Model Document for MongoDB
// This document shows the structure of an AI model stored in the models collection

const sampleModel = {
  // Basic Identification
  model_id: "model_openai_gpt4_001",
  name: "gpt-4",
  type: "llm",
  provider: "openai",
  version: "2024-11-06",
  status: "active",
  
  // Model Specifications
  specifications: {
    size_mb: 0, // OpenAI models are API-based, no local size
    parameters: 1750000000000, // 1.75 trillion parameters
    context_length: 128000,
    input_format: ["text", "json"],
    output_format: ["text", "json"],
    max_tokens: 4096,
    temperature_range: {
      min: 0.0,
      max: 2.0,
      default: 1.0
    }
  },
  
  // Discovery Information
  discovered_at: new Date("2024-12-01T10:30:00Z"),
  last_seen: new Date("2024-12-01T14:45:00Z"),
  discovery_method: "api_call",
  discovery_confidence: 0.98,
  
  // Endpoints and Access
  endpoints: [
    {
      url: "https://api.openai.com/v1/chat/completions",
      method: "POST",
      auth_type: "api_key",
      rate_limit: {
        requests_per_minute: 500,
        requests_per_hour: 3000,
        tokens_per_minute: 150000
      },
      status: "active",
      last_checked: new Date("2024-12-01T14:45:00Z")
    },
    {
      url: "https://api.openai.com/v1/completions",
      method: "POST",
      auth_type: "api_key",
      rate_limit: {
        requests_per_minute: 500,
        requests_per_hour: 3000,
        tokens_per_minute: 150000
      },
      status: "active",
      last_checked: new Date("2024-12-01T14:45:00Z")
    }
  ],
  
  // API Configuration
  api_config: {
    base_url: "https://api.openai.com/v1",
    api_version: "2024-11-06",
    authentication: {
      type: "api_key",
      header_name: "Authorization",
      env_var_name: "OPENAI_API_KEY"
    },
    request_format: {
      input_field: "messages",
      output_field: "choices[0].message.content",
      parameters: [
        "model",
        "messages",
        "temperature",
        "max_tokens",
        "top_p",
        "frequency_penalty",
        "presence_penalty"
      ]
    }
  },
  
  // Storage Information (for API-based models)
  storage_info: {
    file_path: null, // Not applicable for API models
    file_size_bytes: 0,
    file_format: "api",
    checksum: null,
    storage_type: "api",
    download_url: null
  },
  
  // Usage Statistics
  usage_stats: {
    requests_total: 45230,
    requests_per_hour: 185.5,
    avg_response_time_ms: 1250,
    tokens_processed: 12500000,
    cost_usd: 187.50,
    error_rate: 0.01,
    last_activity: new Date("2024-12-01T14:45:00Z")
  },
  
  // Performance Metrics
  performance_metrics: {
    latency_p50: 980,
    latency_p95: 2100,
    latency_p99: 3500,
    throughput_rps: 12.5,
    memory_usage_mb: 0, // API-based
    cpu_usage_percent: 0 // API-based
  },
  
  // Associated Agents
  associated_agents: [
    {
      agent_id: "agent_openai_chat_001",
      agent_name: "Customer Support Chatbot",
      usage_type: "primary",
      priority: 10
    },
    {
      agent_id: "agent_content_generator_002",
      agent_name: "Content Generation Service",
      usage_type: "primary",
      priority: 8
    },
    {
      agent_id: "agent_code_reviewer_003",
      agent_name: "Code Review Assistant",
      usage_type: "fallback",
      priority: 5
    }
  ],
  
  // Model Capabilities
  capabilities: {
    languages: [
      "en", "es", "fr", "de", "it", "pt", "ru", "ja", "ko", "zh",
      "ar", "hi", "th", "vi", "nl", "sv", "da", "no", "fi", "pl"
    ],
    tasks: [
      "chat",
      "completion",
      "text_generation",
      "question_answering",
      "summarization",
      "translation",
      "code_generation",
      "reasoning",
      "analysis",
      "creative_writing"
    ],
    domains: [
      "general_knowledge",
      "programming",
      "mathematics",
      "science",
      "literature",
      "business",
      "medicine",
      "law",
      "education",
      "creative_arts"
    ],
    modalities: ["text"],
    features: [
      "function_calling",
      "json_mode",
      "structured_output",
      "parallel_function_calling",
      "vision",
      "image_analysis"
    ]
  },
  
  // Cost Information
  cost_info: {
    pricing_model: "per_token",
    input_cost_per_1k: 0.03,
    output_cost_per_1k: 0.06,
    currency: "USD",
    free_tier_limit: 0
  },
  
  // Detection Patterns
  detection_patterns: {
    api_patterns: [
      "/v1/chat/completions",
      "/v1/completions"
    ],
    model_names: [
      "gpt-4",
      "gpt-4-1106-preview",
      "gpt-4-turbo",
      "gpt-4-turbo-preview"
    ],
    environment_vars: [
      "OPENAI_API_KEY",
      "OPENAI_MODEL",
      "GPT4_MODEL"
    ],
    config_patterns: [
      "gpt-4",
      "openai",
      "chat_completions"
    ]
  },
  
  // Metadata
  metadata: {
    description: "GPT-4 is OpenAI's most advanced large language model with improved reasoning, creativity, and multimodal capabilities",
    release_date: "2023-03-14",
    model_family: "GPT",
    architecture: "transformer",
    training_data_cutoff: "2024-04-01",
    multimodal: true,
    vision_capable: true,
    function_calling: true,
    official_documentation: "https://platform.openai.com/docs/models/gpt-4",
    research_paper: "https://openai.com/research/gpt-4",
    limitations: [
      "Knowledge cutoff",
      "Potential for hallucinations",
      "Rate limits",
      "Cost considerations"
    ],
    best_practices: [
      "Use system messages for instructions",
      "Provide clear context",
      "Use function calling for structured outputs",
      "Monitor token usage"
    ]
  },
  
  // Tags for categorization
  tags: [
    "openai",
    "gpt-4",
    "llm",
    "multimodal",
    "function-calling",
    "vision",
    "chat",
    "completion",
    "production-ready",
    "premium"
  ],
  
  // Ownership and Contact Information
  ownership: {
    owner: "openai",
    team: "openai-platform",
    contact_email: "support@openai.com",
    documentation_url: "https://platform.openai.com/docs/models/gpt-4",
    license: "commercial"
  },
  
  // Audit Information
  created_at: new Date("2024-12-01T10:30:00Z"),
  updated_at: new Date("2024-12-01T14:45:00Z"),
  created_by: "discovery-scanner",
  updated_by: "discovery-scanner"
};

// Example queries for this model document

// 1. Insert the model
// db.models.insertOne(sampleModel);

// 2. Find models by provider
// db.models.find({ provider: "openai" });

// 3. Find models by type
// db.models.find({ type: "llm" });

// 4. Find models with specific capabilities
// db.models.find({ "capabilities.features": "function_calling" });

// 5. Find models by cost range
// db.models.find({ "cost_info.input_cost_per_1k": { $lt: 0.05 } });

// 6. Find models by usage statistics
// db.models.find({ "usage_stats.requests_total": { $gt: 10000 } });

// 7. Find models with specific performance metrics
// db.models.find({ "performance_metrics.latency_p95": { $lt: 2000 } });

// 8. Aggregate models by provider and usage
// db.models.aggregate([
//   {
//     $group: {
//       _id: "$provider",
//       total_models: { $sum: 1 },
//       avg_requests: { $avg: "$usage_stats.requests_total" },
//       total_cost: { $sum: "$usage_stats.cost_usd" }
//     }
//   },
//   { $sort: { total_cost: -1 } }
// ]);

// 9. Find models used by specific agents
// db.models.find({ "associated_agents.agent_id": "agent_openai_chat_001" });

// 10. Complex query - find high-performance, cost-effective LLMs
// db.models.find({
//   type: "llm",
//   "performance_metrics.latency_p95": { $lt: 3000 },
//   "cost_info.input_cost_per_1k": { $lt: 0.05 },
//   "usage_stats.error_rate": { $lt: 0.02 }
// });

// 11. Find models with specific language support
// db.models.find({ "capabilities.languages": "zh" });

// 12. Find models by detection patterns
// db.models.find({ "detection_patterns.model_names": "gpt-4" });

// 13. Update model usage statistics
// db.models.updateOne(
//   { model_id: "model_openai_gpt4_001" },
//   {
//     $inc: {
//       "usage_stats.requests_total": 1,
//       "usage_stats.tokens_processed": 150
//     },
//     $set: {
//       "usage_stats.last_activity": new Date(),
//       updated_at: new Date()
//     }
//   }
// );

// 14. Find models by associated agent count
// db.models.aggregate([
//   {
//     $addFields: {
//       agent_count: { $size: "$associated_agents" }
//     }
//   },
//   { $match: { agent_count: { $gt: 2 } } },
//   { $sort: { agent_count: -1 } }
// ]);

// 15. Find models with specific features
// db.models.find({
//   "capabilities.features": { $in: ["function_calling", "vision"] }
// });

print("Sample model document structure created");
print("Use this as a template for storing discovered AI models in MongoDB");
