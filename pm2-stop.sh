#!/bin/bash

# PM2 Stop Script for AADC Services
echo "🛑 Stopping AADC Services with PM2..."

# Stop all PM2 processes
pm2 stop all

# Delete all PM2 processes
pm2 delete all

echo "✅ AADC Services stopped!"
