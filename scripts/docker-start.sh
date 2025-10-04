#!/bin/bash

# Docker Start Script for AI Agent Discovery
# This script starts the discovery agent services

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

# Resolve docker compose command (plugin vs legacy)
get_compose_cmd() {
    if docker compose version >/dev/null 2>&1; then
        echo "docker compose"
    elif command -v docker-compose >/dev/null 2>&1; then
        echo "docker-compose"
    else
        print_error "Neither 'docker compose' nor 'docker-compose' is installed. Install Docker Compose plugin or docker-compose."
        exit 1
    fi
}

COMPOSE_CMD=$(get_compose_cmd)

# Function to check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
}

# Function to start services
start_services() {
    local mode=${1:-production}
    local compose_file="docker-compose.yml"
    
    if [ "$mode" = "dev" ] || [ "$mode" = "development" ]; then
        compose_file="docker-compose.dev.yml"
        print_status "Starting services in development mode..."
    else
        print_status "Starting services in production mode..."
    fi
    
    # Start services
    $COMPOSE_CMD -f "$compose_file" up -d
    
    print_success "Services started successfully!"
    
    # Show running containers
    print_status "Running containers:"
    $COMPOSE_CMD -f "$compose_file" ps
    
    # Show service URLs
    print_status "Service URLs:"
    echo "  Frontend: http://localhost:3000"
    if [ "$mode" = "dev" ] || [ "$mode" = "development" ]; then
        echo "  Backend API: http://localhost:8006/api/v1"
        echo "  MongoDB: mongodb://admin:password@localhost:27018/ai_agent_discovery_dev"
        echo "  Redis: redis://:redis_password@localhost:6380"
        echo "  Flower: http://localhost:5556"
    else
        echo "  Backend API: http://localhost:8005/api/v1"
        echo "  MongoDB: mongodb://admin:password@localhost:27017/ai_agent_discovery"
        echo "  Redis: redis://:redis_password@localhost:6379"
        echo "  Flower: http://localhost:5555"
    fi
    
    print_status "To view logs, run:"
    echo "  $COMPOSE_CMD -f $compose_file logs -f"
}

# Function to start with monitoring
start_with_monitoring() {
    local mode=${1:-production}
    local compose_file="docker-compose.yml"
    
    if [ "$mode" = "dev" ] || [ "$mode" = "development" ]; then
        compose_file="docker-compose.dev.yml"
    fi
    
    print_status "Starting services with monitoring..."
    $COMPOSE_CMD -f "$compose_file" --profile monitoring up -d
    
    print_success "Services with monitoring started successfully!"
    
    # Show service URLs including monitoring
    print_status "Service URLs:"
    echo "  Frontend: http://localhost:3000"
    echo "  Backend API: http://localhost:8005/api/v1"
    echo "  Prometheus: http://localhost:9090"
    echo "  Grafana: http://localhost:3001 (admin/admin123)"
    echo "  Flower: http://localhost:5555"
}

# Main function
main() {
    local command=${1:-start}
    local mode=${2:-production}
    
    check_docker
    
    case $command in
        "start")
            start_services "$mode"
            ;;
        "monitoring")
            start_with_monitoring "$mode"
            ;;
        "help"|"-h"|"--help")
            echo "Usage: $0 [command] [mode]"
            echo ""
            echo "Commands:"
            echo "  start       Start the services (default)"
            echo "  monitoring  Start services with monitoring stack"
            echo "  help        Show this help message"
            echo ""
            echo "Modes:"
            echo "  production  Start in production mode (default)"
            echo "  dev         Start in development mode"
            echo ""
            echo "Examples:"
            echo "  $0 start production"
            echo "  $0 start dev"
            echo "  $0 monitoring production"
            ;;
        *)
            print_error "Unknown command: $command"
            echo "Use '$0 help' for usage information"
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
