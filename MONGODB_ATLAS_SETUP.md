# MongoDB Atlas Setup Guide for AI Agent Discovery & Catalog

This guide will help you set up and connect your AI Agent Discovery & Catalog (AADC) system to your MongoDB Atlas cluster.

## 🗄️ Your MongoDB Atlas Configuration

**Connection String:** `mongodb+srv://aadc_db_user:iR5jQciB0lF3mXkQ@aadc.jkxj8lt.mongodb.net/`

**Database Name:** `ai_agent_discovery`

## 🚀 Quick Setup

### 1. Test MongoDB Connection

First, verify that your MongoDB Atlas connection is working:

```bash
cd ai-agent-discovery
python scripts/test_mongodb_connection.py
```

This will:
- Test the connection to your MongoDB Atlas cluster
- Verify authentication
- Create a test document and clean it up
- Display database statistics

### 2. Set Up Database Schema

Initialize your MongoDB Atlas database with the complete schema:

```bash
python scripts/setup_mongodb_atlas.py
```

This will:
- Create all required collections with validation
- Set up optimized indexes for fast queries
- Insert initial system configuration
- Add sample detection patterns
- Verify the setup

### 3. Start the Application

```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload
```

## 📋 What Gets Created

### Collections Created:
- **`agents`** - AI agents with comprehensive metadata
- **`models`** - AI models with specifications and usage stats
- **`discovery_sessions`** - Discovery scan sessions and results
- **`detection_patterns`** - AI detection rules and patterns
- **`system_config`** - System configuration settings
- **`audit_log`** - Complete audit trail

### Indexes Created:
- **Performance Indexes** - For fast queries on common fields
- **Compound Indexes** - For complex query patterns
- **Unique Indexes** - To prevent duplicate data
- **Text Indexes** - For full-text search capabilities

### Initial Data:
- **System Configuration** - Default scanner settings
- **Detection Patterns** - Sample patterns for OpenAI and LangChain
- **Database Views** - For common queries and analytics

## 🔧 Configuration Files

### Environment Variables
The system uses these MongoDB-specific environment variables:

```bash
# Database Configuration
DATABASE_URL=mongodb+srv://aadc_db_user:iR5jQciB0lF3mXkQ@aadc.jkxj8lt.mongodb.net/
MONGODB_DATABASE=ai_agent_discovery
MONGODB_COLLECTION_AGENTS=agents
MONGODB_COLLECTION_MODELS=models
MONGODB_COLLECTION_DISCOVERY_SESSIONS=discovery_sessions
MONGODB_COLLECTION_DETECTION_PATTERNS=detection_patterns
MONGODB_COLLECTION_SYSTEM_CONFIG=system_config
MONGODB_COLLECTION_AUDIT_LOG=audit_log

# MongoDB Atlas Specific Settings
MONGODB_SSL=true
MONGODB_RETRY_WRITES=true
MONGODB_MAX_POOL_SIZE=100
MONGODB_MIN_POOL_SIZE=5
MONGODB_MAX_IDLE_TIME_MS=30000
MONGODB_CONNECT_TIMEOUT_MS=10000
MONGODB_SERVER_SELECTION_TIMEOUT_MS=5000
```

## 🧪 Testing Your Setup

### 1. Connection Test
```bash
python scripts/test_mongodb_connection.py
```

Expected output:
```
🔗 Testing MongoDB Atlas Connection
==================================================
🔗 Testing MongoDB Atlas connection...
✅ Successfully connected to MongoDB Atlas!
📋 Available collections: ['agents', 'models', 'discovery_sessions', ...]
✅ Test document inserted with ID: 507f1f77bcf86cd799439011
✅ Test document found: Hello MongoDB Atlas!
✅ Test document cleaned up
📊 Database stats:
   - Collections: 6
   - Data size: 1024 bytes
   - Storage size: 4096 bytes
   - Index size: 8192 bytes
✅ Connection test completed successfully!

🎉 Connection test passed!
Your MongoDB Atlas setup is working correctly.
```

### 2. API Health Check
Once the application is running, test the API:

```bash
curl http://localhost:8005/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-12-01T12:00:00.000Z",
  "scanners": {
    "http_log": "stopped",
    "process": "stopped",
    "port": "stopped",
    "environment": "stopped"
  },
  "database": "connected",
  "mongodb": "healthy"
}
```

### 3. API Documentation
Access the interactive API documentation at:
- **Swagger UI:** http://localhost:8005/docs
- **ReDoc:** http://localhost:8005/redoc

## 🔍 MongoDB Atlas Features Used

### Connection Features:
- **SSL/TLS Encryption** - Secure connection to Atlas
- **Connection Pooling** - Efficient connection management
- **Retry Logic** - Automatic retry for transient failures
- **Timeout Configuration** - Proper timeout settings for Atlas

### Database Features:
- **Document Validation** - Schema validation for data integrity
- **Indexes** - Optimized indexes for fast queries
- **Aggregation** - Built-in aggregation pipelines
- **Text Search** - Full-text search capabilities

## 🛠️ Troubleshooting

### Common Issues:

#### 1. Connection Timeout
```
Error: ServerSelectionTimeoutError
```
**Solution:** Check your IP whitelist in MongoDB Atlas Network Access settings.

#### 2. Authentication Failed
```
Error: Authentication failed
```
**Solution:** Verify your username and password in the connection string.

#### 3. SSL Certificate Error
```
Error: SSL certificate verification failed
```
**Solution:** Ensure `MONGODB_SSL=true` in your configuration.

#### 4. Database Not Found
```
Error: Database not found
```
**Solution:** The database will be created automatically when you first insert data.

### Debug Commands:

#### Test Connection Manually:
```bash
# Using MongoDB Compass
mongodb+srv://aadc_db_user:iR5jQciB0lF3mXkQ@aadc.jkxj8lt.mongodb.net/

# Using mongosh
mongosh "mongodb+srv://aadc_db_user:iR5jQciB0lF3mXkQ@aadc.jkxj8lt.mongodb.net/"
```

#### Check Database Status:
```bash
curl http://localhost:8005/metrics
```

## 📊 Monitoring and Maintenance

### MongoDB Atlas Dashboard:
1. **Log in to MongoDB Atlas:** https://cloud.mongodb.com
2. **Navigate to your cluster:** `aadc.jkxj8lt.mongodb.net`
3. **Monitor:** Performance, usage, and health metrics

### Key Metrics to Monitor:
- **Connection Count** - Active connections to your database
- **Query Performance** - Slow query detection
- **Storage Usage** - Database size and growth
- **Index Usage** - Index effectiveness

### Maintenance Tasks:
- **Regular Backups** - Atlas provides automatic backups
- **Index Optimization** - Monitor and optimize indexes
- **Data Retention** - Clean up old discovery sessions
- **Performance Tuning** - Monitor and adjust connection pool settings

## 🔐 Security Best Practices

### Network Security:
- **IP Whitelisting** - Restrict access to specific IP addresses
- **VPC Peering** - Use VPC peering for AWS/Azure/GCP
- **Private Endpoints** - Use private endpoints in production

### Authentication:
- **Database Users** - Use dedicated database users
- **Strong Passwords** - Use complex, unique passwords
- **Role-Based Access** - Implement proper role-based access control

### Data Security:
- **Encryption at Rest** - Atlas provides encryption by default
- **Encryption in Transit** - SSL/TLS for all connections
- **Field-Level Encryption** - For sensitive data like API keys

## 🚀 Next Steps

1. **Start Discovery Scans:** Use the API to trigger discovery scans
2. **Configure Patterns:** Add custom detection patterns for your environment
3. **Set Up Monitoring:** Configure alerts and monitoring dashboards
4. **Scale as Needed:** Adjust connection pool settings based on usage

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review MongoDB Atlas logs in the dashboard
3. Test the connection using the provided scripts
4. Check the application logs for detailed error messages

---

**Your MongoDB Atlas cluster is now ready for AI Agent Discovery & Catalog!** 🎉
