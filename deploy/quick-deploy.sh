#!/bin/bash

# Quick deployment script for AWS EC2
# This script provides a streamlined deployment process

set -e

echo "🚀 MIT-HPI-XBUILDER Quick Deploy to AWS EC2"
echo "============================================="

# Check if running on EC2
if ! curl -s http://169.254.169.254/latest/meta-data/instance-id > /dev/null 2>&1; then
    echo "❌ This script should be run on an AWS EC2 instance"
    exit 1
fi

# Get instance metadata
INSTANCE_ID=$(curl -s http://169.254.169.254/latest/meta-data/instance-id)
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)
REGION=$(curl -s http://169.254.169.254/latest/meta-data/placement/region)

echo "📍 Instance ID: $INSTANCE_ID"
echo "🌐 Public IP: $PUBLIC_IP"
echo "🗺️  Region: $REGION"
echo ""

# Check if deployment script exists
if [ ! -f "deploy/setup-ec2.sh" ]; then
    echo "❌ Deployment script not found. Please ensure you're in the project root directory."
    exit 1
fi

# Make deployment script executable
chmod +x deploy/setup-ec2.sh

# Ask for confirmation
read -p "🤔 Do you want to proceed with the deployment? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Deployment cancelled."
    exit 1
fi

# Run the deployment
echo "🚀 Starting deployment..."
sudo ./deploy/setup-ec2.sh

# Wait for services to start
echo "⏳ Waiting for services to start..."
sleep 30

# Check service status
echo "🔍 Checking service status..."
sudo systemctl status mongod --no-pager -l | head -10
sudo systemctl status xbuilder-backend --no-pager -l | head -10
sudo systemctl status xbuilder-frontend --no-pager -l | head -10
sudo systemctl status nginx --no-pager -l | head -10

# Test endpoints
echo "🧪 Testing endpoints..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend API is responding"
else
    echo "❌ Backend API is not responding"
fi

if curl -f http://localhost:5000/ > /dev/null 2>&1; then
    echo "✅ Frontend is responding"
else
    echo "❌ Frontend is not responding"
fi

if curl -f http://localhost/ > /dev/null 2>&1; then
    echo "✅ Nginx is responding"
else
    echo "❌ Nginx is not responding"
fi

echo ""
echo "🎉 Deployment completed!"
echo ""
echo "=== Access Information ==="
echo "🌐 Web Application: http://$PUBLIC_IP"
echo "🔧 API Endpoint: http://$PUBLIC_IP/api"
echo "📊 MongoDB: mongodb://localhost:27017/mithpi_xbuilder"
echo ""
echo "=== Login Credentials ==="
echo "Username: mithpi"
echo "Password: Check /etc/xbuilder/config.ini"
echo ""
echo "=== Next Steps ==="
echo "1. Update API keys in /etc/xbuilder/config.ini"
echo "2. Set up SSL certificate with: sudo certbot --nginx -d yourdomain.com"
echo "3. Configure monitoring and backups"
echo ""
echo "=== Useful Commands ==="
echo "Check status: sudo systemctl status xbuilder-backend xbuilder-frontend"
echo "View logs: sudo journalctl -u xbuilder-backend -f"
echo "Monitor: /usr/local/bin/xbuilder-monitor"
echo "Backup: /usr/local/bin/xbuilder-backup"








