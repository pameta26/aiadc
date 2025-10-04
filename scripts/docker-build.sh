#!/bin/bash

# Docker Build Script for AI Agent Discovery
# This script builds all Docker images for the discovery agent

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to build a Docker image
build_image() {
    local service=$1
    local dockerfile=$2
    local context=$3
    local target=${4:-production}
    
    print_status "Building $service image..."
    
    if [ -f "$dockerfile" ]; then
        docker build \
            -f "$dockerfile" \
            -t "aadc-$service:latest" \
            -t "aadc-$service:$(date +%Y%m%d-%H%M%S)" \
            --target "$target" \
            "$context"
        print_success "$service image built successfully"
    else
        print_error "Dockerfile not found: $dockerfile"
        return 1
    fi
}

# Main build process
main() {
    print_status "Starting Docker image build process..."
    
    # Check if Docker is running
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
    
    # Build backend image
    build_image "backend" "./backend/Dockerfile" "./backend" "production"
    
    # Build frontend image
    build_image "frontend" "./frontend/Dockerfile" "./frontend" "production"
    
    # Skip MongoDB build - using official image
    # build_image "mongodb" "./mongodb/Dockerfile" "./mongodb" ""
    
    print_success "All Docker images built successfully!"
    
    # Show built images
    print_status "Built images:"
    docker images | grep "aadc-" | head -10
    
    print_status "To start the services, run:"
    echo "  docker-compose up -d"
    echo ""
    print_status "To start in development mode, run:"
    echo "  docker-compose -f docker-compose.dev.yml up -d"
}

# Run main function
main "$@"
