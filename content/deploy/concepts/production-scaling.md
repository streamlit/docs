---
title: Scaling and production deployment
slug: /deploy/concepts/production-scaling
description: Size, tune, and horizontally scale Streamlit apps in production with streamlit[performance], background cache refresh, memory budgets, sticky-session load balancing (Nginx, Kubernetes Ingress, AWS ALB), observability, and governance.
keywords: production deployment, scaling streamlit, horizontal scaling, sticky sessions, session affinity, concurrent users, memory budget, maxCacheDataSize, disconnectedSessionTTL, cookieSecret, streamlit performance, uvloop, httptools, nginx, kubernetes ingress, aws alb, observability
---

# Scaling and production deployment

Streamlit runs as a stateful ASGI server on Starlette and Uvicorn. A well-cached, I/O-bound Streamlit process can serve dozens to hundreds of concurrent users on a single container, and you can scale to thousands of concurrent users by running multiple replicas behind a load balancer with **sticky sessions** (session affinity).

This guide covers how to tune a single process, scale horizontally across replicas, and operate Streamlit reliably in production.

## Understand what drives CPU and memory

Actual concurrency per replica depends primarily on your workload rather than framework overhead:

| Workload pattern | Scaling profile | What to optimize first |
| --- | --- | --- |
| **Shared, cached dashboards** (`@st.cache_data` + lightweight filtering) | High concurrency per replica; users share cached data instead of repeating queries | `ttl` + `refresh_mode="background"`, `server.maxCacheDataSize`, `st.dataframe` lazy loading |
| **Heavy per-user state** (large dataframes or uploads stored in `st.session_state`) | Memory grows roughly linearly with active sessions | Keep large datasets in shared `@st.cache_data` or the warehouse; avoid copying big frames into `st.session_state` |
| **CPU-heavy Python or ML inference** (in-process optimization, model scoring, large transforms) | CPU-bound due to Python's GIL; one heavy task can slow down other sessions on the same process | Offload compute to your warehouse, a worker queue, or a separate microservice; scale out replicas |

Before sizing a cluster, measure peak memory and P95 interaction latency under realistic traffic (for example, with [Locust](https://locust.io/) or Playwright against a staging container) and leave at least 30–40% memory headroom for concurrent reruns and Python heap retention.

## Tune a single replica first

Before adding replicas, make sure each process uses CPU, memory, and I/O efficiently:

1. **Install performance server extras:** Install `streamlit[performance]` in your production image to add `uvloop` and `httptools` for faster event-loop and HTTP handling in Uvicorn:

   ```bash
   pip install "streamlit[performance]"
   ```

2. **Avoid cache stampedes with background refresh:** Pair `ttl` with `refresh_mode="background"` on [`@st.cache_data`](/develop/api-reference/caching-and-state/st.cache_data) so an expired cache entry immediately returns the last cached value while one background thread refreshes it—preventing dozens of concurrent users from stalling behind the same slow query.

3. **Set explicit cache budgets:** Caches are unbounded by default. Bound `@st.cache_data` growth using `max_entries`, per-function `max_size` (for example, `max_size="250MB"`), and the process-wide [`server.maxCacheDataSize`](/develop/api-reference/configuration/config.toml#server) setting in `.streamlit/config.toml` (which limits total serialized bytes across in-memory `@st.cache_data` entries—not total Python process RAM or `@st.cache_resource` objects):

   ```toml
   [server]
   maxCacheDataSize = "1gb"
   ```

4. **Minimize rerun scope and overlap I/O:** Combine [`@st.fragment`](/develop/api-reference/execution-flow/st.fragment), keyed fragment reruns (`st.rerun("key")`), `on_change="ignore"`, and `@st.fragment(parallel=True)` (sized via [`runner.parallelMaxWorkers`](/develop/api-reference/configuration/config.toml#runner)) so interactions only execute what changed. See [Controlling reruns](/develop/concepts/architecture/controlling-reruns).

5. **Keep large tables and payloads out of browser RAM:** Let [`st.dataframe`](/develop/api-reference/data/st.dataframe) lazy-load large datasets (automatic above 150,000 rows for compatible in-memory pandas, Polars, and `pyarrow.Table` inputs without `on_select`, `Styler`, or multi-level headers, and above 10,000 rows for Polars `LazyFrame`), or paginate multi-million-row warehouse tables with [`st.pagination`](/develop/api-reference/widgets/st.pagination). Aggregate chart series before sending them to the browser.

6. **Offload long-running jobs:** Never run multi-minute blocking loops directly inside a script rerun. Submit long jobs to a background worker or external queue (Celery, RQ, warehouse async queries) and poll status inside `@st.fragment(run_every="2s")`. See [Multithreading and background tasks](/develop/concepts/design/multithreading#long-running-and-background-tasks).

## Scale horizontally with sticky sessions

Streamlit stores each browser tab's WebSocket session, `st.session_state`, uploaded files, and in-memory media inside the process that accepted the session.

<Important>

**Run one process per replica—do not use multi-worker Uvicorn or Gunicorn on one port.** Starting `uvicorn --workers 4` distributes HTTP requests (uploads, media, reconnects) across random worker processes that do not share session memory. Instead, run **one Streamlit process per container** and scale replicas behind a load balancer with **cookie-based sticky sessions**.

</Important>

### Required settings for multi-replica deployments

1. **Share cookie secrets across all replicas:**
   - If your app uses built-in authentication ([`st.login`](/develop/api-reference/user/st.login)), set the same `cookie_secret` under `[auth]` in your secrets configuration (`auth.cookie_secret` is required for `st.login` and overrides `server.cookieSecret`).
   - For other signed cookies, set the same [`server.cookieSecret`](/develop/api-reference/configuration/config.toml#server) across every replica (for example, via `STREAMLIT_SERVER_COOKIE_SECRET`).
2. **Understand `server.disconnectedSessionTTL`:** By default, Streamlit keeps a disconnected session in memory for **up to `120` seconds** ([`server.disconnectedSessionTTL`](/develop/api-reference/configuration/config.toml#server)), subject to a default 128-session disconnected cache limit (older disconnected sessions can be evicted earlier under high churn). With sticky sessions enabled, a user whose network drops briefly reconnects transparently to the same replica and keeps their `st.session_state`.
3. **Configure WebSocket timeouts and upload limits:** Set proxy read/idle timeouts high enough (for example, `3600s`) so idle WebSocket connections are not dropped prematurely, and match your proxy's maximum request body size to Streamlit's `server.maxUploadSize` (default `200` MB).
4. **Use `/_stcore/health` for health checks:** Point container liveness/readiness probes and load-balancer target health checks at `GET /_stcore/health`.

### Load balancer configuration examples

#### Kubernetes (Traefik `IngressRoute` or Gateway API)

Use a maintained Kubernetes controller that supports persistent cookie-based session affinity, such as [Traefik](https://doc.traefik.io/traefik/) or a [Kubernetes Gateway API](https://gateway-api.sigs.k8s.io/) implementation with `sessionPersistence` cookies (such as Envoy Gateway, Cilium, or NGINX Gateway Fabric). For example, with a Traefik `IngressRoute`:

```yaml
apiVersion: traefik.io/v1alpha1
kind: IngressRoute
metadata:
  name: streamlit-route
spec:
  entryPoints:
    - websecure
  routes:
    - match: Host(`analytics.example.com`)
      kind: Rule
      services:
        - name: streamlit-service
          port: 8501
          sticky:
            cookie:
              name: streamlit_affinity
              httpOnly: true
              secure: true
              sameSite: lax
  tls:
    secretName: analytics-tls
```

<Note>

The community `ingress-nginx` controller was [retired in March 2026](https://github.com/kubernetes/ingress-nginx#ingress-nginx-retirement). If you are maintaining an existing `ingress-nginx` deployment during migration, set `nginx.ingress.kubernetes.io/affinity: "cookie"` together with `nginx.ingress.kubernetes.io/affinity-mode: "persistent"` (so scale-out does not rebalance active sessions) and configure `proxy-read-timeout` / `proxy-send-timeout` for WebSockets.

</Note>

#### Nginx (self-managed reverse proxy)

Open-source Nginx's `ip_hash` provides **IP-based** (not cookie-based) stickiness. It works for simple deployments, but can concentrate users behind a shared corporate NAT or VPN onto a single replica—for enterprise traffic, prefer cookie-based affinity (Traefik, Envoy, AWS ALB, or NGINX Plus). Also raise `client_max_body_size` from Nginx's 1 MiB default to match Streamlit's 200 MB upload limit:

```nginx
upstream streamlit_replicas {
    ip_hash;  # IP-based stickiness; use cookie-based stickiness behind corporate NAT/VPNs
    server 10.0.0.11:8501;
    server 10.0.0.12:8501;
}

server {
    listen 443 ssl;
    server_name analytics.example.com;

    ssl_certificate     /etc/ssl/certs/analytics.example.com.crt;
    ssl_certificate_key /etc/ssl/private/analytics.example.com.key;

    client_max_body_size 200M;

    location / {
        proxy_pass http://streamlit_replicas;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
    }
}
```

#### AWS Application Load Balancer (ALB)

- Enable **Stickiness** on the target group using a **Load balancer generated cookie** (`AWSALB`).
- Configure the target group health check path to `/_stcore/health` with HTTP status `200`.
- Increase the ALB idle timeout (for example, `300`–`3600` seconds) to match your WebSocket session expectations.

## Observability, authentication, and governance

When deploying dozens or hundreds of production apps across an organization, standardize these operational layers once:

- **Error tracking and custom routes:** Wrap your entrypoint with [`st.App`](/develop/api-reference/server/st.app) and pass `on_script_error` to forward uncaught exceptions to Sentry, Datadog, or your logging pipeline. See [ASGI and FastAPI integration](/develop/concepts/architecture/asgi-and-fastapi).
- **Authentication:** Use built-in OpenID Connect sign-in with [`st.login`](/develop/api-reference/user/st.login) and [`st.user`](/develop/api-reference/user/st.user), or sit behind an authenticating reverse proxy and map trusted identity headers with [`server.trustedUserHeaders`](/develop/api-reference/configuration/config.toml#server).
- **Consistent branding and project standards:** Share one org-wide theme across repositories ([Share one brand theme across multiple apps](/develop/tutorials/configuration-and-theming/shared-org-theme)), standardize linting and `AppTest` CI checks ([Project setup](/develop/concepts/design/project-setup)), and install [`streamlit skills`](/develop/api-reference/cli/skills) so coding agents follow your current Streamlit version's best practices.
- **Managed scaling platforms:** If you prefer not to manage containers, load balancers, or auth proxies yourself, managed platforms such as [Streamlit in Snowflake](/deploy/snowflake), Databricks Apps, and Google Cloud Run handle container lifecycle, scaling, and authentication for you.

## Related guides

- [Understanding Streamlit's client-server architecture](/develop/concepts/architecture/architecture)
- [Deploy Streamlit using Docker](/deploy/tutorials/docker)
- [Deploy Streamlit using Kubernetes](/deploy/tutorials/kubernetes)
- [Does Streamlit support the WSGI protocol?](/knowledge-base/deploy/does-streamlit-support-wsgi-protocol)
- [Optimizing app performance](/develop/concepts/design/performance)
