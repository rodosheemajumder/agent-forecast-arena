# 🎯 Agent Forecast Arena

### A Platform for Evaluating AI Forecasting Agents

> A full-stack platform that compares a direct LLM agent with a multi-agent debate workflow, using probability forecasts, retrieval and statistical evaluation.

## 🌐 Live Demo
- **Web App:** YOUR_RENDER_URL

> Note: On a free server, the first request after a period of inactivity may be slow.

## 📸 Screenshots

### Login
![Login](docs/screenshots/login.png)

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Confidence and Calibration
![Charts](docs/screenshots/charts.png)

### Insights
![Insights](docs/screenshots/insights.png)

### Live Forecast
![Forecast](docs/screenshots/forecast.png)

### Real Manifold Questions
![Manifold](docs/screenshots/manifold.png)

## 📌 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [System Architecture](#system-architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Deployment](#deployment)
- [API Documentation](#api-documentation)
- [Data Sources](#data-sources)
- [Limitations](#limitations)

## Overview
Agent Forecast Arena asks AI agents yes/no questions and records the probability each one gives. Resolved questions are then used to score the agents.

- **Direct agent:** reads the evidence and estimates a probability.
- **Debate agent:** argues for yes and for no, then judges both.
- **Evaluation:** Brier score, accuracy, calibration and bootstrap intervals.

## Features
- Sign up and log in
- Live forecasts with evidence and arguments for both sides
- Wikipedia retrieval with pgvector
- PostgreSQL job queue with retries
- C++ multithreaded bootstrap
- Charts for error, accuracy, confidence and calibration

## System Architecture
```text
React + TypeScript
        |
     FastAPI ---- LangGraph agents ---- Ollama / Groq
        |
PostgreSQL + pgvector ---- Job worker ---- C++ bootstrap
```

**Brier score** (lower is better): mean of (probability - outcome)²

## Tech Stack
| Layer | Tools |
|---|---|
| Front end | React, TypeScript, Vite, Recharts |
| Back end | Python, FastAPI, LangGraph |
| Database | PostgreSQL, pgvector |
| Models | Ollama (local), Groq (hosted) |
| Performance | C++, pybind11 |
| DevOps | Docker, Render, Neon |

## Project Structure
```text
agent-forecast-arena/
├── backend/        API, agents, worker, statistics
├── frontend/       React app
├── engine/         C++ bootstrap
├── db/             SQL schema
├── data/           Article CSV
├── Dockerfile
└── docker-compose.yml
```

## Getting Started
Requires Python 3.12, Node.js, Docker and Ollama. Commands are for macOS.

```bash
git clone https://github.com/YOUR_USERNAME/agent-forecast-arena.git
cd agent-forecast-arena
cp .env.example .env      # set SECRET_KEY in .env
docker compose up -d --wait
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
ollama pull llama3.2:3b
cd backend && uvicorn app.main:app --reload
```

In a second terminal:
```bash
cd frontend && npm install && npm run dev
```

Open http://localhost:5173.

## Deployment
Deploy the Dockerfile on Render with a Neon database. Set `DATABASE_URL`, `SECRET_KEY`, `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL`.

## API Documentation
| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/signup` | Create an account |
| POST | `/api/login` | Get a token |
| GET | `/api/stats?source=` | Dashboard data (`synthetic` or `manifold`) |
| POST | `/api/ask` | Get a live forecast |

The last two need the token in the `Authorization` header.

## Data Sources
- **Synthetic:** 20,000 generated questions to demonstrate database scale.
- **Manifold:** resolved public prediction market questions.
- **Wikipedia:** evidence for live forecasts.

## Limitations
- Synthetic results are not research findings.
- Historical Manifold questions currently have no dated evidence.
- A model may already know some past outcomes.