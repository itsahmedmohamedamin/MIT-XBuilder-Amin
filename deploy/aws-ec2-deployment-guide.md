# AWS EC2 Deployment Guide for MIT-HPI-XBUILDER

This guide will help you deploy the complete MIT-HPI-XBUILDER system on AWS EC2.

## System Architecture

The system consists of:
- **Flask Frontend** (Port 5000)
- **FastAPI Backend** (Port 8000) 
- **MongoDB Database** (Port 27017)
- **Nginx Reverse Proxy** (Port 80/443)

## Prerequisites

- AWS Account with EC2 access
- Domain name (optional, for SSL)
- Basic knowledge of Linux commands

## Step 1: Launch EC2 Instance

### Instance Specifications
- **Instance Type**: t3.large or larger (minimum 8GB RAM, 2 vCPUs)
- **AMI**: Ubuntu 22.04 LTS
- **Storage**: 50GB+ EBS volume
- **Security Group**: Allow ports 22, 80, 443, 8000, 5000

### Security Group Rules
```
Inbound Rules:
- SSH (22): Your IP
- HTTP (80): 0.0.0.0/0
- HTTPS (443): 0.0.0.0/0
- Custom TCP (8000): 0.0.0.0/0 (FastAPI)
- Custom TCP (5000): 0.0.0.0/0 (Flask)
```

## Step 2: Connect to Instance

```bash
ssh -i your-key.pem ubuntu@your-ec2-public-ip
```

## Step 3: Run Deployment Script

The deployment script will:
1. Update system packages
2. Install Python 3.11, MongoDB, Nginx
3. Install system dependencies (Tesseract, Poppler)
4. Set up the application
5. Configure services
6. Set up SSL certificates

```bash
# Clone your repository or upload files
git clone https://github.com/your-repo/MIT-HPI-XBUILDER.git
cd MIT-HPI-XBUILDER

# Make deployment script executable
chmod +x deploy/setup-ec2.sh

# Run deployment script
sudo ./deploy/setup-ec2.sh
```

## Step 4: Configure Environment

Update the configuration files for production:

1. **config.ini**: Update database URI and API endpoints
2. **Environment variables**: Set production secrets
3. **Domain configuration**: Update URLs if using custom domain

## Step 5: Start Services

```bash
# Start MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod

# Start FastAPI backend
sudo systemctl start xbuilder-backend
sudo systemctl enable xbuilder-backend

# Start Flask frontend
sudo systemctl start xbuilder-frontend
sudo systemctl enable xbuilder-frontend

# Start Nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

## Step 6: SSL Certificate (Optional)

If you have a domain name:

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com
```

## Monitoring and Maintenance

### Check Service Status
```bash
sudo systemctl status xbuilder-backend
sudo systemctl status xbuilder-frontend
sudo systemctl status mongod
sudo systemctl status nginx
```

### View Logs
```bash
# Application logs
sudo journalctl -u xbuilder-backend -f
sudo journalctl -u xbuilder-frontend -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Backup MongoDB
```bash
# Create backup
mongodump --db mithpi_xbuilder --out /backup/$(date +%Y%m%d)

# Restore backup
mongorestore --db mithpi_xbuilder /backup/20240101/mithpi_xbuilder
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: Check if ports are already in use
2. **Permission issues**: Ensure proper file permissions
3. **Memory issues**: Monitor system resources
4. **Database connection**: Verify MongoDB is running

### Performance Optimization

1. **Enable MongoDB authentication**
2. **Set up Redis for caching**
3. **Configure log rotation**
4. **Set up monitoring with CloudWatch**

## Security Considerations

1. **Firewall**: Use security groups to restrict access
2. **SSL**: Always use HTTPS in production
3. **Authentication**: Enable MongoDB authentication
4. **Updates**: Keep system packages updated
5. **Backups**: Regular automated backups

## Cost Optimization

1. **Instance sizing**: Start with t3.large, scale as needed
2. **Storage**: Use GP3 EBS volumes
3. **Reserved instances**: For long-term usage
4. **Auto-scaling**: Set up based on demand

## Next Steps

1. Set up monitoring and alerting
2. Configure automated backups
3. Set up CI/CD pipeline
4. Implement load balancing for high availability
5. Set up staging environment








