#!/bin/bash

# MIT-HPI-XBUILDER AWS EC2 Setup Script
# This script sets up the complete system on Ubuntu 22.04

set -e  # Exit on any error

echo "🚀 Starting MIT-HPI-XBUILDER deployment on AWS EC2..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root. Please run as a regular user with sudo privileges."
   exit 1
fi

# Update system packages
print_status "Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install essential packages
print_status "Installing essential packages..."
sudo apt install -y \
    curl \
    wget \
    git \
    unzip \
    software-properties-common \
    apt-transport-https \
    ca-certificates \
    gnupg \
    lsb-release \
    build-essential \
    libssl-dev \
    libffi-dev \
    python3-dev \
    python3-pip \
    python3-venv \
    nginx \
    supervisor \
    htop \
    tree \
    vim \
    nano

# Install Python 3.11
print_status "Installing Python 3.11..."
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3.11-distutils

# Install MongoDB
print_status "Installing MongoDB..."
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt update
sudo apt install -y mongodb-org

# Start and enable MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod

# Install Tesseract OCR
print_status "Installing Tesseract OCR..."
sudo apt install -y tesseract-ocr tesseract-ocr-eng

# Install Poppler for PDF processing
print_status "Installing Poppler..."
sudo apt install -y poppler-utils

# Install Node.js (for any frontend dependencies)
print_status "Installing Node.js..."
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Create application user
print_status "Creating application user..."
sudo useradd -m -s /bin/bash xbuilder || true
sudo usermod -aG sudo xbuilder || true

# Create application directories
print_status "Creating application directories..."
sudo mkdir -p /opt/xbuilder
sudo mkdir -p /var/log/xbuilder
sudo mkdir -p /etc/xbuilder
sudo mkdir -p /var/lib/xbuilder/uploads
sudo mkdir -p /var/lib/xbuilder/outputs

# Set permissions
sudo chown -R xbuilder:xbuilder /opt/xbuilder
sudo chown -R xbuilder:xbuilder /var/log/xbuilder
sudo chown -R xbuilder:xbuilder /var/lib/xbuilder

# Copy application files
print_status "Copying application files..."
sudo cp -r . /opt/xbuilder/
sudo chown -R xbuilder:xbuilder /opt/xbuilder

# Create Python virtual environment
print_status "Creating Python virtual environment..."
cd /opt/xbuilder
sudo -u xbuilder python3.11 -m venv venv
sudo -u xbuilder ./venv/bin/pip install --upgrade pip

# Install Python dependencies
print_status "Installing Python dependencies..."
sudo -u xbuilder ./venv/bin/pip install -r requirements.txt
sudo -u xbuilder ./venv/bin/pip install -r src/extraction/requirements.txt

# Create production configuration
print_status "Creating production configuration..."
sudo tee /etc/xbuilder/config.ini > /dev/null <<EOF
[Database]
website = website_collection
website_gpt = website_gpt_collection
pitch_deck = pitch_deck_collection
web_data = web_data_collection
human_evaluation = human_evaluation_collection

user = 
password = 
uri = mongodb://localhost:27017
port = 27017
db = mithpi_xbuilder
url_export_path = /var/lib/xbuilder/url_export.csv

[Flask]
secret_key = $(openssl rand -hex 32)
upload_folder = /var/lib/xbuilder/uploads/
output_folder = /var/lib/xbuilder/outputs/

[API]
uri = http://localhost:8000
username = mithpi
password = $(openssl rand -base64 32)

[Google]
developer_api_key = AIzaSyBfCPBMnPca0mbonBCETl2NSGsS-yOcuko

[OpenAI]
api_key = 

[Neo4J]
NEO4J_URI = 
NEO4J_USERNAME = 
NEO4J_PASSWORD = 

[Crunchbase]
api_key = 
EOF

# Create systemd service for FastAPI backend
print_status "Creating FastAPI backend service..."
sudo tee /etc/systemd/system/xbuilder-backend.service > /dev/null <<EOF
[Unit]
Description=MIT-HPI-XBUILDER FastAPI Backend
After=network.target mongod.service
Requires=mongod.service

[Service]
Type=exec
User=xbuilder
Group=xbuilder
WorkingDirectory=/opt/xbuilder/src/extraction
Environment=PATH=/opt/xbuilder/venv/bin
ExecStart=/opt/xbuilder/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=xbuilder-backend

[Install]
WantedBy=multi-user.target
EOF

# Create systemd service for Flask frontend
print_status "Creating Flask frontend service..."
sudo tee /etc/systemd/system/xbuilder-frontend.service > /dev/null <<EOF
[Unit]
Description=MIT-HPI-XBUILDER Flask Frontend
After=network.target xbuilder-backend.service
Requires=xbuilder-backend.service

[Service]
Type=exec
User=xbuilder
Group=xbuilder
WorkingDirectory=/opt/xbuilder
Environment=PATH=/opt/xbuilder/venv/bin
ExecStart=/opt/xbuilder/venv/bin/python -m src.app
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=xbuilder-frontend

[Install]
WantedBy=multi-user.target
EOF

# Configure Nginx
print_status "Configuring Nginx..."
sudo tee /etc/nginx/sites-available/xbuilder > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    # Frontend (Flask)
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # Backend API (FastAPI)
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # Static files
    location /static/ {
        alias /opt/xbuilder/src/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Upload and output files
    location /uploads/ {
        alias /var/lib/xbuilder/uploads/;
    }

    location /outputs/ {
        alias /var/lib/xbuilder/outputs/;
    }

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied expired no-cache no-store private must-revalidate auth;
    gzip_types text/plain text/css text/xml text/javascript application/x-javascript application/xml+rss;
}
EOF

# Enable Nginx site
sudo ln -sf /etc/nginx/sites-available/xbuilder /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
sudo nginx -t

# Reload systemd and start services
print_status "Starting services..."
sudo systemctl daemon-reload
sudo systemctl start xbuilder-backend
sudo systemctl start xbuilder-frontend
sudo systemctl restart nginx

# Enable services to start on boot
sudo systemctl enable xbuilder-backend
sudo systemctl enable xbuilder-frontend
sudo systemctl enable nginx

# Create log rotation configuration
print_status "Setting up log rotation..."
sudo tee /etc/logrotate.d/xbuilder > /dev/null <<EOF
/var/log/xbuilder/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 xbuilder xbuilder
    postrotate
        systemctl reload xbuilder-backend xbuilder-frontend
    endscript
}
EOF

# Create backup script
print_status "Creating backup script..."
sudo tee /usr/local/bin/xbuilder-backup > /dev/null <<EOF
#!/bin/bash
BACKUP_DIR="/var/backups/xbuilder"
DATE=\$(date +%Y%m%d_%H%M%S)

mkdir -p \$BACKUP_DIR

# Backup MongoDB
mongodump --db mithpi_xbuilder --out \$BACKUP_DIR/mongodb_\$DATE

# Backup application data
tar -czf \$BACKUP_DIR/app_data_\$DATE.tar.gz /var/lib/xbuilder

# Keep only last 7 days of backups
find \$BACKUP_DIR -type d -mtime +7 -exec rm -rf {} +
find \$BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: \$DATE"
EOF

sudo chmod +x /usr/local/bin/xbuilder-backup

# Create cron job for daily backups
echo "0 2 * * * /usr/local/bin/xbuilder-backup" | sudo crontab -u root -

# Create monitoring script
print_status "Creating monitoring script..."
sudo tee /usr/local/bin/xbuilder-monitor > /dev/null <<EOF
#!/bin/bash
# Simple health check script

check_service() {
    if systemctl is-active --quiet \$1; then
        echo "✅ \$1 is running"
    else
        echo "❌ \$1 is not running"
        systemctl restart \$1
    fi
}

echo "=== XBuilder Health Check ==="
check_service "mongod"
check_service "xbuilder-backend"
check_service "xbuilder-frontend"
check_service "nginx"

# Check disk space
DISK_USAGE=\$(df / | awk 'NR==2 {print \$5}' | sed 's/%//')
if [ \$DISK_USAGE -gt 80 ]; then
    echo "⚠️  Disk usage is high: \$DISK_USAGE%"
fi

# Check memory usage
MEM_USAGE=\$(free | awk 'NR==2{printf "%.0f", \$3*100/\$2}')
if [ \$MEM_USAGE -gt 80 ]; then
    echo "⚠️  Memory usage is high: \$MEM_USAGE%"
fi
EOF

sudo chmod +x /usr/local/bin/xbuilder-monitor

# Set up firewall
print_status "Configuring firewall..."
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable

# Final status check
print_status "Checking service status..."
sleep 5

echo "=== Service Status ==="
sudo systemctl status mongod --no-pager -l
sudo systemctl status xbuilder-backend --no-pager -l
sudo systemctl status xbuilder-frontend --no-pager -l
sudo systemctl status nginx --no-pager -l

# Get public IP
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

print_status "🎉 Deployment completed successfully!"
echo ""
echo "=== Access Information ==="
echo "🌐 Web Application: http://$PUBLIC_IP"
echo "🔧 API Endpoint: http://$PUBLIC_IP/api"
echo "📊 MongoDB: mongodb://localhost:27017/mithpi_xbuilder"
echo ""
echo "=== Login Credentials ==="
echo "Username: mithpi"
echo "Password: Check /etc/xbuilder/config.ini for the generated password"
echo ""
echo "=== Useful Commands ==="
echo "Check status: sudo systemctl status xbuilder-backend xbuilder-frontend"
echo "View logs: sudo journalctl -u xbuilder-backend -f"
echo "Monitor system: /usr/local/bin/xbuilder-monitor"
echo "Backup data: /usr/local/bin/xbuilder-backup"
echo ""
echo "=== Next Steps ==="
echo "1. Update /etc/xbuilder/config.ini with your API keys"
echo "2. Set up SSL certificate with: sudo certbot --nginx -d yourdomain.com"
echo "3. Configure monitoring and alerting"
echo "4. Set up automated backups"
echo ""
print_warning "Remember to update the API password in config.ini and restart services!"








