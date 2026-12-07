# Setup & Production Deployment Guide

## 1. Prerequisites
- PostgreSQL 14+ (with `pgcrypto` and `btree_gist` extensions)
- Python 3.12+
- Node.js 20+ & npm
- AWS S3 Bucket (private bucket, AES-256 encryption, CORS configured for frontend)
- Razorpay Account (`RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`)

## 2. Database Initialization
```powershell
createdb -U postgres barbershop_ai
psql -U postgres -d barbershop_ai -f sql/01_schema.sql
psql -U postgres -d barbershop_ai -f sql/02_seed_data.sql
```

## 3. Backend Setup (FastAPI + OpenCV + MediaPipe)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env with PostgreSQL, JWT secret, AWS S3, and Razorpay keys
uvicorn app.main:app --reload --port 8000
```
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

## 4. Frontend Setup (React + Redux Toolkit + Tailwind CSS)
```powershell
cd frontend
npm install
npm run dev
```
Production build:
```powershell
cd frontend
npm run build
```

## 5. Docker Compose Deployment
```powershell
Copy-Item .env.example .env
docker compose up --build -d
```
PostgreSQL automatically runs `sql/01_schema.sql` and `sql/02_seed_data.sql` on first boot.

## 6. Production Security Checklist
1. Set `APP_ENV=production` and `STORAGE_BACKEND=s3` in `.env`.
2. Use a 64+ character `JWT_SECRET_KEY` and configure HTTPS/TLS at your reverse proxy (Nginx / ALB).
3. Keep S3 objects private; the backend serves time-limited presigned URLs via `StorageService.get_access_url`.
4. Configure Razorpay webhook URL to `https://your-domain.com/api/v1/payments/webhook` and set `RAZORPAY_WEBHOOK_SECRET`.
5. Never disable `verify_hmac_signature` or the PostgreSQL `excl_no_overlapping_barber_bookings` constraint.
