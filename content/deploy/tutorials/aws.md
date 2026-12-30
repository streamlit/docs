---
title: Deploy Streamlit on Amazon EC2
slug: /deploy/tutorials/aws
description: Deploy a Streamlit app on an Ubuntu Amazon EC2 instance using a Python virtual environment and systemd.
keywords: aws, ec2, amazon, deploy, deployment, ubuntu, systemd, cloud
---

# Deploy Streamlit on Amazon EC2

This guide walks through deploying a Streamlit app on an Ubuntu Amazon EC2 instance and keeping it running with `systemd`.

## Prerequisites

- An [AWS account](https://aws.amazon.com/).
- A Streamlit app (`app.py`) and a `requirements.txt` file in a Git repository.
- An SSH key pair configured in Amazon EC2.

## 1. Launch an EC2 instance

1. Open the **EC2 Console** and select **Launch instances**.
2. Choose **Ubuntu Server 24.04 LTS** and an instance type such as `t3.small`.
3. Select your SSH key pair.
4. Under **Network settings**, allow:
   - **SSH** (TCP port `22`) from your IP address.
   - **Custom TCP** port `8501` (or `443` if placing an Application Load Balancer or Nginx reverse proxy in front).
5. Launch the instance and connect over SSH:

```bash
ssh -i /path/to/key.pem ubuntu@<EC2_PUBLIC_IP>
```

## 2. Install Python and project dependencies

Update packages, create a virtual environment, and install your app's dependencies:

```bash
sudo apt update && sudo apt install -y python3-pip python3-venv git
git clone https://github.com/<your-org>/<your-repo>.git ~/app
cd ~/app
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Run Streamlit as a systemd service

Create `/etc/systemd/system/streamlit.service` so Streamlit starts on boot and keeps running after you disconnect from SSH:

```text
[Unit]
Description=Streamlit App
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/app
ExecStart=/home/ubuntu/app/.venv/bin/python -m streamlit run app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

Reload `systemd` and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now streamlit
sudo systemctl status streamlit
```

Open `http://<EC2_PUBLIC_IP>:8501` in your browser to verify the app is running. For production traffic over HTTPS, place an AWS Application Load Balancer or Nginx reverse proxy with TLS in front of port `8501` and restrict direct access to port `8501` in your security group.
