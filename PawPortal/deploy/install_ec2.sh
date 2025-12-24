#!/usr/bin/env bash
set -euo pipefail

# Usage: sudo bash deploy/install_ec2.sh

SERVICE_NAME="pawportal"

# Detect runtime user/home (Ubuntu default is 'ubuntu')
RUN_USER="${SUDO_USER:-$(whoami)}"
HOME_DIR="$(eval echo ~${RUN_USER})"
APP_DIR="${HOME_DIR}/PawPortal"
VENV_DIR="${APP_DIR}/venv"

# Create an environment file for systemd (ensures vars are available to service)
cat >/etc/pawportal.env <<'ENVEOF'
PAW_DB_HOST=database-1.cqt6uc8yy3lm.us-east-1.rds.amazonaws.com
PAW_DB_NAME=mysql
PAW_DB_USER=admin
PAW_DB_PASS=CHANGE_ME
PAW_DB_PORT=3306
ENVEOF

if command -v apt &>/dev/null; then
  apt update -y
  DEBIAN_FRONTEND=noninteractive apt install -y python3 python3-venv python3-pip git nginx
elif command -v yum &>/dev/null; then
  yum update -y
  yum install -y python3 python3-venv git nginx
else
  echo "Unsupported OS: install Python3 and Nginx manually" >&2
fi

systemctl enable nginx
systemctl start nginx

cd "$APP_DIR"
python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt

cat >/etc/systemd/system/${SERVICE_NAME}.service <<EOF
[Unit]
Description=PawPortal FastAPI
After=network.target

[Service]
User=${RUN_USER}
WorkingDirectory=${APP_DIR}
EnvironmentFile=/etc/pawportal.env
Environment="PATH=${VENV_DIR}/bin"
ExecStart=${VENV_DIR}/bin/uvicorn backend.api_server:app --host 127.0.0.1 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

cat >/etc/nginx/conf.d/pawportal.conf <<'NGINX'
server {
  listen 80;
  server_name _;
  location / {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
NGINX

nginx -t
systemctl reload nginx

# If UFW exists and is active, allow HTTP
if command -v ufw &>/dev/null; then
  if ufw status | grep -q "Status: active"; then
    ufw allow 'Nginx Full' || ufw allow 80
  fi
fi

systemctl daemon-reload
systemctl enable ${SERVICE_NAME}
systemctl restart ${SERVICE_NAME}
systemctl status ${SERVICE_NAME} | cat

echo "Deployment complete. Test: curl -s http://localhost/health"

