# Pixieset-style Django Backend

Production-oriented Django REST Framework backend for a lean client gallery platform.

## Stack

- Django + Django REST Framework
- PostgreSQL metadata database
- Cloudflare R2 private object storage through S3-compatible APIs
- Celery + Redis background jobs
- JWT authentication with `djangorestframework-simplejwt`
- OpenAPI docs with `drf-spectacular`
- Railway deployment target

## Original Quality Rule

Uploaded originals are stored unchanged in R2 under:

`users/{user_id}/collections/{collection_id}/originals/{media_id}.{ext}`

Preview, thumbnail, and ZIP export objects are separate keys. Original single downloads and original ZIP jobs always read `MediaAsset.original_file_key`; they do not use preview or thumbnail keys and do not recompress or resize originals.

## Local Setup

1. Create a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Create `.env` from `.env.example` and provide PostgreSQL, Redis, and Cloudflare R2 values.

3. Run migrations.

```bash
python manage.py makemigrations
python manage.py migrate
```

4. Create an admin user.

```bash
python manage.py createsuperuser
```

5. Start Django.

```bash
python manage.py runserver
```

6. Start Celery in another shell.

```bash
celery -A config worker -l info
```

## API

- Base API path: `/api/v1/`
- OpenAPI schema: `/api/schema/`
- Swagger UI: `/api/docs/`

Owner/admin endpoints require JWT bearer auth. Public gallery endpoints use signed gallery session tokens via `X-Gallery-Session` where collection visibility requires it.

## Email With Resend

The backend uses Resend's HTTPS API through a Django email backend. This works on Railway plans where outbound SMTP is disabled. Create a Resend API key, verify the sending domain, then set these variables on both the web and worker services:

```bash
FRONTEND_URL=https://your-frontend-domain.com
EMAIL_BACKEND=apps.notifications.backends.EmailBackend
RESEND_API_KEY=re_xxxxxxxxx
DEFAULT_FROM_EMAIL="Droptop <no-reply@yourdomain.com>"
```

`RESEND_API_URL` and `RESEND_API_TIMEOUT_SECONDS` are optional. Local development defaults to Django's console email backend unless `EMAIL_BACKEND` is explicitly set. SMTP settings remain available when `EMAIL_BACKEND` is explicitly changed to Django's SMTP backend.

## Payments With Paystack

Droptop creates the Basic, Plus, and Pro monthly plans in Paystack automatically. Checkout is initialized by Django and redirects to Paystack's hosted Checkout, so no Paystack public key is needed in Next.js. Keep both Paystack values on the Railway backend and worker services; neither value belongs in the frontend:

```bash
PAYSTACK_SECRET_KEY=sk_test_xxxxx
PAYSTACK_WEBHOOK_SECRET=whsec_xxxxx
REGIONAL_PRICING_PROXY_SECRET=use-the-same-random-secret-as-the-frontend
```

Use test values until checkout, renewal, cancellation, and failed-payment behavior have been accepted. Replace both with live-mode values for production. Configure the Paystack webhook destination as:

```text
https://<your-railway-backend-domain>/api/v1/billing/webhooks/paystack/
```

The webhook handler validates the timestamped `Paystack-Signature` header and supports the legacy `x-paystack-signature` during Paystack's transition. It stores each delivery before queueing work, ignores duplicate deliveries, and retries unprocessed events through Celery Beat.

The hosted checkout callback is:

```text
https://<your-frontend-domain>/billing/callback
```

`FRONTEND_URL` must match that frontend origin. Initial payments are also verified directly with Paystack before access is granted; browser callback parameters are never trusted on their own.

Enable these payment channels in the Paystack Dashboard before the live test:

- **Cards** and **Google Pay** under payment-channel preferences. Google Pay runs on Paystack's card channel and appears automatically on eligible devices.
- **Apple Pay** under Developers > Apple Pay. Accept the platform terms. Because Droptop redirects to Paystack-hosted Checkout, Droptop does not render an Apple Pay button or require a Paystack public/domain key in the frontend.
- **M-Pesa** for the Kenyan integration.
- **International payments** for USD card and wallet checkout.

The backend restricts each initialized transaction to its expected provider channels and checks the successful transaction's reference, amount, currency, region and actual channel before applying storage benefits. International USD Checkout allows card and Apple Pay; Google Pay is surfaced by Paystack inside the card flow. Kenyan KES Checkout allows card, Apple Pay and M-Pesa, with Google Pay surfaced inside the card flow on eligible devices. M-Pesa is KES-only.

Regional prices are fixed plan records, not currency conversions. Requests from Kenya use KES plans with M-Pesa. Because Paystack mobile-money authorizations are not reusable, Kenyan renewals are verified monthly M-Pesa payments; USD card and wallet subscriptions continue to renew through Paystack-managed plans. Set `REGIONAL_PRICING_PROXY_SECRET` to the same strong value on the frontend and backend so the Vercel-detected country can be forwarded to Railway without trusting a browser-provided country value. Existing subscriptions remain pinned to their stored billing region, amount, currency, plan identifier and quota.

## Railway

Set the environment variables from `.env.example` in Railway. The backend uses
the Docker image's default start command:

```bash
sh ./start.sh
```

Run a separate Railway worker service for Celery. The worker script also runs the
periodic export cleanup scheduler; run exactly one worker service with `--beat`:

```bash
sh ./worker.sh
```

Set the Celery worker service's Railway **Config File Path** to
`/railway.worker.toml`; the backend service continues to use `/railway.toml`.

The production defaults use one Gunicorn worker and one Celery child process to
bound idle and peak memory. Increase `WEB_CONCURRENCY` or
`CELERY_WORKER_CONCURRENCY` only after checking Railway metrics. Configure the
backend and worker with Railway's private `DATABASE_URL` and `REDIS_URL`
reference variables (hosts should end in `.railway.internal`), not public URLs.

In Railway, also verify that the production environment has one replica per
service, remove unused PR/staging environments, and configure usage alerts and a
hard spending limit under Workspace settings.
