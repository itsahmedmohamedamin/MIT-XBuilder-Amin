# AWS EC2 Deployment Guide - No 504 Errors
## Complete Step-by-Step Guide for MIT-HPI-XBUILDER

### Prerequisites
- AWS Account
- Git Bash or Terminal
- SSH Key Pair

---

## Step 1: Create EC2 Instance

### 1.1 Launch Instance
1. Go to AWS Console → EC2 → Launch Instance
2. **Name**: `xbuilder-instance`
3. **AMI**: Ubuntu Server 22.04 LTS
4. **Instance Type**: t3.medium (2 vCPUs, 4 GB RAM) or larger
5. **Key Pair**: Create new key pair named `xbuilder-keypair`
6. **Security Group**: Create new security group with these rules:

### Inbound Traffic Rules (Incoming)
| Type | Protocol | Port Range | Source | Description |
|------|----------|------------|--------|-------------|
| SSH | TCP | 22 | 0.0.0.0/0 | SSH access for administration |
| HTTP | TCP | 80 | 0.0.0.0/0 | Frontend Application (Flask) |
| HTTPS | TCP | 443 | 0.0.0.0/0 | Secure HTTP traffic |
| Custom TCP | TCP | 8000 | 0.0.0.0/0 | Backend API Service (FastAPI) |
| Custom TCP | TCP | 27017 | 127.0.0.1/32 | MongoDB (Local only) |

### Outbound Traffic Rules (Outgoing)
| Type | Protocol | Port Range | Destination | Description |
|------|----------|------------|-------------|-------------|
| All Traffic | All | All | 0.0.0.0/0 | Allow all outbound traffic |
| HTTP | TCP | 80 | 0.0.0.0/0 | HTTP requests to external APIs |
| HTTPS | TCP | 443 | 0.0.0.0/0 | HTTPS requests to external APIs |
| DNS | TCP/UDP | 53 | 0.0.0.0/0 | DNS resolution |
| NTP | UDP | 123 | 0.0.0.0/0 | Time synchronization |
7. **Storage**: 20 GB minimum
8. Launch instance

### 1.2 Get Instance Details
- Note your **Public IP Address**
- Download the key pair file: `xbuilder-keypair.pem`

---

## Step 2: Connect to Instance

### 2.1 Set Permissions
```bash
# Set correct permissions for key file
chmod 400 xbuilder-keypair.pem
```

### 2.2 Connect via SSH
```bash
# Connect to instance (replace YOUR_IP with actual IP)
ssh -i xbuilder-keypair.pem ubuntu@YOUR_IP
```

---

## Step 3: System Setup

### 3.1 Update System
```bash
# Update system packages
sudo apt update
sudo apt upgrade -y
```

### 3.2 Install Python 3.11.7
```bash
# Install dependencies for Python compilation
sudo apt install -y build-essential zlib1g-dev libncurses5-dev libgdbm-dev libnss3-dev libssl-dev libreadline-dev libffi-dev libsqlite3-dev wget libbz2-dev

# Download and install Python 3.11.7
cd /tmp
wget https://www.python.org/ftp/python/3.11.7/Python-3.11.7.tgz
tar -xf Python-3.11.7.tgz
cd Python-3.11.7

# Configure and compile Python
./configure --enable-optimizations
make -j $(nproc)
sudo make altinstall

# Create symlink for python3.11
sudo ln -sf /usr/local/bin/python3.11 /usr/local/bin/python3
sudo ln -sf /usr/local/bin/pip3.11 /usr/local/bin/pip3

# Verify installation
python3.11 --version
pip3.11 --version
```

### 3.3 Install Other Dependencies
```bash
# Install system dependencies
sudo apt install -y git nginx
sudo apt install -y poppler-utils tesseract-ocr
sudo apt install -y curl wget
```

### 3.4 Install MongoDB
```bash
# Install MongoDB Community Edition
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt update
sudo apt install -y mongodb-org

# Start and enable MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod
```

---

## Step 4: Create User and Setup Project

### 4.1 Create xbuilder User
```bash
# Create xbuilder user
sudo useradd -m -s /bin/bash xbuilder
sudo usermod -aG sudo xbuilder

# Switch to xbuilder user
sudo su - xbuilder
```

### 4.2 Clone Repository
```bash
# Clone repository
cd /opt
sudo git clone https://github.com/norhanmbayomi/MIT-HPI-XBUILDER.git xbuilder
sudo chown -R xbuilder:xbuilder /opt/xbuilder
cd /opt/xbuilder
```

### 4.3 Setup Python Environment
```bash
# Create virtual environment with Python 3.11
python3.11 -m venv venv
source venv/bin/activate

# Verify Python version
python --version

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install -r src/extraction/requirements.txt
```

---

## Step 5: Create Configuration

### 5.1 Create Config File
```bash
# Create config.ini
cat > config.ini << 'EOF'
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
secret_key = mithpi_xbuilder_secret_key_2024
upload_folder = /var/lib/xbuilder/uploads/
output_folder = /var/lib/xbuilder/outputs/

[API]
uri = http://localhost:8000
username = mithpi
password = gTCAmY/iiBT7FGaPxPc8By5thCoXqcQB3HFS1z0BGq4=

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
```

### 5.2 Create Directories
```bash
# Create necessary directories
sudo mkdir -p /var/lib/xbuilder/uploads
sudo mkdir -p /var/lib/xbuilder/outputs
sudo chown -R xbuilder:xbuilder /var/lib/xbuilder
```

---

## Step 6: Configure Nginx for Main Application

### 6.1 Update Nginx Configuration
```bash
# Configure Nginx to handle the main application
cat > /etc/nginx/sites-available/default << 'EOF'
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    
    server_name _;
    
    # Client settings
    client_max_body_size 100M;
    client_body_timeout 3600s;
    client_header_timeout 3600s;
    keepalive_timeout 3600s;
    send_timeout 3600s;
    
    # Proxy settings
    proxy_connect_timeout 3600s;
    proxy_send_timeout 3600s;
    proxy_read_timeout 3600s;
    proxy_buffering off;
    proxy_request_buffering off;
    
    # Main location block - Flask Frontend
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 3600s;
        proxy_send_timeout 3600s;
        proxy_read_timeout 3600s;
        proxy_buffering off;
        proxy_request_buffering off;
    }
    
    # API location block - FastAPI Backend
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 3600s;
        proxy_send_timeout 3600s;
        proxy_read_timeout 3600s;
        proxy_buffering off;
        proxy_request_buffering off;
    }
}
EOF
```

### 6.2 Test and Reload Nginx
```bash
# Test Nginx configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

---

## Step 7: Start Services

### 7.1 Start Backend Service
```bash
# Start FastAPI backend
sudo systemctl start xbuilder-backend
sudo systemctl enable xbuilder-backend
```

### 7.2 Start Frontend Service
```bash
# Start Flask frontend
sudo systemctl start xbuilder-frontend
sudo systemctl enable xbuilder-frontend
```

### 7.3 Start Nginx
```bash
# Start Nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

---

## Step 8: Test Application

### 8.1 Check Service Status
```bash
# Check all services
sudo systemctl status xbuilder-backend
sudo systemctl status xbuilder-frontend
sudo systemctl status nginx
```

### 8.2 Access Application
```bash
# Get your public IP
curl -s http://checkip.amazonaws.com

# Test local access
curl http://localhost
```

### 8.3 View Logs
```bash
# Backend logs
sudo journalctl -u xbuilder-backend -f

# Frontend logs
sudo journalctl -u xbuilder-frontend -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

---

## Step 9: Access Your Application

### 9.1 Public Access
- **Frontend**: `http://YOUR_PUBLIC_IP`
- **Backend API**: `http://YOUR_PUBLIC_IP/api/`

### 9.2 Upload Process
1. Go to `http://YOUR_PUBLIC_IP`
2. Upload your pitch deck PDF
3. Wait for processing (up to 1 hour)
4. View results

---

## Troubleshooting

### Common Issues

#### 1. Services Not Starting
```bash
# Check service status
sudo systemctl status xbuilder-backend
sudo systemctl status xbuilder-frontend

# Check logs
sudo journalctl -u xbuilder-backend -n 50
sudo journalctl -u xbuilder-frontend -n 50
```

#### 2. Permission Issues
```bash
# Fix ownership
sudo chown -R xbuilder:xbuilder /opt/xbuilder
sudo chown -R xbuilder:xbuilder /var/lib/xbuilder
```

#### 3. Port Conflicts
```bash
# Check what's using ports
sudo ss -tlnp | grep :5000
sudo ss -tlnp | grep :8000

# Kill conflicting processes
sudo pkill -f "python.*app"
sudo pkill -f "python.*main"
```

#### 4. Database Issues
```bash
# Check MongoDB status
sudo systemctl status mongod

# Check MongoDB logs
sudo journalctl -u mongod -n 20

# If MongoDB installation fails, try alternative method:
sudo apt install -y mongodb-server mongodb-clients
# OR use Docker:
# sudo apt install -y docker.io
# sudo systemctl start docker
# sudo docker run -d -p 27017:27017 --name mongodb mongo:latest
```

#### 5. Nginx Issues
```bash
# Test Nginx configuration
sudo nginx -t

# Check Nginx status
sudo systemctl status nginx

# Restart Nginx
sudo systemctl restart nginx
```

### Log Locations
- **Backend**: `sudo journalctl -u xbuilder-backend -f`
- **Frontend**: `sudo journalctl -u xbuilder-frontend -f`
- **Nginx Access**: `/var/log/nginx/access.log`
- **Nginx Error**: `/var/log/nginx/error.log`
- **MongoDB**: `sudo journalctl -u mongod -f`

### Performance Monitoring
```bash
# Check system resources
htop

# Check disk usage
df -h

# Check memory usage
free -h

# Check network connections
sudo ss -tlnp
```

---

## Security Group Configuration

### Inbound Traffic Rules (Incoming)
| Type | Protocol | Port Range | Source | Description |
|------|----------|------------|--------|-------------|
| SSH | TCP | 22 | 0.0.0.0/0 | SSH access for administration |
| HTTP | TCP | 80 | 0.0.0.0/0 | Frontend Application (Flask) |
| HTTPS | TCP | 443 | 0.0.0.0/0 | Secure HTTP traffic |
| Custom TCP | TCP | 8000 | 0.0.0.0/0 | Backend API Service (FastAPI) |
| Custom TCP | TCP | 27017 | 127.0.0.1/32 | MongoDB (Local only) |

### Outbound Traffic Rules (Outgoing)
| Type | Protocol | Port Range | Destination | Description |
|------|----------|------------|-------------|-------------|
| All Traffic | All | All | 0.0.0.0/0 | Allow all outbound traffic |
| HTTP | TCP | 80 | 0.0.0.0/0 | HTTP requests to external APIs |
| HTTPS | TCP | 443 | 0.0.0.0/0 | HTTPS requests to external APIs |
| DNS | TCP/UDP | 53 | 0.0.0.0/0 | DNS resolution |
| NTP | UDP | 123 | 0.0.0.0/0 | Time synchronization |

### Traffic Flow Diagram
```
Internet → EC2 Instance
├── Port 22 (SSH) → SSH Access
├── Port 80 (HTTP) → Frontend Application (Flask)
├── Port 443 (HTTPS) → Secure Web Traffic
└── Port 8000 → Backend API Service (FastAPI)

EC2 Instance → Internet
├── Port 80/443 → External API Calls (OpenAI, Google AI)
├── Port 53 → DNS Resolution
└── Port 123 → NTP Time Sync
```

### Security Considerations

#### High Security (Production)
- **SSH (22)**: Restrict to your IP only
- **MongoDB (27017)**: Local only (127.0.0.1/32)
- **Custom Ports**: Consider restricting to specific IPs

#### Medium Security (Development)
- **SSH (22)**: 0.0.0.0/0 (current setup)
- **Web Ports**: 0.0.0.0/0 for testing
- **MongoDB (27017)**: Local only

#### Traffic Patterns
1. **User Upload**: Internet → Port 80 (Flask) → Port 8000 (FastAPI)
2. **API Calls**: Port 8000 → Internet (OpenAI, Google AI)
3. **Database**: Port 8000 → Port 27017 (Local)
4. **File Storage**: Port 8000 → Local filesystem

### Port Usage Summary
- **Port 22**: SSH administration
- **Port 80**: Frontend Application (Flask)
- **Port 443**: HTTPS (optional)
- **Port 8000**: Backend API Service (FastAPI)
- **Port 27017**: MongoDB Database (Local only)

---

## Why This Solution Works

### 1. **No 504 Errors**
- Extended timeouts (3600s = 1 hour)
- Disabled buffering to prevent timeouts
- Direct communication between services

### 2. **Proper Architecture**
- Flask frontend on port 5000
- FastAPI backend on port 8000
- Nginx as reverse proxy
- MongoDB for data storage

### 3. **Security**
- MongoDB only accessible locally
- Proper firewall rules
- Service isolation

### 4. **Monitoring**
- Systemd service management
- Comprehensive logging
- Easy troubleshooting

### 5. **Scalability**
- Can add load balancers
- Can scale services independently
- Easy to add SSL certificates

---

## Next Steps

### 1. **SSL Certificate (Optional)**
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com
```

### 2. **Domain Setup (Optional)**
- Point your domain to the EC2 public IP
- Update security group for HTTPS
- Configure SSL certificate

### 3. **Monitoring Setup (Optional)**
- Install monitoring tools
- Set up alerts
- Configure log rotation

### 4. **Backup Strategy**
- Set up automated backups
- Configure MongoDB backups
- Test restore procedures

---

## Support

If you encounter issues:

1. **Check logs**: `sudo journalctl -u service-name -f`
2. **Check status**: `sudo systemctl status service-name`
3. **Check ports**: `sudo ss -tlnp`
4. **Check Nginx**: `sudo nginx -t`
5. **Check permissions**: `ls -la /opt/xbuilder`

The application should now be accessible at `http://YOUR_PUBLIC_IP` without 504 errors!