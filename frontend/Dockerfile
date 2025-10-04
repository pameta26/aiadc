# Multi-stage build for AI Agent Discovery Frontend
FROM node:18-alpine as builder

# Build arguments
ARG BUILD_ENV=production
ARG REACT_APP_API_URL=http://34.42.158.73:8005/api/v1
ARG REACT_APP_VERSION=1.0.0

# Set environment variables
ENV NODE_ENV=production \
    BUILD_ENV=${BUILD_ENV} \
    REACT_APP_API_URL=${REACT_APP_API_URL} \
    REACT_APP_VERSION=${REACT_APP_VERSION} \
    GENERATE_SOURCEMAP=false

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy source code
COPY . .

# Create production environment file
RUN echo "REACT_APP_API_URL=${REACT_APP_API_URL}" > .env.production && \
    echo "NODE_ENV=production" >> .env.production && \
    echo "REACT_APP_VERSION=${REACT_APP_VERSION}" >> .env.production

# Build the application
RUN npm run build

# Production stage - serve with a simple HTTP server
FROM node:18-alpine as production

# Build arguments
ARG BUILD_ENV=production

# Set environment variables
ENV BUILD_ENV=${BUILD_ENV}

# Install serve package to serve the React app
RUN npm install -g serve

# Copy built application from builder stage
COPY --from=builder /app/build /app/build

# Expose port
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:3000 || exit 1

# Start the application
CMD ["serve", "-s", "build", "-l", "3000"]

# Development stage
FROM node:18-alpine as development

# Build arguments
ARG BUILD_ENV=development
ARG REACT_APP_API_URL=http://34.42.158.73:8005/api/v1

# Set environment variables
ENV NODE_ENV=development \
    BUILD_ENV=${BUILD_ENV} \
    REACT_APP_API_URL=${REACT_APP_API_URL}

WORKDIR /app

# Install dependencies (including dev dependencies)
COPY package*.json ./
RUN npm install

# Copy source code
COPY . .

# Create development environment file
RUN echo "REACT_APP_API_URL=${REACT_APP_API_URL}" > .env.development && \
    echo "NODE_ENV=development" >> .env.development

# Expose port
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:3000 || exit 1

# Start development server
CMD ["npm", "start"]
