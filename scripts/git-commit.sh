#!/bin/bash

# Git Commit Script for AI Agent Discovery
# This script commits the code to GitHub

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

# Function to check if git is available
check_git() {
    if ! command -v git &> /dev/null; then
        print_error "Git is not installed or not in PATH"
        exit 1
    fi
    print_success "Git is available"
}

# Function to initialize git repository
init_git() {
    if [ ! -d ".git" ]; then
        print_status "Initializing git repository..."
        git init
        print_success "Git repository initialized"
    else
        print_status "Git repository already initialized"
    fi
}

# Function to add remote origin
add_remote() {
    local repo_url="https://github.com/elimentaryadmin/aadc.git"
    
    if git remote get-url origin &> /dev/null; then
        print_status "Remote origin already exists"
    else
        print_status "Adding remote origin: $repo_url"
        git remote add origin "$repo_url"
        print_success "Remote origin added"
    fi
}

# Function to stage files
stage_files() {
    print_status "Staging files..."
    git add .
    print_success "Files staged"
}

# Function to commit changes
commit_changes() {
    local commit_message="Initial commit: AI Agent Discovery & Catalog system

- Complete backend API with FastAPI
- React frontend with Material-UI
- MongoDB integration with auto-initialization
- Redis for caching and message queuing
- Celery for background task processing
- Docker containerization with multi-stage builds
- Comprehensive monitoring and logging
- Discovery scanners for AI agents and models
- Real-time monitoring dashboard
- Production-ready deployment configuration

Features:
- Multi-scanner discovery system
- Real-time monitoring and alerts
- Scalable architecture
- Docker containerization
- Comprehensive API documentation
- Modern React frontend
- MongoDB with optimized indexes
- Celery task queue management
- Prometheus metrics integration
- Grafana dashboards"

    print_status "Committing changes..."
    git commit -m "$commit_message"
    print_success "Changes committed"
}

# Function to push to GitHub
push_to_github() {
    print_status "Pushing to GitHub..."
    git branch -M main
    git push -u origin main
    print_success "Code pushed to GitHub successfully!"
}

# Function to show git status
show_status() {
    print_status "Git status:"
    git status
    echo ""
    print_status "Recent commits:"
    git log --oneline -5
}

# Main function
main() {
    local command=${1:-commit}
    
    case $command in
        "init")
            check_git
            init_git
            add_remote
            ;;
        "commit")
            check_git
            init_git
            add_remote
            stage_files
            commit_changes
            ;;
        "push")
            check_git
            push_to_github
            ;;
        "full")
            check_git
            init_git
            add_remote
            stage_files
            commit_changes
            push_to_github
            ;;
        "status")
            check_git
            show_status
            ;;
        "help"|"-h"|"--help")
            echo "Usage: $0 [command]"
            echo ""
            echo "Commands:"
            echo "  init     Initialize git repository and add remote"
            echo "  commit   Stage files and commit changes"
            echo "  push     Push changes to GitHub"
            echo "  full     Complete workflow: init, commit, and push"
            echo "  status   Show git status and recent commits"
            echo "  help     Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0 full    # Complete workflow"
            echo "  $0 commit  # Just commit changes"
            echo "  $0 push    # Just push to GitHub"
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
