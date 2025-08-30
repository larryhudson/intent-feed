# Deployment Guide: Intent Feed on VPS

This guide covers deploying the Intent Feed Flask application on a personal VPS with Nginx, basic authentication, and systemd for process management.

## Prerequisites

- Ubuntu/Debian VPS with sudo access
- Domain name pointing to your VPS (optional, can use IP)
- SSH access to your server

## Step 1: Server Setup

### Update system packages
```bash
sudo apt update && sudo apt upgrade -y
```

### Install required packages
```bash
sudo apt install -y python3.13 python3.13-venv python3-pip nginx git curl
```

### Install uv (Python package manager)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
```

## Step 2: Create Application User

Create a dedicated user for the application:
```bash
sudo adduser --system --group --home /opt/intent-feed intent-feed
sudo mkdir -p /opt/intent-feed
sudo chown intent-feed:intent-feed /opt/intent-feed
```

## Step 3: Deploy Application

### Clone and setup the application
```bash
sudo -u intent-feed git clone https://github.com/your-username/intent-feed.git /opt/intent-feed/app
cd /opt/intent-feed/app

# Create virtual environment and install dependencies
sudo -u intent-feed uv venv
sudo -u intent-feed uv pip install -e .
```

### Create production environment file
```bash
sudo -u intent-feed tee /opt/intent-feed/app/.env << EOF
SECRET_KEY=$(openssl rand -hex 32)
FLASK_ENV=production
DATABASE_URL=sqlite:///./intent_feed.db
# Add other environment variables as needed
EOF
```

### Create production startup script
```bash
sudo -u intent-feed tee /opt/intent-feed/app/run_production.py << 'EOF'
from intent import create_app
from werkzeug.middleware.proxy_fix import ProxyFix

app = create_app()
# Handle reverse proxy headers properly
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
EOF
```

### Initialize database
```bash
cd /opt/intent-feed/app
sudo -u intent-feed .venv/bin/python -c "from intent.models import create_db_and_tables; create_db_and_tables('sqlite:///./intent_feed.db')"
```

## Step 4: Setup Systemd Service

Create systemd service file:
```bash
sudo tee /etc/systemd/system/intent-feed.service << 'EOF'
[Unit]
Description=Intent Feed Flask Application
After=network.target

[Service]
Type=simple
User=intent-feed
Group=intent-feed
WorkingDirectory=/opt/intent-feed/app
Environment=PATH=/opt/intent-feed/app/.venv/bin
ExecStart=/opt/intent-feed/app/.venv/bin/python run_production.py
Restart=always
RestartSec=3
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable intent-feed
sudo systemctl start intent-feed

# Check status
sudo systemctl status intent-feed
```

## Step 5: Configure Nginx

### Create Nginx site configuration
```bash
sudo tee /etc/nginx/sites-available/intent-feed << 'EOF'
server {
    listen 80;
    server_name your-domain.com;  # Replace with your domain or server IP
    
    # Basic Authentication
    auth_basic "Restricted Access";
    auth_basic_user_file /etc/nginx/.htpasswd;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Handle WebSocket connections if needed
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    # Serve static files directly (if any)
    location /static/ {
        alias /opt/intent-feed/app/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
EOF
```

### Create basic auth credentials
```bash
# Install apache2-utils for htpasswd
sudo apt install -y apache2-utils

# Create username/password (replace 'admin' with your desired username)
sudo htpasswd -c /etc/nginx/.htpasswd admin
```

### Enable the site
```bash
sudo ln -s /etc/nginx/sites-available/intent-feed /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl reload nginx
```

## Step 6: Setup SSL (Optional but Recommended)

Install Certbot for Let's Encrypt:
```bash
sudo apt install -y certbot python3-certbot-nginx

# Get SSL certificate (replace with your domain)
sudo certbot --nginx -d your-domain.com
```

This will automatically update your Nginx configuration to use HTTPS.

## Step 7: Firewall Configuration

Setup UFW firewall:
```bash
sudo ufw enable
sudo ufw allow 'Nginx Full'
sudo ufw allow 'OpenSSH'
sudo ufw status
```

## Step 8: Monitoring and Logs

### View application logs
```bash
# View systemd logs
sudo journalctl -u intent-feed -f

# View Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Restart services
```bash
# Restart application
sudo systemctl restart intent-feed

# Restart Nginx
sudo systemctl restart nginx
```

## Step 9: Deployment Updates

Create a simple deployment script:
```bash
sudo tee /opt/intent-feed/deploy.sh << 'EOF'
#!/bin/bash
set -e

echo "Updating Intent Feed application..."

# Switch to app directory
cd /opt/intent-feed/app

# Pull latest changes
sudo -u intent-feed git pull origin main

# Update dependencies
sudo -u intent-feed uv pip install -e .

# Restart the service
sudo systemctl restart intent-feed

echo "Deployment complete!"
EOF

sudo chmod +x /opt/intent-feed/deploy.sh
```

To deploy updates:
```bash
sudo /opt/intent-feed/deploy.sh
```

## Backup Strategy

Create a backup script for your database:
```bash
sudo tee /opt/intent-feed/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/opt/intent-feed/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
sudo -u intent-feed cp /opt/intent-feed/app/intent_feed.db $BACKUP_DIR/intent_feed_$DATE.db

# Keep only last 7 days of backups
find $BACKUP_DIR -name "intent_feed_*.db" -mtime +7 -delete

echo "Backup completed: intent_feed_$DATE.db"
EOF

sudo chmod +x /opt/intent-feed/backup.sh

# Setup daily backup cron job
echo "0 2 * * * /opt/intent-feed/backup.sh" | sudo crontab -
```

## Security Considerations

1. **Change default passwords**: Update the basic auth credentials regularly
2. **Keep system updated**: Run `sudo apt update && sudo apt upgrade` regularly
3. **Monitor logs**: Check application and Nginx logs for suspicious activity
4. **Firewall**: Only open necessary ports
5. **SSL**: Always use HTTPS in production
6. **Environment variables**: Keep sensitive data in `.env` file with proper permissions

## Troubleshooting

### Service won't start
```bash
sudo systemctl status intent-feed
sudo journalctl -u intent-feed --no-pager
```

### Nginx configuration issues
```bash
sudo nginx -t
sudo systemctl status nginx
```

### Permission issues
```bash
sudo chown -R intent-feed:intent-feed /opt/intent-feed/app
sudo chmod 644 /opt/intent-feed/app/.env
```

## Why Systemd over Supervisor?

Systemd is recommended over supervisor because:
- **Built-in**: Ships with all modern Linux distributions
- **Better logging**: Integrated with journald for centralized logging
- **Dependency management**: Can specify service dependencies
- **Socket activation**: Advanced features like socket-based activation
- **Resource limits**: Built-in cgroup integration for resource management
- **Security**: Advanced security features like sandboxing

Your application is now deployed and will automatically restart on server reboot or if the process crashes.