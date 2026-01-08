---
title: Full-Stack Todo App
emoji: ✅
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 8000
---

# Phase II Full-Stack Todo Application

This is a full-stack todo application featuring a Next.js frontend and a Python (FastAPI) backend with Neon PostgreSQL.

## 🛠️ Hugging Face Configuration Fixes
If you are seeing a "Configuration Error," ensure the following:
* **YAML Block**: The metadata at the top of this file (between the `---` lines) is mandatory for Hugging Face.
* **app_port**: This must match the port your Docker container exposes (e.g., `8000`).
* **Filename**: This file must be named exactly `README.md` (case-sensitive).

## 🚀 Features
* **Authentication**: JWT-based sign-up and sign-in.
* **Todo Management**: Full CRUD operations with Neon Serverless PostgreSQL persistence.
* **Responsive Design**: Built with Tailwind CSS for mobile and desktop support.

## 📦 Tech Stack
* **Backend**: Python, FastAPI, SQLModel.
* **Frontend**: Next.js, React, TypeScript.
* **Database**: Neon Serverless PostgreSQL.

## 🛠️ Setup & Deployment

### Environment Variables
**Important**: Do not upload your `.env` files to Hugging Face. Instead, go to **Settings > Variables and Secrets** in your Space and add:
* `DATABASE_URL`: Your Neon PostgreSQL connection string.
* `JWT_SECRET`: A secure key for authentication.

### Docker Deployment
Hugging Face will automatically build your app using the `Dockerfile` in the root. Ensure your `Dockerfile` includes:
```dockerfile
# Must bind to 0.0.0.0 and use the port specified in README.md
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]