# AI Agent Discovery & Catalog - MongoDB Schema

This directory contains the complete MongoDB database schema and setup scripts for the AI Agent Discovery & Catalog (AADC) system.

## 📁 Directory Structure

```
mongodb/
├── collections/                    # Collection creation scripts
│   ├── agents_collection.js       # Main agents collection
│   ├── models_collection.js       # AI models collection
│   ├── discovery_sessions_collection.js  # Discovery session tracking
│   └── detection_patterns_collection.js  # Detection pattern management
├── examples/                       # Sample documents and queries
│   ├── sample_agent_document.js   # Example agent document
│   └── sample_model_document.js   # Example model document
├── setup_database.js              # Complete database setup script
└── README.md                      # This file
```

## 🗄️ Database Collections

### 1. **agents** Collection
Stores discovered AI agents with comprehensive metadata including:
- **Basic Info**: ID, name, type, status, framework, provider
- **Discovery**: Method, confidence, timestamps
- **Endpoints**: API endpoints, response times, status
- **Process Info**: PID, command line, resource usage
- **Environment**: Variables, configurations, sensitive data handling
- **Associated Models**: Linked AI models and usage types
- **Configuration Files**: Paths, types, key parameters
- **Network Info**: Host, ports, protocols, SSL
- **Usage Stats**: Requests, response times, error rates
- **Detection Patterns**: Matched patterns, log entries
- **Metadata**: Custom fields, tags, ownership info

### 2. **models** Collection
Stores discovered AI models with detailed specifications:
- **Basic Info**: ID, name, type, provider, version
- **Specifications**: Size, parameters, context length, formats
- **Discovery**: Method, confidence, timestamps
- **Endpoints**: API access points, authentication, rate limits
- **API Config**: Base URL, version, request format
- **Storage Info**: File paths, formats, checksums
- **Usage Stats**: Requests, tokens, costs, performance
- **Associated Agents**: Linked agents and usage patterns
- **Capabilities**: Languages, tasks, domains, features
- **Cost Info**: Pricing models, rates, currency
- **Detection Patterns**: API patterns, model names, config patterns

### 3. **discovery_sessions** Collection
Tracks discovery scan sessions and results:
- **Session Info**: ID, timestamps, status, configuration
- **Scanner Results**: Per-scanner status, items found, errors
- **Discovery Results**: Counts of agents/models found/updated
- **Performance**: Duration, resource usage, scan statistics
- **Trigger Info**: Manual, scheduled, API, or event-driven
- **Error/Warning Tracking**: Detailed error and warning logs

### 4. **detection_patterns** Collection
Manages AI detection patterns and rules:
- **Pattern Info**: ID, name, type, pattern, category
- **Pattern Details**: Description, confidence, priority, flags
- **Targets**: Agent types, frameworks, providers, model types
- **Extraction Rules**: How to extract data from matches
- **Usage Stats**: Match counts, effectiveness, false positives
- **Dependencies**: Pattern relationships and conflicts
- **Testing**: Test cases, results, validation
- **Ownership**: Creator, maintainer, documentation

### 5. **system_config** Collection
Stores system-wide configuration settings:
- Configuration keys and values
- Categories and descriptions
- Audit trail for changes

### 6. **audit_log** Collection
Tracks all database changes and user actions:
- Action types (create, update, delete, read)
- User information and timestamps
- Change details and IP addresses

## 🚀 Quick Setup

### 1. Run the Complete Setup
```bash
# Connect to MongoDB
mongosh

# Load and execute the setup script
load('setup_database.js')
```

### 2. Manual Collection Creation
```bash
# Create individual collections
load('collections/agents_collection.js')
load('collections/models_collection.js')
load('collections/discovery_sessions_collection.js')
load('collections/detection_patterns_collection.js')
```

## 📊 Database Views

The setup creates several useful views:

- **`active_agents`**: Currently active agents with summary info
- **`recent_discoveries`**: Agents discovered in the last 24 hours
- **`model_usage_stats`**: Aggregated model usage by provider

## 🔍 Example Queries

### Find Active Agents
```javascript
// Using the view
db.active_agents.find()

// Direct query
db.agents.find({ status: "active" })
```

### Find Models by Provider
```javascript
db.models.find({ provider: "openai" })
```

### Recent Discoveries
```javascript
db.recent_discoveries.find()
```

### Agent Usage Statistics
```javascript
db.agents.aggregate([
  {
    $group: {
      _id: "$provider",
      total_agents: { $sum: 1 },
      avg_requests_per_hour: { $avg: "$usage_stats.requests_per_hour" }
    }
  }
])
```

### High-Confidence Discoveries
```javascript
db.agents.find({ discovery_confidence: { $gte: 0.9 } })
```

## 🔐 Security Considerations

### Environment Variables
- **Sensitive data** is automatically masked in environment variables
- API keys and secrets are flagged as sensitive
- Values can be masked for security while preserving detection

### Access Control
- Use MongoDB's built-in authentication and authorization
- Implement application-level access controls
- Audit all database access through the audit log

### Data Privacy
- Personal information should be anonymized
- Consider data retention policies
- Implement data encryption at rest and in transit

## 📈 Performance Optimization

### Indexes
All collections include optimized indexes for:
- Primary keys and unique constraints
- Common query patterns
- Compound indexes for complex queries
- Text indexes for full-text search

### Query Optimization
- Use compound indexes for multi-field queries
- Leverage aggregation pipelines for complex analytics
- Use projections to limit returned data
- Monitor query performance with MongoDB's profiler

## 🔄 Data Maintenance

### Regular Tasks
- **Cleanup**: Remove old discovery sessions based on retention policy
- **Updates**: Update model specifications and capabilities
- **Validation**: Verify detection patterns and update effectiveness scores
- **Backup**: Regular database backups and point-in-time recovery

### Monitoring
- Track collection sizes and growth rates
- Monitor index usage and performance
- Set up alerts for error rates and performance degradation

## 📚 Integration Examples

### Python with PyMongo
```python
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client.ai_agent_discovery

# Insert discovered agent
agent = {
    "agent_id": "agent_001",
    "name": "Chatbot Service",
    "type": "http_api",
    # ... other fields
}
db.agents.insert_one(agent)

# Query active agents
active_agents = list(db.agents.find({"status": "active"}))
```

### Node.js with MongoDB Driver
```javascript
const { MongoClient } = require('mongodb');

const client = new MongoClient('mongodb://localhost:27017/');
await client.connect();
const db = client.db('ai_agent_discovery');

// Find models by provider
const openaiModels = await db.collection('models')
  .find({ provider: 'openai' })
  .toArray();
```

## 🛠️ Troubleshooting

### Common Issues
1. **Index Creation Fails**: Check MongoDB version compatibility
2. **Validation Errors**: Verify document structure against schema
3. **Performance Issues**: Review query patterns and indexes
4. **Connection Problems**: Check network and authentication

### Debugging
- Use `db.setProfilingLevel(2)` to log all queries
- Check MongoDB logs for errors and warnings
- Use `explain()` to analyze query performance
- Monitor database metrics and resource usage

## 📞 Support

For questions about the MongoDB schema:
- Review the sample documents in the `examples/` directory
- Check the validation schemas in collection creation scripts
- Refer to MongoDB documentation for advanced features
- Use the audit log to track changes and troubleshoot issues

---

**Note**: This schema is designed to be flexible and extensible. You can add custom fields to the `metadata` objects or create additional collections as needed for your specific use case.
