# AI Social Media Automation Agent

A full-stack, production-ready AI agent that automates the creation and publishing of social media content using LangGraph.

## Tech Stack
- **Backend**: FastAPI, LangGraph, SQLAlchemy (SQLite for local dev, Postgres ready), Redis & Celery (configured).
- **Frontend**: Next.js (App Router), Tailwind CSS, shadcn/ui, TanStack Query.

## Project Structure
- `backend/`: FastAPI application containing LangGraph nodes and REST APIs.
- `frontend/`: Next.js dashboard application for managing campaigns.

## Getting Started

### 1. Backend Setup
1. Navigate to the backend directory: `cd backend`
2. Set up virtual environment and install dependencies (if not done):
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run the FastAPI server:
   ```bash
   uvicorn app.main:app --reload
   ```

### 2. Frontend Setup
1. Navigate to the frontend directory: `cd frontend`
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

### 3. Usage
- Open `http://localhost:3000` to view the dashboard.
- Navigate to **New Campaign** to submit a prompt.
- The LangGraph workflow will execute in the background via the FastAPI backend (`http://localhost:8000`).
