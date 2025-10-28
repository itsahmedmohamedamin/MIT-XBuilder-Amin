# SSH Connection Troubleshooting Guide

## Common SSH Connection Issues and Solutions

### Issue: Connection Timed Out
```
ssh: connect to host 34.228.42.250 port 22: Connection timed out
```

This error typically indicates one of several issues. Let's troubleshoot systematically.

---

## Step 1: Verify EC2 Instance Status

### Check Instance State in AWS Console
1. Go to AWS Console → EC2 → Instances
2. Find your instance with IP `34.228.42.250`
3. Check the **State** column:
   - Should be **"Running"**
   - If it shows "Stopped" or "Stopping", start it first

### Check Instance Details
1. Click on your instance
2. Check **Public IPv4 address** - should match `34.228.42.250`
3. Check **Security Groups** - should have SSH (port 22) open

---

## Step 2: Verify Security Group Configuration

### Check Security Group Rules
1. In EC2 Console, go to **Security Groups**
2. Find your security group (likely `xbuilder-sg`)
3. Click on it and check **Inbound rules**
4. Ensure you have:

| Type | Protocol | Port Range | Source | Description |
|------|----------|------------|--------|-------------|
| SSH | TCP | 22 | **My IP** or **0.0.0.0/0** | SSH access |

### Fix Security Group if Needed
```bash
# If SSH rule is missing or restricted:
# 1. Go to Security Groups in AWS Console
# 2. Select your security group
# 3. Click "Edit inbound rules"
# 4. Add rule:
#    - Type: SSH
#    - Port: 22
#    - Source: My IP (recommended) or 0.0.0.0/0 (less secure)
# 5. Save rules
```

---

## Step 3: Test Network Connectivity

### Test Basic Connectivity
```bash
# Test if the IP is reachable
ping 34.228.42.250

# Test if port 22 is open
telnet 34.228.42.250 22
```

### Alternative: Use nmap (if available)
```bash
# Check if port 22 is open
nmap -p 22 34.228.42.250
```

---

## Step 4: Verify SSH Key and Permissions

### Check Key File Location and Permissions
```bash
# Make sure you're in the right directory
pwd
# Should show: /e/Ideal-Projects/MIT-HPI-XBUILDER

# Check if key file exists
ls -la xbuilder-keypair.pem

# Set correct permissions
chmod 400 xbuilder-keypair.pem

# Verify permissions
ls -la xbuilder-keypair.pem
# Should show: -r--------
```

### Test SSH Key Format
```bash
# Check if key file is valid
file xbuilder-keypair.pem
# Should show: "PEM certificate"

# Check key content (first few lines)
head -5 xbuilder-keypair.pem
# Should start with: -----BEGIN RSA PRIVATE KEY-----
```

---

## Step 5: Try Alternative Connection Methods

### Method 1: Verbose SSH Connection
```bash
# Use verbose mode to see what's happening
ssh -v -i xbuilder-keypair.pem ubuntu@34.228.42.250
```

### Method 2: Specify SSH Options
```bash
# Try with additional SSH options
ssh -o ConnectTimeout=30 -o ServerAliveInterval=60 -i xbuilder-keypair.pem ubuntu@34.228.42.250
```

### Method 3: Use PuTTY (Alternative)
1. Download PuTTY from [putty.org](https://www.putty.org/)
2. Open **PuTTYgen**
3. Load your `xbuilder-keypair.pem` file
4. Save as `xbuilder-keypair.ppk`
5. Open **PuTTY**:
   - Host Name: `34.228.42.250`
   - Port: `22`
   - Connection Type: `SSH`
   - Load your `.ppk` key in Auth section

---

## Step 6: Check AWS Console for Issues

### Verify Instance Status
1. **Instance State**: Should be "Running"
2. **Status Checks**: Should show "2/2 checks passed"
3. **Public IP**: Should be `34.228.42.250`
4. **Security Group**: Should be attached

### Check System Logs
1. In EC2 Console, select your instance
2. Go to **Actions** → **Monitor and troubleshoot** → **Get system log**
3. Look for any error messages during boot

### Check Instance Connect (Alternative)
1. In EC2 Console, select your instance
2. Click **Connect** button
3. Try **EC2 Instance Connect** (if available)
4. This bypasses SSH and connects directly

---

## Step 7: Common Solutions

### Solution 1: Restart the Instance
```bash
# In AWS Console:
# 1. Select your instance
# 2. Actions → Instance State → Restart
# 3. Wait for it to come back online
# 4. Try SSH again
```

### Solution 2: Check Your IP Address
```bash
# Check your current public IP
curl ifconfig.me

# Make sure your IP is allowed in security group
# If your IP changed, update the security group rule
```

### Solution 3: Temporarily Open SSH to All IPs
```bash
# In AWS Console:
# 1. Go to Security Groups
# 2. Edit inbound rules
# 3. Change SSH rule source to: 0.0.0.0/0
# 4. Save and try SSH again
# 5. Remember to restrict it back to your IP later
```

### Solution 4: Check Instance Region
```bash
# Make sure you're in the correct AWS region
# Check the region in the top-right corner of AWS Console
# Should match where you launched the instance
```

---

## Step 8: Advanced Troubleshooting

### Check if Instance is Behind NAT
```bash
# Some instances might be in private subnets
# Check the subnet configuration in AWS Console
# Look for "Public subnet" vs "Private subnet"
```

### Verify VPC Configuration
```bash
# Check if instance is in default VPC
# Go to VPC Console and verify:
# 1. Internet Gateway is attached
# 2. Route table has 0.0.0.0/0 → Internet Gateway
# 3. Subnet is public
```

### Check Instance User Data
```bash
# If you used user data script, check if it's still running
# Go to EC2 Console → Instance → Actions → Monitor and troubleshoot → Get system log
```

---

## Step 9: Alternative Connection Methods

### Method 1: AWS Systems Manager Session Manager
```bash
# If SSH is not working, try Session Manager
# 1. Install AWS CLI
# 2. Configure AWS credentials
# 3. Use Session Manager to connect
aws ssm start-session --target i-your-instance-id
```

### Method 2: EC2 Instance Connect
```bash
# In AWS Console:
# 1. Select your instance
# 2. Click "Connect"
# 3. Choose "EC2 Instance Connect"
# 4. This opens a browser-based terminal
```

### Method 3: Create New Instance
```bash
# If all else fails, create a new instance:
# 1. Launch new instance with same settings
# 2. Use the same security group
# 3. Try connecting to the new instance
```

---

## Step 10: Verify Everything is Working

### Once Connected, Test These Commands
```bash
# Check system status
sudo systemctl status ssh

# Check if SSH service is running
sudo systemctl is-active ssh

# Check SSH configuration
sudo cat /etc/ssh/sshd_config | grep -E "(Port|PermitRootLogin|PasswordAuthentication)"

# Check system resources
htop
df -h
free -h
```

---

## Quick Diagnostic Commands

### Run These Commands to Diagnose
```bash
# 1. Check your current IP
curl ifconfig.me

# 2. Test basic connectivity
ping 34.228.42.250

# 3. Test port 22
telnet 34.228.42.250 22

# 4. Test with verbose SSH
ssh -v -i xbuilder-keypair.pem ubuntu@34.228.42.250

# 5. Check key file
ls -la xbuilder-keypair.pem
file xbuilder-keypair.pem
```

---

## Most Likely Solutions

### 1. Security Group Issue (Most Common)
- SSH port 22 not open
- Source IP not allowed
- **Fix**: Update security group rules

### 2. Instance Not Running
- Instance stopped or starting
- **Fix**: Start instance in AWS Console

### 3. Wrong IP Address
- IP changed after restart
- **Fix**: Check current public IP in AWS Console

### 4. Network Issues
- Firewall blocking connection
- **Fix**: Check local firewall settings

---

## Next Steps After Successful Connection

Once you can connect via SSH:

```bash
# 1. Update the system
sudo apt update && sudo apt upgrade -y

# 2. Install essential packages
sudo apt install -y curl wget git htop tree

# 3. Check system status
sudo systemctl status
htop
df -h

# 4. Proceed with the deployment guide
```

---

## Emergency Contact

If you're still having issues:

1. **Check AWS Status**: [status.aws.amazon.com](https://status.aws.amazon.com/)
2. **AWS Support**: If you have a support plan
3. **Community Forums**: AWS re:Post or Stack Overflow
4. **Documentation**: [AWS EC2 User Guide](https://docs.aws.amazon.com/ec2/)

---

## Summary

The most common causes of SSH connection timeouts are:

1. **Security Group** - SSH port 22 not open
2. **Instance State** - Instance not running
3. **IP Address** - Wrong or changed IP
4. **Network** - Local firewall or network issues

Try the solutions in order, and you should be able to connect successfully!
