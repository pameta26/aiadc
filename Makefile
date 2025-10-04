# Makefile for AI Agent Discovery Docker Management

.PHONY: help build start stop clean dev prod monitoring logs status

# Default target
help:
	@echo "AI Agent Discovery Docker Management"
	@echo "===================================="
	@echo ""
	@echo "Available commands:"
	@echo "  build       Build all Docker images"
	@echo "  start       Start production services"
	@echo "  dev         Start development services"
	@echo "  stop        Stop all services"
	@echo "  clean       Stop services and remove volumes"
	@echo "  remove      Stop services and remove all resources"
	@echo "  monitoring  Start services with monitoring stack"
	@echo "  logs        Show logs for all services"
	@echo "  status      Show status of all containers"
	@echo "  help        Show this help message"
	@echo ""
	@echo "Examples:"
	@echo "  make build"
	@echo "  make start"
	@echo "  make dev"
	@echo "  make stop"
	@echo "  make clean"

# Build all Docker images
build:
	@echo "Building Docker images..."
	@./scripts/docker-build.sh

# Start production services
start:
	@echo "Starting production services..."
	@./scripts/docker-start.sh start production

# Start development services
dev:
	@echo "Starting development services..."
	@./scripts/docker-start.sh start dev

# Start with monitoring
monitoring:
	@echo "Starting services with monitoring..."
	@./scripts/docker-start.sh monitoring production

# Stop all services
stop:
	@echo "Stopping services..."
	@./scripts/docker-stop.sh stop production

# Clean up (stop and remove volumes)
clean:
	@echo "Cleaning up services and volumes..."
	@./scripts/docker-stop.sh clean production

# Remove everything
remove:
	@echo "Removing all services and resources..."
	@./scripts/docker-stop.sh remove production

# Show logs
logs:
	@echo "Showing logs for all services..."
	@docker-compose logs -f

# Show development logs
logs-dev:
	@echo "Showing logs for development services..."
	@docker-compose -f docker-compose.dev.yml logs -f

# Show status
status:
	@echo "Showing container status..."
	@./scripts/docker-stop.sh status

# Quick development setup
dev-setup: build dev
	@echo "Development environment ready!"
	@echo "Frontend: http://localhost:3001"
	@echo "Backend: http://localhost:8006/api/v1"
	@echo "Flower: http://localhost:5556"

# Quick production setup
prod-setup: build start
	@echo "Production environment ready!"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend: http://localhost:8005/api/v1"
	@echo "Flower: http://localhost:5555"

# Restart services
restart: stop start

# Restart development services
restart-dev: stop-dev dev

# Stop development services
stop-dev:
	@echo "Stopping development services..."
	@./scripts/docker-stop.sh stop dev

# Clean development
clean-dev:
	@echo "Cleaning development services..."
	@./scripts/docker-stop.sh clean dev

# Show backend logs only
logs-backend:
	@docker-compose logs -f backend

# Show frontend logs only
logs-frontend:
	@docker-compose logs -f frontend

# Show celery logs only
logs-celery:
	@docker-compose logs -f celery-worker

# Show MongoDB logs only
logs-mongodb:
	@docker-compose logs -f mongodb

# Enter backend container
shell-backend:
	@docker exec -it aadc-backend bash

# Enter frontend container
shell-frontend:
	@docker exec -it aadc-frontend sh

# Enter MongoDB container
shell-mongodb:
	@docker exec -it aadc-mongodb mongosh

# Check health
health:
	@echo "Checking service health..."
	@docker-compose ps
	@echo ""
	@echo "Health checks:"
	@curl -s http://localhost:8005/health || echo "Backend not responding"
	@curl -s http://localhost:3000/health || echo "Frontend not responding"

# Update and restart
update: build restart
	@echo "Services updated and restarted!"

# Full reset (remove everything and start fresh)
reset: remove build start
	@echo "Full reset completed!"
