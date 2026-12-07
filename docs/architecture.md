# Project Architecture & Folder Structure

## Architecture Overview

- **Frontend (`frontend/`)**: React.js 18 (Vite), Tailwind CSS (Black `#0A0A0A`, White `#FFFFFF`, Gold `#D4AF37`), Redux Toolkit, Axios with JWT interceptors, Razorpay Checkout.
- **Backend (`app/`)**: Python FastAPI following a clean layered modular architecture (`api/v1/<feature>/` handlers, `routes/v1/` route aggregators, `routes/router_v1.py`, `models/`, `schema/`, `database/`, `core/`, `middleware/`, `services/`, `utils/`, `templates/`).
- **Database (`sql/`)**: PostgreSQL 14+ with `btree_gist` exclusion constraints for zero double-booking, `NUMERIC(10,2)` pricing, `JSONB` AI metadata, `TIMESTAMPTZ`, soft-delete (`deleted_at`), and automated rating aggregation triggers.

## Complete Project Folder Structure

```text
Barbershop/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── websocket_manager.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── admin/             # admin_reports, admin_users, admin_services, admin_barbers, admin_hairstyles, admin_appointments, admin_payments
│   │       ├── barber/            # barber_get_all, barber_get_id, barber_schedule, barber_slots
│   │       ├── booking/           # booking_create, booking_get_my, booking_get_id, booking_reschedule, booking_cancel
│   │       ├── face_analysis/     # face_analyze, face_history, face_get_id, face_delete
│   │       ├── hairstyle/         # hairstyle_get_all, hairstyle_get_id
│   │       ├── login/             # login, jwt_refresh_token, forgot_password, reset_password
│   │       ├── payment/           # payment, transactions
│   │       ├── profile/           # profile_get_by_id, profile_update
│   │       ├── recommendation/    # recommendation_get, recommendation_select, favorite_get_all, favorite_post, favorite_delete
│   │       ├── review/            # review_create, review_get_my, review_get_barber
│   │       ├── service/           # service_get_all, service_quote
│   │       ├── signup/            # signup, logout
│   │       └── virtual_preview/   # preview_generate, preview_get_all, preview_delete
│   ├── core/                      # config.py, razorpay_config.py, script.py
│   ├── database/                  # database.py
│   ├── middleware/                # auth, client_error_logging, cors, logging, rate_limit, trusted_host
│   ├── models/                    # enums + 1 file per SQLAlchemy table (14 tables)
│   ├── routes/
│   │   ├── router_v1.py
│   │   └── v1/                    # auth, face_analysis, hairstyle, recommendation, virtual_preview, service, barber, booking, payment, review, admin
│   ├── schema/                    # 1 file per domain Pydantic schema
│   ├── services/                  # availability_service, booking_service, payment_service, notification_service, email_services
│   ├── templates/                 # pay.html
│   └── utils/                     # AI_model.py, file_utils.py, image_utils.py, hashing.py, jwt_token.py, generate_id.py, logging_setup.py, response.py, validators.py
├── tests/
├── sql/
├── docs/
├── frontend/
├── .env.example
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```
