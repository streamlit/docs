---
title: Deploy Streamlit on Azure App Service
slug: /deploy/tutorials/azure
description: Deploy a Streamlit app to Azure App Service on Linux using the Azure CLI.
keywords: azure, app service, deploy, deployment, cloud, microsoft, azure cli
---

# Deploy Streamlit on Azure App Service

This guide walks through deploying a Streamlit app to **Azure App Service on Linux** with the Azure CLI. Azure App Service on Linux supports WebSockets by default and installs Python dependencies from `requirements.txt` during deployment.

## Prerequisites

- An [Azure account](https://azure.microsoft.com/) with an active subscription.
- The [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli) installed locally.
- A project directory containing `app.py` and `requirements.txt` (with `streamlit` listed).

## 1. Sign in and create the web app

From your project directory, sign in to Azure and run `az webapp up` to create the resource group, Linux App Service plan, and web app:

```bash
az login
az webapp up \
  --name <unique-app-name> \
  --resource-group streamlit-rg \
  --location eastus \
  --runtime "PYTHON:3.12" \
  --sku B1
```

## 2. Set the Streamlit startup command

Azure App Service routes incoming HTTP and WebSocket requests to port `8000` inside the Linux container by default. Configure the startup command so Streamlit binds to `0.0.0.0:8000`:

```bash
az webapp config set \
  --name <unique-app-name> \
  --resource-group streamlit-rg \
  --startup-file "python -m streamlit run app.py --server.port 8000 --server.address 0.0.0.0 --server.headless true"
```

## 3. Verify the deployment

Open the deployed app in your browser:

```bash
az webapp browse --name <unique-app-name> --resource-group streamlit-rg
```

Your app will be available at `https://<unique-app-name>.azurewebsites.net`. If you need to inspect startup logs while troubleshooting:

```bash
az webapp log tail --name <unique-app-name> --resource-group streamlit-rg
```
