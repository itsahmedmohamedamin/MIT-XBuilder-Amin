# Complete AWS EC2 Deployment Guide for MIT-HPI-XBUILDER (Git Bash Edition)

This is a comprehensive, step-by-step guide to deploy your entire MIT-HPI-XBUILDER system on AWS EC2 using Git Bash on Windows.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Windows Setup](#windows-setup)
3. [AWS Account Setup](#aws-account-setup)
4. [EC2 Instance Creation](#ec2-instance-creation)
5. [Git Bash Connection](#git-bash-connection)
6. [System Preparation](#system-preparation)
7. [Application Deployment](#application-deployment)
8. [Service Configuration](#service-configuration)
9. [SSL Certificate Setup](#ssl-certificate-setup)
10. [Testing and Verification](#testing-and-verification)
11. [Monitoring and Maintenance](#monitoring-and-maintenance)
12. [Windows-Specific Tips](#windows-specific-tips)

---

## Prerequisites

### Required Software on Windows
- **Git for Windows** (includes Git Bash) - [Download here](https://git-scm.com/download/win)
- **PuTTY** (for SSH key conversion) - [Download here](https://www.putty.org/)
- **AWS CLI** (optional but recommended) - [Download here](https://aws.amazon.com/cli/)
- **VS Code** (recommended for file editing) - [Download here](https://code.visualstudio.com/)

### Required Accounts
- AWS Account with billing enabled
- GitHub account
- Domain name (optional, for SSL)

### System Requirements
- **Minimum Instance**: t3.large (2 vCPUs, 8GB RAM)
- **Recommended**: t3.xlarge (4 vCPUs, 16GB RAM)
- **Storage**: 50GB+ EBS volume

---

## Windows Setup

### Step 1: Install Git for Windows
1. Download Git for Windows from [git-scm.com](https://git-scm.com/download/win)
2. Run the installer with default settings
3. **Important**: Select "Use Git Bash and additional Unix commands from the Command Prompt"
4. Complete the installation

### Step 2: Install PuTTY
1. Download PuTTY from [putty.org](https://www.putty.org/)
2. Install with default settings
3. This will be used to convert .pem files to .ppk format

### Step 3: Install AWS CLI (Optional)
```bash
# Open Git Bash and run:
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```

### Step 4: Configure Git Bash
```bash
# Open Git Bash and configure Git
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Set up SSH agent (for key management)
eval $(ssh-agent -s)
```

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
2. **Key Pair**: Create new
3. **Key Pair Name**: `xbuilder-keypair`
4. **Key Pair Type**: RSA
5. **Private Key Format**: .pem
6. Download the .pem file to your Windows machine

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

## Git Bash Connection

### Step 1: Prepare SSH Key
```bash
# Open Git Bash and navigate to your Downloads folder
cd ~/Downloads

# Make the .pem file secure (Git Bash handles this automatically)
chmod 400 xbuilder-keypair.pem

# Test connection
ssh -i xbuilder-keypair.pem ubuntu@YOUR_PUBLIC_IP
```

### Step 2: Alternative - Convert to PuTTY Format
If you prefer using PuTTY:

1. Open **PuTTYgen**
2. Click "Load" and select your `xbuilder-keypair.pem` file
3. Click "Save private key" and save as `xbuilder-keypair.ppk`
4. Use PuTTY to connect with the .ppk file

### Step 3: Create SSH Config (Optional)
```bash
# Create SSH config for easier connection
mkdir -p ~/.ssh
cat >> ~/.ssh/config << EOF
Host xbuilder-ec2
    HostName YOUR_PUBLIC_IP
    User ubuntu
    IdentityFile ~/Downloads/xbuilder-keypair.pem
    ServerAliveInterval 60
    ServerAliveCountMax 3
EOF

# Now you can connect with just:
ssh xbuilder-ec2
```

### Step 4: Test Connection
```bash
# Connect to your EC2 instance
ssh -i ~/Downloads/xbuilder-keypair.pem ubuntu@YOUR_PUBLIC_IP

# You should see the Ubuntu welcome message
# If successful, you're connected to your EC2 instance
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

# Clone repository (replace with your actual repository URL)
cd /opt
git clone https://github.com/your-username/MIT-HPI-XBUILDER.git xbuilder

# Exit back to ubuntu user
exit
```

#### Option B: Using SCP from Windows Git Bash
```bash
# From your Windows Git Bash, navigate to your project directory
cd /e/Ideal-Projects/MIT-HPI-XBUILDER

# Upload the entire project to EC2
scp -i ~/Downloads/xbuilder-keypair.pem -r . ubuntu@YOUR_PUBLIC_IP:/tmp/xbuilder-upload

# On EC2 instance, move the files
sudo mv /tmp/xbuilder-upload/* /opt/xbuilder/
sudo chown -R xbuilder:xbuilder /opt/xbuilder
```

#### Option C: Using rsync (Most Efficient)
```bash
# From your Windows Git Bash, navigate to your project directory
cd /e/Ideal-Projects/MIT-HPI-XBUILDER

# Sync files to EC2 (excludes .git, node_modules, etc.)
rsync -avz --exclude='.git' --exclude='__pycache__' --exclude='*.pyc' --exclude='venv' -e "ssh -i ~/Downloads/xbuilder-keypair.pem" . ubuntu@YOUR_PUBLIC_IP:/tmp/xbuilder-upload

# On EC2 instance, move the files
sudo mv /tmp/xbuilder-upload/* /opt/xbuilder/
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

# Exit back to ubuntu user
exit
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
curl -f http://YOUR_PUBLIC_IP/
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
1. Open browser and navigate to `http://YOUR_PUBLIC_IP`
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

## Windows-Specific Tips

### Git Bash Shortcuts and Tips

#### 1. File Path Handling
```bash
# Windows paths in Git Bash
cd /e/Ideal-Projects/MIT-HPI-XBUILDER  # Instead of E:\Ideal-Projects\MIT-HPI-XBUILDER

# Copy files from Windows to EC2
scp -i ~/Downloads/xbuilder-keypair.pem /e/Ideal-Projects/MIT-HPI-XBUILDER/config.ini ubuntu@YOUR_PUBLIC_IP:/tmp/
```

#### 2. SSH Key Management
```bash
# Add SSH key to agent
ssh-add ~/Downloads/xbuilder-keypair.pem

# Create SSH config for easier connection
cat >> ~/.ssh/config << EOF
Host xbuilder-ec2
    HostName YOUR_PUBLIC_IP
    User ubuntu
    IdentityFile ~/Downloads/xbuilder-keypair.pem
    ServerAliveInterval 60
    ServerAliveCountMax 3
EOF
```

#### 3. File Transfer Commands
```bash
# Upload single file
scp -i ~/Downloads/xbuilder-keypair.pem localfile.txt ubuntu@YOUR_PUBLIC_IP:/remote/path/

# Upload directory
scp -i ~/Downloads/xbuilder-keypair.pem -r localdir/ ubuntu@YOUR_PUBLIC_IP:/remote/path/

# Download file from EC2
scp -i ~/Downloads/xbuilder-keypair.pem ubuntu@YOUR_PUBLIC_IP:/remote/file.txt ./

# Sync directories (most efficient)
rsync -avz --exclude='.git' --exclude='__pycache__' -e "ssh -i ~/Downloads/xbuilder-keypair.pem" ./ ubuntu@YOUR_PUBLIC_IP:/opt/xbuilder/
```

#### 4. Port Forwarding (for local testing)
```bash
# Forward EC2 ports to local machine
ssh -i ~/Downloads/xbuilder-keypair.pem -L 8000:localhost:8000 -L 5000:localhost:5000 ubuntu@YOUR_PUBLIC_IP

# Then access locally:
# http://localhost:5000 (Frontend)
# http://localhost:8000 (Backend API)
```

#### 5. VS Code Remote Development
1. Install "Remote - SSH" extension in VS Code
2. Add SSH config entry (as shown above)
3. Connect to EC2 through VS Code
4. Edit files directly on the server

### Windows-Specific Troubleshooting

#### 1. Permission Issues with .pem File
```bash
# If you get permission errors, try:
chmod 400 ~/Downloads/xbuilder-keypair.pem

# Or copy to .ssh directory
cp ~/Downloads/xbuilder-keypair.pem ~/.ssh/
chmod 400 ~/.ssh/xbuilder-keypair.pem
```

#### 2. Line Ending Issues
```bash
# Convert Windows line endings to Unix
dos2unix filename.txt

# Or use Git to handle line endings
git config --global core.autocrlf false
```

#### 3. Network Issues
```bash
# Test connectivity
ping YOUR_PUBLIC_IP

# Test SSH connection
ssh -v -i ~/Downloads/xbuilder-keypair.pem ubuntu@YOUR_PUBLIC_IP

# Check if ports are accessible
telnet YOUR_PUBLIC_IP 22
telnet YOUR_PUBLIC_IP 80
```

---

## Quick Reference Commands

### Connection Commands
```bash
# Connect to EC2
ssh -i ~/Downloads/xbuilder-keypair.pem ubuntu@YOUR_PUBLIC_IP

# Connect with SSH config
ssh xbuilder-ec2

# Port forwarding
ssh -i ~/Downloads/xbuilder-keypair.pem -L 8000:localhost:8000 ubuntu@YOUR_PUBLIC_IP
```

### File Transfer Commands
```bash
# Upload project
rsync -avz --exclude='.git' -e "ssh -i ~/Downloads/xbuilder-keypair.pem" ./ ubuntu@YOUR_PUBLIC_IP:/opt/xbuilder/

# Download logs
scp -i ~/Downloads/xbuilder-keypair.pem ubuntu@YOUR_PUBLIC_IP:/var/log/nginx/error.log ./

# Upload single file
scp -i ~/Downloads/xbuilder-keypair.pem config.ini ubuntu@YOUR_PUBLIC_IP:/etc/xbuilder/
```

### Service Management Commands
```bash
# Check service status
sudo systemctl status xbuilder-backend xbuilder-frontend

# Restart services
sudo systemctl restart xbuilder-backend xbuilder-frontend

# View logs
sudo journalctl -u xbuilder-backend -f
sudo journalctl -u xbuilder-frontend -f

# Monitor system
/usr/local/bin/xbuilder-monitor
```

### Application Testing Commands
```bash
# Test endpoints
curl -f http://YOUR_PUBLIC_IP/
curl -f http://YOUR_PUBLIC_IP/api/health

# Check ports
sudo netstat -tlnp | grep -E ':(80|443|5000|8000)'

# Test MongoDB
mongo --eval "db.adminCommand('ismaster')"
```

---

## Final Verification Checklist

### ✅ Pre-Deployment
- [ ] AWS account created and configured
- [ ] EC2 instance launched with correct specifications
- [ ] Security groups configured properly
- [ ] SSH key downloaded and secured
- [ ] Git Bash installed and configured

### ✅ System Setup
- [ ] Connected to EC2 via SSH
- [ ] System updated and essential packages installed
- [ ] Python 3.11 installed
- [ ] MongoDB installed and running
- [ ] Tesseract and Poppler installed
- [ ] Firewall configured

### ✅ Application Deployment
- [ ] Application code uploaded to EC2
- [ ] Python virtual environment created
- [ ] Dependencies installed
- [ ] Production configuration created
- [ ] Systemd services configured
- [ ] Nginx configured and running

### ✅ Testing
- [ ] All services running
- [ ] Web interface accessible
- [ ] API endpoints responding
- [ ] File upload functionality working
- [ ] Database connections working
- [ ] Logs being generated properly

### ✅ Security & Maintenance
- [ ] SSL certificate installed (if domain available)
- [ ] Monitoring scripts created
- [ ] Backup scripts configured
- [ ] Log rotation set up
- [ ] Cron jobs configured
- [ ] Firewall rules verified

---

## Support and Resources

### Useful Links
- [Git for Windows Documentation](https://git-scm.com/docs)
- [AWS EC2 Documentation](https://docs.aws.amazon.com/ec2/)
- [Ubuntu Server Guide](https://ubuntu.com/server/docs)
- [Nginx Documentation](https://nginx.org/en/docs/)

### Emergency Commands
```bash
# Emergency restart all services
sudo systemctl restart mongod xbuilder-backend xbuilder-frontend nginx

# Check system resources
htop
df -h
free -h

# View recent logs
sudo journalctl -u xbuilder-backend --since "1 hour ago"
sudo journalctl -u xbuilder-frontend --since "1 hour ago"

# Emergency backup
/usr/local/bin/xbuilder-backup
```

---

## Conclusion

Your MIT-HPI-XBUILDER system is now fully deployed on AWS EC2 using Git Bash! The system includes:

- ✅ Production-ready configuration
- ✅ SSL/HTTPS support
- ✅ Automated backups and monitoring
- ✅ Security hardening
- ✅ Performance optimization
- ✅ Windows/Git Bash optimized workflow

**Access your application at:** `http://YOUR_PUBLIC_IP`

**Login credentials:**
- Username: `mithpi`
- Password: Check `/etc/xbuilder/config.ini`

**Next steps:**
1. Update API keys in `/etc/xbuilder/config.ini`
2. Set up SSL certificate if you have a domain
3. Configure monitoring and alerting
4. Test all functionality thoroughly
5. Set up regular maintenance procedures

The deployment is optimized for Windows users with Git Bash, making it easy to manage and maintain your system from your Windows development environment.







