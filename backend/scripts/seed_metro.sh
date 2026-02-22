#!/bin/bash

# Metro station seeding script for Qulayjoy project
# This script provides easy commands to seed Tashkent metro station data

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

show_usage() {
    echo "🚇 Metro Station Seeding Script"
    echo ""
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  hardcoded     Seed using hardcoded station data (offline, fast)"
    echo "  osm           Seed using OpenStreetMap data (online, comprehensive)"
    echo "  demo          Run demo showing both commands"
    echo "  help          Show this help message"
    echo ""
    echo "Options:"
    echo "  --dry-run     Show what would be created without saving to database"
    echo "  --force       Force recreation of existing metro stations"
    echo "  --city-name   Specify city name (default: Tashkent)"
    echo ""
    echo "Examples:"
    echo "  $0 hardcoded                    # Seed with hardcoded data"
    echo "  $0 hardcoded --dry-run          # Preview hardcoded data"
    echo "  $0 osm --force                  # Fetch from OSM and force update"
    echo "  $0 demo                         # Run interactive demo"
}

check_docker() {
    if ! command -v docker-compose &> /dev/null; then
        print_error "docker-compose not found! Please install Docker Compose."
        exit 1
    fi
}

run_command() {
    local cmd="$1"
    shift
    print_info "Running: python manage.py $cmd $*"
    docker-compose exec web python manage.py "$cmd" "$@"
}

run_hardcoded() {
    local opts="$*"
    print_info "Seeding metro stations with hardcoded data..."
    run_command "seed_metro_hardcoded" $opts
    print_success "Hardcoded seeding completed!"
}

run_osm() {
    local opts="$*"
    print_info "Seeding metro stations from OpenStreetMap..."
    run_command "seed_metro_stations" $opts
    print_success "OSM seeding completed!"
}

run_demo() {
    print_info "Running metro station seeding demo..."
    docker-compose exec web python /app/scripts/seed_metro_demo.py
}

# Main script logic
main() {
    case "${1:-help}" in
        "hardcoded")
            check_docker
            shift
            run_hardcoded "$@"
            ;;
        "osm")
            check_docker
            shift
            run_osm "$@"
            ;;
        "demo")
            check_docker
            run_demo
            ;;
        "help"|"--help"|"-h")
            show_usage
            ;;
        *)
            print_error "Unknown command: $1"
            echo ""
            show_usage
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"

