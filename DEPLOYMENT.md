# CodeArena — Deployment Strategy (Oracle Cloud / AWS)

## Release procedure

Deploy the reviewed revision with its migrations, typed judge, seed modules, production Compose file, Caddyfile and frontend lockfile. A clone of the old `main` commit lacks several of these files. Package the entire candidate before deploying it. [Release audit](PRODUCTION_AUDIT.md)

1. Back up production PostgreSQL and rehearse restoring it to a disposable database. Record the previous application image, SPA build and revision. Restoring a backup after admitting traffic can discard newer submissions.
2. Set the allowed hosts, database and Redis URLs, a strong Django secret, and a strong PostgreSQL password for the self-hosted profile. Use `DEBUG=False`. The frontend defaults to same-origin `/api`. Set `VITE_API_URL` at build time for a separate API origin. Set a working `GEMINI_API_KEY` and optionally `GEMINI_MODEL` to enable live hints.
3. In `frontend/`, run `npm ci` and `npm run build`. At the repository root, validate the Compose configuration with `docker compose -f docker-compose.prod.yml config -q` and build the release images.
4. With traffic gated, start the database and Redis and run `python manage.py migrate --noinput` and `python manage.py load_seed` in the candidate web environment. The production catalog requires seeded, verified problems. Legacy rows and attempts remain in the database.
5. Start the web server, worker, Beat and Caddy. Run `docker compose -f docker-compose.prod.yml exec celery python manage.py verify_problems --all` on the socket-enabled worker. A failed reference causes a nonzero command exit.
6. Through the deployed hostname, check HTTPS, an admin static asset, login across two reloads, sample and custom Run, and one known correct submission per language. Confirm that a failing hidden case shows only its position. Check a real hint with a designated test account if hints are enabled. Monitor pending age, worker failures and database errors as traffic starts.
7. To roll back, gate new submissions, drain or isolate queued work for the candidate version, restore the previous compatible application image and SPA, and verify an existing user and submission. Use a database restore only after accounting for writes made since the backup.

## The requirement that dictates everything
The judge executes **untrusted user code** by spawning sibling Docker containers from the
Celery worker (`docker.from_env()`, socket mounted in `docker-compose.yml`). That means:

- The worker needs a **real Docker daemon** → you need a **VM (IaaS)**. Restricted PaaS
  (Heroku / Render / Vercel / Fargate) can't give arbitrary sibling-container access, so
  they're out for the worker.
- Everything else (Django, Redis, Postgres, static SPA, reverse proxy) is ordinary and can
  live on the same VM for an MVP, or be split out as you scale.

## Recommendation
| | **Oracle Cloud (recommended)** | **AWS (alternative)** |
|---|---|---|
| Compute | Ampere A1 (confirm current capacity and account pricing) | EC2 `t4g.small`/`medium` (ARM); confirm current account pricing |
| Managed PG | OCI PostgreSQL (paid) or self-host on the VM | RDS PostgreSQL (check account pricing) |
| Managed Redis | self-host | ElastiCache (paid) |
| Cost at idle→small | **$0** | ~$15–40/mo after free tier |
| Best when | solo/budget, want a generous free box | you already run on AWS / want managed services + scale |

The original plan favored an Oracle A1 VM on budget grounds. Verify availability, pricing and all three language runtimes on the chosen architecture. The local rehearsal used Linux amd64.

## Architecture
```
                 Internet
                    │  (443, auto-TLS)
             ┌──────▼───────┐
             │    Caddy     │  reverse proxy + Let's Encrypt
             │ serves SPA,  │  /api,/admin,/static → web
             │ proxies API  │
             └──────┬───────┘
          ┌─────────┼───────────────┐
    ┌─────▼─────┐   │          ┌─────▼─────┐   ┌──────────┐
    │  web      │   │          │  beat     │   │  redis   │
    │ gunicorn  │───┼─────────▶│ scheduler │──▶│ broker+  │
    └─────┬─────┘   │          └───────────┘   │ result   │
          │         │                          └────▲─────┘
          │     ┌───▼───────┐  docker.sock           │
          │     │  celery   │────────────────▶ spawns hardened,
          │     │  worker   │  (judge)         network-off sandbox
          │     └───────────┘                  containers per case
          ▼
      Postgres (self-host on VM, or managed RDS/OCI)
```
All of this is defined in **`docker-compose.prod.yml`** + **`deploy/Caddyfile`**.

### MVP (one VM) vs hardened (two VMs)
- **Single VM:** suitable for a controlled rehearsal. Public untrusted submissions share a host failure boundary with the database and web service in this topology.
- **Hardened (recommended once real users submit):** put the **celery worker on its own VM**.
  The worker still needs private database and Redis access to read code and write verdicts.
  Use restricted credentials and network routes. Give the execution host its own failure boundary.

## Security — because we run untrusted code
The sandbox is already hardened in `judge/tasks.py` (non-root `nobody`, `network_disabled`,
`pids_limit`, `nano_cpus`, `mem_limit`, size-capped `exec` tmpfs, real per-case `timeout`).
Deployment adds:
1. **The `docker.sock` mount is root-equivalent on the host.** Mitigate by (a) isolating the
   worker on its own VM, and/or (b) running sandbox containers under **gVisor (`runsc`)** —
   install gVisor on the worker host and add `runtime='runsc'` to `client.containers.run(...)`
   in `_open_container`. This is the single biggest hardening win for a code-execution site.
2. **Firewall:** expose only 80/443 publicly (Caddy). Redis/Postgres/gunicorn stay on the
   private network — never publish 6379/5432/8000 to the internet.
3. **Secrets** live only in `.env` (gitignored; see `.env.example`). Rotate `DJANGO_SECRET_KEY`
   and `GEMINI_API_KEY` for prod.
4. **DEBUG=False** and a correct `DJANGO_ALLOWED_HOSTS` (already read from env).

## Step-by-step — Oracle Cloud
1. **Provision:** OCI console → Compute → Instance → shape **VM.Standard.A1.Flex** (4 OCPU,
   24 GB), Ubuntu 22.04/24.04. Add your SSH key. (If A1 capacity errors, retry or pick another
   availability domain — common on free tier.)
2. **Open ports:** VCN → Security List → ingress rules for TCP **80** and **443** from `0.0.0.0/0`.
   Oracle Ubuntu images also have a host firewall — run:
   `sudo iptables -I INPUT 5 -p tcp -m multiport --dports 80,443 -j ACCEPT && sudo netfilter-persistent save`
3. **DNS:** point `codearena.ninja` + `www` A records at the VM's public IP.
4. **Install Docker + compose plugin:** `curl -fsSL https://get.docker.com | sudo sh` ;
   `sudo usermod -aG docker $USER` ; re-login.
5. **Get the code + env:** `git clone … && cd Codearena-React` ; `cp .env.example .env` and fill
   it in (set `DATABASE_URL` to the self-host form and uncomment the compose `selfhost-db`
   profile, or use a managed PG URL).
6. **Build the frontend:** `cd frontend && npm ci && npm run build && cd ..` (produces
   `frontend/dist`, which Caddy serves).
7. **Launch:**
   `docker compose -f docker-compose.prod.yml --profile selfhost-db up -d --build`
8. **Migrate + seed once:**
   `docker compose -f docker-compose.prod.yml exec web python manage.py migrate`
   `docker compose -f docker-compose.prod.yml exec web python manage.py load_seed`
   `docker compose -f docker-compose.prod.yml exec web python manage.py createsuperuser`
9. **Smoke test the judge** (one per language) on a seeded problem, confirming A/WA/TLE all
   report correctly — this validates the `nobody`/tmpfs/`timeout` sandbox on the real daemon.
10. **Verify publication:** the production API automatically serves verified signature problems. Confirm 63 on a fresh curated install and check that a legacy-only ID is unavailable.

## AWS variant
Same compose, on **EC2 `t4g.small`+** (ARM, Ubuntu) with Docker. Options:
- **Lift-and-shift:** run the whole `docker-compose.prod.yml` on one EC2 box (drop `selfhost-db`
  and point `DATABASE_URL` at **RDS Postgres**, `CELERY_*` at **ElastiCache Redis** if you want
  managed data). Security group: inbound 80/443 only.
- **Scale-out:** web behind an ALB in an Auto Scaling Group; a separate worker ASG with the
  Docker socket (never put the judge on Fargate). Redis→ElastiCache, DB→RDS.
Keep the judge on EC2 regardless — Fargate can't host the sibling-container model.

## Operations
- **Backups:** `pg_dump` on a nightly cron (self-host) or automated RDS snapshots.
- **Logs/monitoring:** `docker compose logs -f`; add a uptime check on `/api/problems/`.
- **Proposed CI:** a future GitHub Actions workflow on push to `main` → SSH to the VM → `git pull`,
  `npm run build`, `docker compose -f docker-compose.prod.yml up -d --build`,
  `… exec web python manage.py migrate`. (Migrations stay a deliberate step, never auto-run.)
- **Quotas:** the daily AI-quota reset runs via the `beat` service (already scheduled).

## Scaling path
1. Split the worker onto its own VM (isolation) + add gVisor.
2. Add worker VMs horizontally (Celery scales by adding workers to the same Redis).
3. Move Postgres → managed (RDS/OCI) and Redis → managed when self-hosting becomes a chore.
4. Put the SPA on object storage + CDN (OCI Object Storage / S3+CloudFront) to offload Caddy.
5. Add the `class-operations` judge harness for the 12 deferred design problems; expand the
   verified core via the LLM auto-verify pass (Phase 4).
