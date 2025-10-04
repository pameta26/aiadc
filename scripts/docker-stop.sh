#!/bin/bash

# Docker Stop Script for AI Agent Discovery
# This script stops the discovery agent services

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

# Function to stop services
stop_services() {
    local mode=${1:-production}
    local compose_file="docker-compose.yml"
    
    if [ "$mode" = "dev" ] || [ "$mode" = "development" ]; then
        compose_file="docker-compose.dev.yml"
        print_status "Stopping development services..."
    else
        print_status "Stopping production services..."
    fi
    
    # Stop services
    docker-compose -f "$compose_file" down
    
    print_success "Services stopped successfully!"
}

# Function to stop and remove volumes
stop_and_clean() {
    local mode=${1:-production}
    local compose_file="docker-compose.yml"
    
    if [ "$mode" = "dev" ] || [ "$mode" = "development" ]; then
        compose_file="docker-compose.dev.yml"
        print_status "Stopping development services and cleaning up..."
    else
        print_status "Stopping production services and cleaning up..."
    fi
    
    # Stop services and remove volumes
    docker-compose -f "$compose_file" down -v
    
    print_success "Services stopped and volumes removed!"
}

# Function to stop and remove everything
stop_and_remove_all() {
    local mode=${1:-production}
    local compose_file="docker-compose.yml"
    
    if [ "$mode" = "dev" ] || [ "$mode" = "development" ]; then
        compose_file="docker-compose.dev.yml"
        print_status "Stopping development services and removing all resources..."
    else
        print_status "Stopping production services and removing all resources..."
    fi
    
    # Stop services, remove volumes, and remove images
    docker-compose -f "$compose_file" down -v --rmi all
    
    print_success "All services stopped and resources removed!"
}

# Function to show running containers
show_status() {
    print_status "Current Docker containers:"
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    
    echo ""
    print_status "Docker Compose services:"
    if [ -f "docker-compose.yml" ]; then
        docker-compose ps
    fi
    
    if [ -f "docker-compose.dev.yml" ]; then
        echo ""
        print_status "Development services:"
        docker-compose -f docker-compose.dev.yml ps
    fi
}

# Main function
main() {
    local command=${1:-stop}
    local mode=${2:-production}
    
    case $command in
        "stop")
            stop_services "$mode"
            ;;
        "clean")
            stop_and_clean "$mode"
            ;;
        "remove")
            stop_and_remove_all "$mode"
            ;;
        "status")
            show_status
            ;;
        "help"|"-h"|"--help")
            echo "Usage: $0 [command] [mode]"
            echo ""
            echo "Commands:"
            echo "  stop     Stop the services (default)"
            echo "  clean    Stop services and remove volumes"
            echo "  remove   Stop services and remove all resources (images, volumes)"
            echo "  status   Show current container status"
            echo "  help     Show this help message"
            echo ""
            echo "Modes:"
            echo "  production  Stop production services (default)"
            echo "  dev         Stop development services"
            echo ""
            echo "Examples:"
            echo "  $0 stop production"
            echo "  $0 clean dev"
            echo "  $0 remove production"
            echo "  $0 status"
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
