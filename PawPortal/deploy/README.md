EC2 deployment (port 80)

1) Copy code to EC2 (Ubuntu)
```bash
scp -r \
"/Users/syed/Downloads/440-Group-27-Fall-2025/Implementation Project/PawPortal" \
ubuntu@EC2_PUBLIC_IP:~
```

2) Open security groups
- EC2 inbound: TCP 22 (your IP), TCP 80 (0.0.0.0/0 or your IP)
- RDS inbound: TCP 3306 from EC2 security group

3) Run installer (as root)
```bash
ssh ubuntu@EC2_PUBLIC_IP
cd ~/PawPortal
sudo bash deploy/install_ec2.sh
```

4) Set DB password
```bash
sudo sed -i 's/PAW_DB_PASS=CHANGE_ME/PAW_DB_PASS=YOUR_SECRET/' /etc/profile.d/pawportal.sh
source /etc/profile.d/pawportal.sh
sudo systemctl restart pawportal
```

5) Validate
```bash
curl -s http://EC2_PUBLIC_IP/health
```

Notes
- Uvicorn listens on 127.0.0.1:8000; Nginx proxies port 80 → 8000.
- App reads DB config from systemd EnvironmentFile /etc/pawportal.env.
- Logs: `journalctl -u pawportal -f`, `sudo tail -f /var/log/nginx/error.log`.

