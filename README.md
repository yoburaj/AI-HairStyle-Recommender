# Atelier Crown — AI-Powered Hairstyle Recommendation & Appointment Booking

Full-stack single-shop barbershop web application powered by **FastAPI**, **PostgreSQL**, **SQLAlchemy 2.0**, **OpenCV + MediaPipe**, **AWS S3**, **Razorpay**, and **React + Redux Toolkit + Tailwind CSS**.

## Documentation & Specifications
- **Database Architecture & Mermaid ER Diagram**: [docs/er_diagram.md](docs/er_diagram.md)
- **Project Architecture & Folder Structure**: [docs/architecture.md](docs/architecture.md)
- **REST API Reference**: [docs/api_design.md](docs/api_design.md)
- **Setup & Deployment Guide**: [docs/deployment.md](docs/deployment.md)
- **SQL Scripts**: [sql/01_schema.sql](sql/01_schema.sql), [sql/02_seed_data.sql](sql/02_seed_data.sql), [sql/03_queries.sql](sql/03_queries.sql)

## Quick Start
1. Initialize PostgreSQL using `sql/01_schema.sql` and `sql/02_seed_data.sql` (or run `docker compose up -d`).
2. Copy `.env.example` to `.env`, configure PostgreSQL, AWS S3, and Razorpay keys, install `requirements.txt`, and start FastAPI:
   ```powershell
   uvicorn app.main:app --reload --port 8000
   ```
3. Install frontend packages and launch React:
   ```powershell
   cd frontend
   npm install
   npm run dev
   ```
4. Explore Swagger API documentation at `http://localhost:8000/docs`.
