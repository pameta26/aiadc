#!/bin/bash

# AI Agent Discovery & Catalog - Build and Launch Script
# This script builds and launches the complete AADC system using Docker Compose

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
COMPOSE_FILE="docker-compose.yml"
ENV_FILE="env.production"
PROJECT_NAME="aadc"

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

# Function to check if required files exist
check_requirements() {
    print_status "Checking requirements..."
    
    if [ ! -f "$COMPOSE_FILE" ]; then
        print_error "Docker Compose file not found: $COMPOSE_FILE"
        exit 1
    fi
    
    if [ ! -f "$ENV_FILE" ]; then
        print_error "Environment file not found: $ENV_FILE"
        print_warning "Please create $ENV_FILE with your configuration"
        exit 1
    fi
    
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed or not in PATH"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed or not in PATH"
        exit 1
    fi
    
    print_success "All requirements satisfied"
}

# Function to create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p logs/{backend,celery,celery-beat,celery-flower,nginx}
    mkdir -p nginx/{conf.d,ssl}
    mkdir -p monitoring/{grafana/{dashboards,datasources}}
    
    print_success "Directories created"
}

# Function to validate environment file
validate_env() {
    print_status "Validating environment configuration..."
    
    # Check for required environment variables
    required_vars=(
        "DATABASE_URL"
        "MONGODB_DATABASE"
        "REDIS_URL"
        "API_PREFIX"
        "SECRET_KEY"
        "JWT_SECRET"
    )
    
    for var in "${required_vars[@]}"; do
        if ! grep -q "^$var=" "$ENV_FILE"; then
            print_error "Required environment variable not found: $var"
            exit 1
        fi
    done
    
    # Check for default values that should be changed
    if grep -q "your-secret-key-change-this-in-production" "$ENV_FILE"; then
        print_warning "Please change the default SECRET_KEY in $ENV_FILE"
    fi
    
    if grep -q "your-jwt-secret-change-this-in-production" "$ENV_FILE"; then
        print_warning "Please change the default JWT_SECRET in $ENV_FILE"
    fi
    
    print_success "Environment configuration validated"
}

# Function to build images
build_images() {
    print_status "Building Docker images..."
    
    # Build backend image
    print_status "Building backend image..."
    docker-compose -f "$COMPOSE_FILE" build backend
    
    # Build frontend image
    print_status "Building frontend image..."
    docker-compose -f "$COMPOSE_FILE" build frontend
    
    # Build Celery services
    print_status "Building Celery services..."
    docker-compose -f "$COMPOSE_FILE" build celery-worker celery-beat celery-flower
    
    print_success "All images built successfully"
}

# Function to start services
start_services() {
    print_status "Starting services..."
    
    # Start core services first
    print_status "Starting core services (Redis)..."
    docker-compose -f "$COMPOSE_FILE" up -d redis
    
    # Wait for core services to be healthy
    print_status "Waiting for core services to be ready..."
    sleep 10
    
    # Start backend services
    print_status "Starting backend services..."
    docker-compose -f "$COMPOSE_FILE" up -d backend celery-worker celery-beat celery-flower
    
    # Wait for backend to be healthy
    print_status "Waiting for backend services to be ready..."
    sleep 15
    
    # Start frontend
    print_status "Starting frontend..."
    docker-compose -f "$COMPOSE_FILE" up -d frontend
    
    print_success "All services started"
}

# Function to show service status
show_status() {
    print_status "Service Status:"
    docker-compose -f "$COMPOSE_FILE" ps
    
    echo ""
    print_status "Service URLs:"
    echo "  Frontend:     http://localhost:3001"
    echo "  Backend API:  http://localhost:8005"
    echo "  Celery Flower: http://localhost:5556"
    echo "  Health Check: http://localhost:8005/health"
    
    echo ""
    print_status "Optional Services (if enabled):"
    echo "  Nginx:        http://localhost:80"
    echo "  Prometheus:   http://localhost:9090"
    echo "  Grafana:      http://localhost:3001"
}

# Function to show logs
show_logs() {
    print_status "Showing service logs (Ctrl+C to exit)..."
    docker-compose -f "$COMPOSE_FILE" logs -f
}

# Function to stop services
stop_services() {
    print_status "Stopping services..."
    docker-compose -f "$COMPOSE_FILE" down
    print_success "Services stopped"
}

# Function to clean up
cleanup() {
    print_status "Cleaning up..."
    docker-compose -f "$COMPOSE_FILE" down -v --remove-orphans
    docker system prune -f
    print_success "Cleanup completed"
}

# Function to show help
show_help() {
    echo "AI Agent Discovery & Catalog - Build and Launch Script"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  build     Build all Docker images"
    echo "  start     Start all services"
    echo "  stop      Stop all services"
    echo "  restart   Restart all services"
    echo "  status    Show service status"
    echo "  logs      Show service logs"
    echo "  clean     Clean up containers and volumes"
    echo "  help      Show this help message"
    echo ""
    echo "Default action (no command): build and start all services"
    echo ""
    echo "Examples:"
    echo "  $0                    # Build and start all services"
    echo "  $0 build             # Only build images"
    echo "  $0 start             # Only start services"
    echo "  $0 logs              # Show logs"
    echo "  $0 stop              # Stop services"
}

# Main execution
main() {
    case "${1:-}" in
        "build")
            check_requirements
            create_directories
            validate_env
            build_images
            ;;
        "start")
            check_requirements
            start_services
            show_status
            ;;
        "stop")
            stop_services
            ;;
        "restart")
            stop_services
            start_services
            show_status
            ;;
        "status")
            show_status
            ;;
        "logs")
            show_logs
            ;;
        "clean")
            cleanup
            ;;
        "help"|"-h"|"--help")
            show_help
            ;;
        "")
            # Default action: build and start
            check_requirements
            create_directories
            validate_env
            build_images
            start_services
            show_status
            echo ""
            print_success "AI Agent Discovery & Catalog is now running!"
            print_status "Access the application at: http://localhost:3000"
            ;;
        *)
            print_error "Unknown command: $1"
            show_help
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"
