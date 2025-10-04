# MongoDB with initialization scripts for AI Agent Discovery
FROM mongo:7.0

# Set environment variables
ENV MONGO_INITDB_ROOT_USERNAME=admin
ENV MONGO_INITDB_ROOT_PASSWORD=password
ENV MONGO_INITDB_DATABASE=ai_agent_discovery

# Copy initialization scripts
COPY init-mongo.js /docker-entrypoint-initdb.d/
COPY collections/ /docker-entrypoint-initdb.d/collections/

# Create directories for data and logs
RUN mkdir -p /data/db /var/log/mongodb && \
    chown -R mongodb:mongodb /data/db /var/log/mongodb

# Expose port
EXPOSE 27017

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD mongosh --eval "db.adminCommand('ping')" || exit 1

# Use the default MongoDB entrypoint
