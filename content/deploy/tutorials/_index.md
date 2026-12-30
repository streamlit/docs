---
title: Deployment tutorials
slug: /deploy/tutorials
description: Step-by-step deployment guides for various cloud platforms including Community Cloud, Docker, and Kubernetes.
keywords: deployment, tutorials, docker, kubernetes, cloud, platforms, guides, step-by-step
---

# Deployment tutorials

This sections contains step-by-step guides on how to deploy Streamlit apps to various cloud platforms and services. Streamlit runs anywhere you can run Python 3.11 or later, as one Python process with no build step. To run apps natively inside Snowflake, next to your data and under Snowflake's access controls, see [Streamlit in Snowflake](/deploy/snowflake) and the [Streamlit in Snowflake product page](https://www.snowflake.com/en/product/features/streamlit-in-snowflake/). To let AI assistants such as Claude and ChatGPT, or coding agents such as Claude Code and Snowflake CoCo, use a deployed app as a tool, see [Agent-accessible apps](/develop/concepts/ai-agents/agent-access).

## Checklist for hosts that assign a port

If your hosting platform assigns a port and runs your start command in a shell, use the provided `PORT` environment variable:

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port "$PORT" --server.headless true
```

- Configure the HTTP health check to use `/_stcore/health` on the same port.
- Test a widget interaction through the public URL. A successful HTTP health check does not confirm that the proxy forwards WebSocket connections.
- When testing whether a host idles or sleeps your app, close all browser tabs first. On some hosts, an open browser session can keep the app active.

We have deployment guides for:

<DataSourcesContainer>
<DataSourcesCard href="/deploy/streamlit-community-cloud/get-started">

<Image pure alt="screenshot" src="/images/deploy/streamlit-cloud.png" />

<h5 align="center">Streamlit Community Cloud</h5>

</DataSourcesCard>

<DataSourcesCard href="/deploy/tutorials/docker">

<Image pure alt="screenshot" src="/images/deploy/docker.png" />

<h5 align="center">Docker</h5>

</DataSourcesCard>

<DataSourcesCard href="/deploy/tutorials/kubernetes">

<Image pure alt="screenshot" src="/images/deploy/kubernetes.png" />

<h5 align="center">Kubernetes</h5>

</DataSourcesCard>
</DataSourcesContainer>

While we work on official Streamlit deployment guides for other hosting providers, here are some user-submitted tutorials for different cloud services:

- [Deploy Streamlit on **Google Cloud Run**](https://cloud.google.com/run/docs/quickstarts/build-and-deploy/deploy-python-streamlit-service) (official Google Cloud tutorial).
- [Host Streamlit on **Heroku**](https://towardsdatascience.com/quickly-build-and-deploy-an-application-with-streamlit-988ca08c7e83), by Maarten Grootendorst.
- [Deploy Streamlit on **Ploomber Cloud**](https://docs.cloud.ploomber.io/en/latest/apps/streamlit.html), by Ido Michael.
- [Host Streamlit on **21YunBox**](https://www.21yunbox.com/docs/#/deploy-streamlit), by Toby Lei.
- [Deploy a Streamlit App on **Koyeb**](https://www.koyeb.com/docs/deploy/streamlit), by Justin Ellingwood.
- [Deploy a Streamlit app on **Pethost**](https://pethost.dev/blog/deploy-streamlit-app/), by Pethost.
- [Deploy a GPU-backed Streamlit app on **Runcrate**](https://www.runcrate.ai/docs/integrations/streamlit), by Runcrate.
- [Community-supported deployment wiki](https://discuss.streamlit.io/t/streamlit-deployment-guide-wiki/5099).
