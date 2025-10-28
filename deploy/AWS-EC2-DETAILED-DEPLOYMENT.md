# Complete AWS EC2 Deployment Guide for MIT-HPI-XBUILDER

This is a comprehensive, step-by-step guide to deploy your entire MIT-HPI-XBUILDER system on AWS EC2.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [AWS Account Setup](#aws-account-setup)
3. [EC2 Instance Creation](#ec2-instance-creation)
4. [Security Group Configuration](#security-group-configuration)
5. [Connecting to EC2](#connecting-to-ec2)
6. [System Preparation](#system-preparation)
7. [Application Deployment](#application-deployment)
8. [Service Configuration](#service-configuration)
9. [SSL Certificate Setup](#ssl-certificate-setup)
10. [Testing and Verification](#testing-and-verification)
11. [Monitoring and Maintenance](#monitoring-and-maintenance)
12. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Accounts and Services
- AWS Account with billing enabled
- GitHub account (if using Git)
- Domain name (optional, for SSL)
- Basic knowledge of Linux commands
- SSH client (PuTTY for Windows, Terminal for Mac/Linux)

### System Requirements
- **Minimum Instance**: t3.large (2 vCPUs, 8GB RAM)
- **Recommended**: t3.xlarge (4 vCPUs, 16GB RAM)
- **Storage**: 50GB+ EBS volume
- **Network**: Public IP address

---

## AWS Account Setup

### Step 1: Create AWS Account
1. Go to [aws.amazon.com](https://aws.amazon.com)
2. Click "Create an AWS Account"
3. Follow the registration process
4. Verify your email and phone number
5. Add a payment method

### Step 2: Access AWS Console
1. Log in to [AWS Console](https://console.aws.amazon.com)
2. Navigate to EC2 service
3. Select your preferred region (e.g., us-east-1, us-west-2)

### Step 3: Create IAM User (Recommended)
1. Go to IAM service
2. Click "Users" → "Create user"
3. Username: `xbuilder-admin`
4. Attach policies: `AmazonEC2FullAccess`, `AmazonS3FullAccess`
5. Create access keys and download the CSV file

---

## EC2 Instance Creation

### Step 1: Launch EC2 Instance
1. In EC2 Console, click "Launch Instance"
2. **Name**: `MIT-HPI-XBUILDER-Production`

### Step 2: Choose AMI
1. **AMI**: Ubuntu Server 22.04 LTS (Free tier eligible)
2. **Architecture**: 64-bit (x86)

### Step 3: Instance Type
1. **Instance Type**: t3.large (2 vCPUs, 8GB RAM)
2. **Key Pair**: Create new or select existing
3. **Key Pair Name**: `xbuilder-keypair`
4. Download the .pem file and store securely

### Step 4: Network Settings
1. **VPC**: Default VPC
2. **Subnet**: Default subnet
3. **Auto-assign Public IP**: Enable
4. **Security Group**: Create new security group
   - Name: `xbuilder-sg`
   - Description: `Security group for MIT-HPI-XBUILDER`

### Step 5: Security Group Rules
Add the following inbound rules:

| Type | Protocol | Port Range | Source | Description |
|------|----------|------------|--------|-------------|
| SSH | TCP | 22 | My IP | SSH access |
| HTTP | TCP | 80 | 0.0.0.0/0 | Web traffic |
| HTTPS | TCP | 443 | 0.0.0.0/0 | Secure web traffic |
| Custom TCP | TCP | 8000 | 0.0.0.0/0 | FastAPI backend |
| Custom TCP | TCP | 5000 | 0.0.0.0/0 | Flask frontend |

### Step 6: Storage Configuration
1. **Volume Type**: gp3
2. **Size**: 50 GiB
3. **Encryption**: Enable (recommended)

### Step 7: Launch Instance
1. Review all settings
2. Click "Launch Instance"
3. Wait for instance to reach "Running" state
4. Note the **Public IPv4 address**

---

## Security Group Configuration

### Step 1: Verify Security Group
1. Go to EC2 → Security Groups
2. Find `xbuilder-sg`
3. Verify all required ports are open
4. Ensure SSH (22) is restricted to your IP only

### Step 2: Additional Security (Optional)
1. Create a separate security group for database access
2. Restrict MongoDB port (27017) to application servers only
3. Consider using VPC for additional network isolation

---

## Connecting to EC2

### For Windows Users (PuTTY)
1. Download PuTTY and PuTTYgen
2. Convert .pem to .ppk:
   - Open PuTTYgen
   - Load your .pem file
   - Save private key as .ppk
3. Open PuTTY:
   - Host Name: `ubuntu@your-public-ip`
   - Port: 22
   - Connection Type: SSH
   - Load your .ppk key in Auth section

### For Mac/Linux Users (Terminal)
```bash
# Make key file secure
chmod 400 xbuilder-keypair.pem

# Connect to instance
ssh -i xbuilder-keypair.pem ubuntu@your-public-ip
```

### Step 1: Initial Connection Test
```bash
# Test connection
ssh -i xbuilder-keypair.pem ubuntu@your-public-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install essential tools
sudo apt install -y curl wget git vim htop tree
```

---

## System Preparation

### Step 1: Update System
```bash
# Update package lists
sudo apt update

# Upgrade all packages
sudo apt upgrade -y

# Install essential packages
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
    nano \
    ufw
```

### Step 2: Install Python 3.11
```bash
# Add deadsnakes PPA
sudo add-apt-repository ppa:deadsnakes/ppa -y

# Update package lists
sudo apt update

# Install Python 3.11
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3.11-distutils

# Verify installation
python3.11 --version
```

### Step 3: Install MongoDB
```bash
# Import MongoDB public key
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -

# Add MongoDB repository
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

# Update package lists
sudo apt update

# Install MongoDB
sudo apt install -y mongodb-org

# Start and enable MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod

# Verify MongoDB is running
sudo systemctl status mongod
```

### Step 4: Install System Dependencies
```bash
# Install Tesseract OCR
sudo apt install -y tesseract-ocr tesseract-ocr-eng

# Install Poppler for PDF processing
sudo apt install -y poppler-utils

# Install Node.js (for any frontend dependencies)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Verify installations
tesseract --version
pdftoppm -v
node --version
npm --version
```

### Step 5: Configure Firewall
```bash
# Enable UFW
sudo ufw enable

# Allow SSH
sudo ufw allow ssh

# Allow HTTP and HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow application ports
sudo ufw allow 8000/tcp
sudo ufw allow 5000/tcp

# Check status
sudo ufw status
```

---

## Application Deployment

### Step 1: Create Application User
```bash
# Create dedicated user
sudo useradd -m -s /bin/bash xbuilder

# Add to sudo group
sudo usermod -aG sudo xbuilder

# Set password (optional)
sudo passwd xbuilder
```

### Step 2: Create Application Directories
```bash
# Create main application directory
sudo mkdir -p /opt/xbuilder

# Create log directory
sudo mkdir -p /var/log/xbuilder

# Create configuration directory
sudo mkdir -p /etc/xbuilder

# Create data directories
sudo mkdir -p /var/lib/xbuilder/uploads
sudo mkdir -p /var/lib/xbuilder/outputs

# Set ownership
sudo chown -R xbuilder:xbuilder /opt/xbuilder
sudo chown -R xbuilder:xbuilder /var/log/xbuilder
sudo chown -R xbuilder:xbuilder /var/lib/xbuilder
```

### Step 3: Upload Application Code

#### Option A: Using Git (Recommended)
```bash
# Switch to xbuilder user
sudo su - xbuilder

# Clone repository
cd /opt
git clone https://github.com/your-username/MIT-HPI-XBUILDER.git xbuilder

# Or if you have the code locally, upload it
```

#### Option B: Using SCP (if you have code locally)
```bash
# From your local machine
scp -i xbuilder-keypair.pem -r ./MIT-HPI-XBUILDER ubuntu@your-public-ip:/tmp/

# On EC2 instance
sudo mv /tmp/MIT-HPI-XBUILDER/* /opt/xbuilder/
sudo chown -R xbuilder:xbuilder /opt/xbuilder
```

### Step 4: Set Up Python Environment
```bash
# Switch to xbuilder user
sudo su - xbuilder

# Navigate to application directory
cd /opt/xbuilder

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
pip install -r src/extraction/requirements.txt
```

### Step 5: Create Production Configuration
```bash
# Create production config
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

# Set proper permissions
sudo chown xbuilder:xbuilder /etc/xbuilder/config.ini
sudo chmod 600 /etc/xbuilder/config.ini
```

---

## Service Configuration

### Step 1: Create FastAPI Backend Service
```bash
# Create systemd service file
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
Environment=PYTHONPATH=/opt/xbuilder
ExecStart=/opt/xbuilder/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=xbuilder-backend

[Install]
WantedBy=multi-user.target
EOF
```

### Step 2: Create Flask Frontend Service
```bash
# Create systemd service file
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
Environment=PYTHONPATH=/opt/xbuilder
Environment=FLASK_APP=src.app
Environment=FLASK_ENV=production
ExecStart=/opt/xbuilder/venv/bin/python -m src.app
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=xbuilder-frontend

[Install]
WantedBy=multi-user.target
EOF
```

### Step 3: Configure Nginx
```bash
# Create Nginx configuration
sudo tee /etc/nginx/sites-available/xbuilder > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;

    # Frontend (Flask)
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
    }

    # Backend API (FastAPI)
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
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
        expires 1h;
        add_header Cache-Control "public";
    }

    location /outputs/ {
        alias /var/lib/xbuilder/outputs/;
        expires 1h;
        add_header Cache-Control "public";
    }

    # Health check
    location /health {
        access_log off;
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;
}
EOF

# Enable the site
sudo ln -sf /etc/nginx/sites-available/xbuilder /etc/nginx/sites-enabled/

# Remove default site
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
sudo nginx -t

# If test passes, reload Nginx
sudo systemctl reload nginx
```

### Step 4: Start and Enable Services
```bash
# Reload systemd
sudo systemctl daemon-reload

# Start services
sudo systemctl start xbuilder-backend
sudo systemctl start xbuilder-frontend
sudo systemctl restart nginx

# Enable services to start on boot
sudo systemctl enable xbuilder-backend
sudo systemctl enable xbuilder-frontend
sudo systemctl enable nginx
```

---

## SSL Certificate Setup

### Step 1: Install Certbot
```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx
```

### Step 2: Get SSL Certificate (if you have a domain)
```bash
# Replace 'yourdomain.com' with your actual domain
sudo certbot --nginx -d yourdomain.com

# Follow the prompts:
# 1. Enter your email address
# 2. Agree to terms of service
# 3. Choose whether to share email with EFF
# 4. Select redirect option (recommended: redirect HTTP to HTTPS)
```

### Step 3: Test Certificate Renewal
```bash
# Test automatic renewal
sudo certbot renew --dry-run

# Set up automatic renewal (usually already configured)
sudo systemctl status certbot.timer
```

---

## Testing and Verification

### Step 1: Check Service Status
```bash
# Check all services
sudo systemctl status mongod
sudo systemctl status xbuilder-backend
sudo systemctl status xbuilder-frontend
sudo systemctl status nginx

# Check if services are listening on correct ports
sudo netstat -tlnp | grep -E ':(80|443|5000|8000|27017)'
```

### Step 2: Test Endpoints
```bash
# Test backend API
curl -f http://localhost:8000/health

# Test frontend
curl -f http://localhost:5000/

# Test through Nginx
curl -f http://localhost/

# Test from external IP
curl -f http://your-public-ip/
```

### Step 3: Check Logs
```bash
# Check application logs
sudo journalctl -u xbuilder-backend -f
sudo journalctl -u xbuilder-frontend -f

# Check Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Check MongoDB logs
sudo tail -f /var/log/mongodb/mongod.log
```

### Step 4: Test Application Functionality
1. Open browser and navigate to `http://your-public-ip`
2. Try logging in with credentials:
   - Username: `mithpi`
   - Password: Check `/etc/xbuilder/config.ini`
3. Test file upload functionality
4. Test API endpoints

---

## Monitoring and Maintenance

### Step 1: Create Monitoring Script
```bash
# Create monitoring script
sudo tee /usr/local/bin/xbuilder-monitor > /dev/null <<EOF
#!/bin/bash

echo "=== MIT-HPI-XBUILDER Health Check ==="
echo "Date: \$(date)"
echo ""

# Check services
check_service() {
    if systemctl is-active --quiet \$1; then
        echo "✅ \$1 is running"
    else
        echo "❌ \$1 is not running"
        systemctl restart \$1
        echo "🔄 Restarted \$1"
    fi
}

check_service "mongod"
check_service "xbuilder-backend"
check_service "xbuilder-frontend"
check_service "nginx"

echo ""

# Check disk space
DISK_USAGE=\$(df / | awk 'NR==2 {print \$5}' | sed 's/%//')
if [ \$DISK_USAGE -gt 80 ]; then
    echo "⚠️  Disk usage is high: \$DISK_USAGE%"
else
    echo "✅ Disk usage is normal: \$DISK_USAGE%"
fi

# Check memory usage
MEM_USAGE=\$(free | awk 'NR==2{printf "%.0f", \$3*100/\$2}')
if [ \$MEM_USAGE -gt 80 ]; then
    echo "⚠️  Memory usage is high: \$MEM_USAGE%"
else
    echo "✅ Memory usage is normal: \$MEM_USAGE%"
fi

# Check load average
LOAD_AVG=\$(uptime | awk -F'load average:' '{ print \$2 }' | awk '{ print \$1 }' | sed 's/,//')
echo "📊 Load average: \$LOAD_AVG"

echo ""
echo "=== Port Status ==="
netstat -tlnp | grep -E ':(80|443|5000|8000|27017)' | while read line; do
    echo "✅ \$line"
done
EOF

# Make executable
sudo chmod +x /usr/local/bin/xbuilder-monitor

# Test the script
/usr/local/bin/xbuilder-monitor
```

### Step 2: Create Backup Script
```bash
# Create backup script
sudo tee /usr/local/bin/xbuilder-backup > /dev/null <<EOF
#!/bin/bash

BACKUP_DIR="/var/backups/xbuilder"
DATE=\$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p \$BACKUP_DIR

echo "Starting backup: \$DATE"

# Backup MongoDB
echo "Backing up MongoDB..."
mongodump --db mithpi_xbuilder --out \$BACKUP_DIR/mongodb_\$DATE

# Backup application data
echo "Backing up application data..."
tar -czf \$BACKUP_DIR/app_data_\$DATE.tar.gz /var/lib/xbuilder

# Backup configuration
echo "Backing up configuration..."
tar -czf \$BACKUP_DIR/config_\$DATE.tar.gz /etc/xbuilder

# Keep only last 7 days of backups
echo "Cleaning old backups..."
find \$BACKUP_DIR -type d -mtime +7 -exec rm -rf {} + 2>/dev/null
find \$BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: \$DATE"
echo "Backup location: \$BACKUP_DIR"
EOF

# Make executable
sudo chmod +x /usr/local/bin/xbuilder-backup

# Create backup directory
sudo mkdir -p /var/backups/xbuilder
sudo chown xbuilder:xbuilder /var/backups/xbuilder

# Test backup
/usr/local/bin/xbuilder-backup
```

### Step 3: Set Up Log Rotation
```bash
# Create log rotation configuration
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

/var/log/nginx/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 www-data www-data
    postrotate
        systemctl reload nginx
    endscript
}
EOF
```

### Step 4: Set Up Cron Jobs
```bash
# Add cron jobs for regular maintenance
(crontab -l 2>/dev/null; echo "0 2 * * * /usr/local/bin/xbuilder-backup") | crontab -
(crontab -l 2>/dev/null; echo "*/5 * * * * /usr/local/bin/xbuilder-monitor") | crontab -
(crontab -l 2>/dev/null; echo "0 0 * * 0 apt update && apt upgrade -y") | crontab -
```

---

## Troubleshooting

### Common Issues and Solutions

#### 1. Services Not Starting
```bash
# Check service status
sudo systemctl status xbuilder-backend
sudo systemctl status xbuilder-frontend

# Check logs
sudo journalctl -u xbuilder-backend -n 50
sudo journalctl -u xbuilder-frontend -n 50

# Restart services
sudo systemctl restart xbuilder-backend
sudo systemctl restart xbuilder-frontend
```

#### 2. Port Conflicts
```bash
# Check what's using ports
sudo netstat -tlnp | grep -E ':(80|443|5000|8000)'

# Kill processes if needed
sudo fuser -k 8000/tcp
sudo fuser -k 5000/tcp
```

#### 3. Permission Issues
```bash
# Fix ownership
sudo chown -R xbuilder:xbuilder /opt/xbuilder
sudo chown -R xbuilder:xbuilder /var/lib/xbuilder
sudo chown -R xbuilder:xbuilder /var/log/xbuilder

# Fix permissions
sudo chmod -R 755 /opt/xbuilder
sudo chmod -R 755 /var/lib/xbuilder
```

#### 4. MongoDB Connection Issues
```bash
# Check MongoDB status
sudo systemctl status mongod

# Check MongoDB logs
sudo tail -f /var/log/mongodb/mongod.log

# Test MongoDB connection
mongo --eval "db.adminCommand('ismaster')"
```

#### 5. Nginx Configuration Issues
```bash
# Test Nginx configuration
sudo nginx -t

# Check Nginx logs
sudo tail -f /var/log/nginx/error.log

# Reload Nginx
sudo systemctl reload nginx
```

### Performance Optimization

#### 1. Increase File Limits
```bash
# Edit limits.conf
sudo nano /etc/security/limits.conf

# Add these lines:
* soft nofile 65536
* hard nofile 65536
* soft nproc 65536
* hard nproc 65536
```

#### 2. Optimize MongoDB
```bash
# Edit MongoDB configuration
sudo nano /etc/mongod.conf

# Add these settings:
storage:
  wiredTiger:
    engineConfig:
      cacheSizeGB: 2
```

#### 3. Optimize Nginx
```bash
# Edit Nginx configuration
sudo nano /etc/nginx/nginx.conf

# Add these settings in http block:
worker_processes auto;
worker_connections 1024;
keepalive_timeout 65;
client_max_body_size 100M;
```

---

## Security Hardening

### Step 1: Update API Keys
```bash
# Edit configuration
sudo nano /etc/xbuilder/config.ini

# Update with your actual API keys:
# - Google API key
# - OpenAI API key
# - Crunchbase API key
```

### Step 2: Enable MongoDB Authentication
```bash
# Edit MongoDB configuration
sudo nano /etc/mongod.conf

# Add security section:
security:
  authorization: enabled

# Restart MongoDB
sudo systemctl restart mongod

# Create admin user
mongo admin --eval "db.createUser({user: 'admin', pwd: 'your-secure-password', roles: ['userAdminAnyDatabase', 'dbAdminAnyDatabase', 'readWriteAnyDatabase']})"
```

### Step 3: Set Up Fail2Ban
```bash
# Install Fail2Ban
sudo apt install -y fail2ban

# Configure Fail2Ban
sudo tee /etc/fail2ban/jail.local > /dev/null <<EOF
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 3

[sshd]
enabled = true
port = ssh
logpath = /var/log/auth.log
maxretry = 3

[nginx-http-auth]
enabled = true
filter = nginx-http-auth
port = http,https
logpath = /var/log/nginx/error.log
maxretry = 3
EOF

# Start Fail2Ban
sudo systemctl start fail2ban
sudo systemctl enable fail2ban
```

---

## Final Verification

### Step 1: Complete System Test
```bash
# Run comprehensive health check
/usr/local/bin/xbuilder-monitor

# Test all endpoints
curl -f http://your-public-ip/
curl -f http://your-public-ip/api/health
curl -f http://your-public-ip/health

# Check all services
sudo systemctl status mongod xbuilder-backend xbuilder-frontend nginx
```

### Step 2: Performance Test
```bash
# Install Apache Bench for testing
sudo apt install -y apache2-utils

# Test frontend performance
ab -n 100 -c 10 http://your-public-ip/

# Test API performance
ab -n 100 -c 10 http://your-public-ip/api/health
```

### Step 3: Security Test
```bash
# Check open ports
sudo netstat -tlnp

# Verify firewall
sudo ufw status

# Check SSL certificate (if configured)
openssl s_client -connect yourdomain.com:443 -servername yourdomain.com
```

---

## Maintenance Schedule

### Daily Tasks
- Monitor system health with `/usr/local/bin/xbuilder-monitor`
- Check logs for errors
- Verify all services are running

### Weekly Tasks
- Run system updates: `sudo apt update && sudo apt upgrade -y`
- Check disk space and clean up if needed
- Review security logs

### Monthly Tasks
- Update API keys and passwords
- Review and rotate logs
- Test backup and restore procedures
- Security audit and updates

---

## Support and Resources

### Useful Commands Reference
```bash
# Service management
sudo systemctl start|stop|restart|status service-name
sudo systemctl enable|disable service-name

# Log viewing
sudo journalctl -u service-name -f
sudo tail -f /var/log/nginx/access.log

# Process monitoring
htop
ps aux | grep python

# Network monitoring
sudo netstat -tlnp
sudo ss -tlnp

# Disk monitoring
df -h
du -sh /var/lib/xbuilder/*
```

### Emergency Contacts
- AWS Support: [AWS Support Center](https://console.aws.amazon.com/support/)
- MongoDB Documentation: [MongoDB Manual](https://docs.mongodb.com/)
- Nginx Documentation: [Nginx Documentation](https://nginx.org/en/docs/)

---

## Conclusion

Your MIT-HPI-XBUILDER system is now fully deployed on AWS EC2 with:
- ✅ Production-ready configuration
- ✅ SSL/HTTPS support
- ✅ Automated backups
- ✅ Monitoring and logging
- ✅ Security hardening
- ✅ Performance optimization

The system is accessible at `http://your-public-ip` and ready for production use.

**Remember to:**
1. Update API keys in `/etc/xbuilder/config.ini`
2. Set up SSL certificate if you have a domain
3. Configure monitoring and alerting
4. Test all functionality thoroughly
5. Set up regular maintenance procedures

For any issues, refer to the troubleshooting section or check the logs using the provided commands.








