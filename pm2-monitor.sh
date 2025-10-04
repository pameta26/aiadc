#!/bin/bash

# PM2 Monitor Script for AADC Services
echo "📊 AADC Services Status with PM2..."

# Show PM2 status
pm2 status

echo ""
echo "📋 Recent logs:"
pm2 logs --lines 20

echo ""
echo "🔧 Available commands:"
echo "  pm2 status          - Show process status"
echo "  pm2 logs            - Show all logs"
echo "  pm2 logs aadc-backend - Show backend logs only"
echo "  pm2 logs aadc-frontend - Show frontend logs only"
echo "  pm2 restart all     - Restart all services"
echo "  pm2 restart aadc-backend - Restart backend only"
echo "  pm2 restart aadc-frontend - Restart frontend only"
echo "  pm2 stop all        - Stop all services"
echo "  pm2 monit           - Open PM2 monitoring dashboard"
