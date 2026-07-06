# 🤝 AI Community Support Navigator

> **A multi-agent AI system that helps users discover community resources — built for the Kaggle × Google AI Agents Capstone (Agents for Good track)**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Offline](https://img.shields.io/badge/Mode-Fully%20Offline-brightgreen.svg)]()
[![Agents](https://img.shields.io/badge/Agents-6%20Specialized-purple.svg)]()

---

## 📖 Overview

The **AI Community Support Navigator** is a humanitarian AI assistant that helps users find community resources such as food banks, shelters, mental health centers, legal aid organizations, employment centers, and more. 

The system uses **6 specialized AI agents** following Google ADK architecture, connected through a **FastMCP server** with **8 tools**, all operating on a **local dataset of 500 organizations** across 10 US cities.

### ✅ Key Features

- **Fully Offline** — No API keys, no external services, no paid subscriptions
- **6 Collaborative Agents** — Intent Analysis → Search → Matching → Guidance → Report
- **MCP Server** — 8 tools for searching, filtering, and exporting resources
- **500 Real Organizations** — Across 10 cities and 10 resource categories
- **Security First** — Input validation, path traversal protection, rate limiting
- **Beautiful UI** — Modern Streamlit interface with agent timeline visualization
- **Docker Ready** — One-command deployment with docker-compose

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND                          │
│  City/Category/Emergency Controls │ Query Input │ Results      │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                    FASTAPI BACKEND                              │
│  POST /query │ GET /status │ GET /resources │ GET /report      │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│              MULTI-AGENT SYSTEM (Google ADK)                    │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │               1. COORDINATOR AGENT                        │  │
│  │    Receives request → Delegates → Merges outputs          │  │
│  └──────────┬───────────┬───────────┬───────────┬───────────┘  │
│             │           │           │           │               │
│  ┌──────────▼──┐ ┌──────▼──────┐ ┌──▼──────┐ ┌─▼──────────┐  │
│  │ 2. INTENT   │ │ 3. SEARCH   │ │4. MATCH │ │ 5. GUIDANCE│  │
│  │ ANALYSIS    │ │ AGENT       │ │ AGENT   │ │ AGENT      │  │
│  │             │ │  ↓ MCP      │ │         │ │            │  │
│  └─────────────┘ └──────┬──────┘ └─────────┘ └────────────┘  │
│                          │                                      │
│  ┌───────────────────────▼──────────────────────────────────┐  │
│  │                 6. REPORT AGENT                           │  │
│  │           Markdown │ CSV │ JSON exports                   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              SHARED MEMORY (Thread-Safe)                  │  │
│  │   Intent │ Results │ Rankings │ Reports │ Timeline        │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                    MCP SERVER (FastMCP)                          │
│                                                                  │
│  search_resources │ filter_city │ filter_category                │
│  find_emergency   │ get_details │ save_report                    │
│  export_csv       │ list_categories                              │
└────────────────────────┬─────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                    DATA LAYER                                    │
│  resources.json (500 orgs) │ reports/ (generated files)         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🤖 Agent Descriptions

| # | Agent | Role | Tools Used |
|---|-------|------|------------|
| 1 | **Coordinator** | Orchestrates the full pipeline, delegates subtasks, merges outputs | — |
| 2 | **Intent Analysis** | Parses natural language → structured intent (city, categories, urgency, needs) | — |
| 3 | **Resource Search** | Searches the database using 5 strategies via MCP tools | `search_resources`, `filter_city`, `filter_category`, `find_emergency_services` |
| 4 | **Matching** | Scores organizations 0-100 using 6 weighted factors | — |
| 5 | **Guidance** | Generates human-readable reasoning and next-step advice | — |
| 6 | **Report** | Creates Markdown, CSV, and JSON reports | `save_report`, `export_csv` |

### How Agents Collaborate

1. User submits: *"I lost my job and need food and rent assistance in Chicago"*
2. **Coordinator** receives the request and delegates to each agent sequentially
3. **Intent Analysis** extracts: city=Chicago, categories=[Employment, Food Bank, Financial Assistance], urgency=medium
4. **Resource Search** calls MCP tools to find matching organizations in Chicago
5. **Matching** scores each candidate (0-100) based on category, services, city, eligibility, emergency, accessibility
6. **Guidance** explains why each resource was recommended and provides action steps
7. **Report** generates downloadable reports in 3 formats
8. **Coordinator** merges all outputs and returns the final result

---

## 🔧 MCP Server

The MCP (Model Context Protocol) server is built with **FastMCP** and exposes 8 tools:

| Tool | Description | Security |
|------|-------------|----------|
| `search_resources(query, limit)` | Full-text search across all fields | Input validation, rate limiting |
| `filter_city(city, limit)` | Filter by city name | Input sanitization |
| `filter_category(category, city, limit)` | Filter by category + optional city | Input validation |
| `find_emergency_services(city, limit)` | Find emergency-flagged resources | Input validation |
| `get_resource_details(resource_id)` | Get details by ID | ID validation |
| `save_report(content, filename)` | Save Markdown report | Path traversal protection, atomic writes |
| `export_csv(resources_list, filename)` | Export to CSV | Path protection, safe writes |
| `list_categories()` | List all categories with counts | Rate limiting |

All tools operate exclusively on local files — **no external APIs are called**.

---

## 🔒 Security Features

| Feature | Implementation |
|---------|---------------|
| **Input Validation** | Regex sanitization, type checking, length limits (500 chars) |
| **Path Traversal Protection** | Reject `..`, absolute paths, null bytes, shell metacharacters |
| **Read-Only Dataset** | `resources.json` is never written to |
| **Safe File Writes** | Atomic write (temp file + rename), allowed directories only |
| **Allowed Directories** | Report output restricted to `reports/` directory |
| **Rate Limiting** | Configurable per-tool rate limiter (200 calls/60s) |
| **Exception Handling** | Try/except with logging at every tool and agent level |
| **Deep Copy Isolation** | Shared memory uses deep copies to prevent mutation |

---

## 📊 Dataset

- **500 organizations** across **10 US cities** and **10 categories**
- Cities: New York, Los Angeles, Chicago, Houston, Phoenix, Philadelphia, San Antonio, San Diego, Dallas, San Jose
- Categories: Food Bank, Shelter, Mental Health, Legal Aid, Employment, Disaster Relief, Senior Support, Youth Programs, Financial Assistance, Blood Donation
- Each entry has 18 fields including services, eligibility, languages, accessibility, emergency status, and coordinates

---

## 🚀 Installation & Running

### Prerequisites

- Python 3.11+
- pip

### Quick Start

```bash
# 1. Clone/navigate to the project
cd community-support-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate dataset (if not present)
python scripts/generate_data.py

# 4. Verify everything works
python verify_run.py

# 5. Launch the Streamlit frontend
streamlit run frontend/app.py
```

### Run the FastAPI backend (optional)

```bash
uvicorn api.main:app --reload --port 8000
# API docs at http://localhost:8000/docs
```

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# Frontend: http://localhost:8501
# API: http://localhost:8000
```

---

## ✅ Verification

Run the verification script to confirm all components work:

```bash
python verify_run.py
```

This verifies:
- ✓ Dataset loads (500 organizations, 10 categories, 10 cities)
- ✓ Shared memory operations (set/get, logging, thread safety)
- ✓ All 8 MCP tools function correctly
- ✓ Security features (input validation, path traversal protection)
- ✓ All 6 agents initialize
- ✓ Full pipeline execution with 3 test queries
- ✓ Report generation (Markdown, CSV, JSON)
- ✓ MCP server module loads

---

## 📁 Project Structure

```
community-support-agent/
├── agents/                          # Multi-agent system
│   ├── __init__.py
│   ├── coordinator.py               # Orchestration agent
│   ├── intent_agent.py              # Intent analysis agent
│   ├── search_agent.py              # Resource search agent (MCP)
│   ├── matching_agent.py            # Scoring & ranking agent
│   ├── guidance_agent.py            # Reasoning & advice agent
│   ├── report_agent.py              # Report generation agent (MCP)
│   └── memory.py                    # Thread-safe shared memory
├── mcp_server/                      # MCP server
│   ├── __init__.py
│   ├── server.py                    # FastMCP server registration
│   └── tools.py                     # 8 MCP tools with security
├── data/
│   └── resources.json               # 500 organizations dataset
├── api/
│   └── main.py                      # FastAPI backend (5 endpoints)
├── frontend/
│   └── app.py                       # Streamlit frontend
├── scripts/
│   └── generate_data.py             # Dataset generator
├── reports/                         # Generated reports (output)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── verify_run.py                    # System verification
└── README.md
```

---

## 🏆 Kaggle Evaluation Criteria

| Criteria | How This Project Satisfies It |
|----------|-------------------------------|
| **Google ADK Multi-Agent System** | 6 specialized agents with orchestration, delegation, and shared memory following ADK patterns |
| **MCP Server** | FastMCP server with 8 registered tools for resource management |
| **Security** | Input validation, path traversal protection, rate limiting, safe file handling, read-only data |
| **Deployability** | Dockerfile + docker-compose.yml for one-command deployment; also runs locally with pip |
| **Agent Skills** | Tool usage via MCP, inter-agent communication, context passing, multi-step reasoning |
| **Agents for Good** | Humanitarian focus: helping users find food banks, shelters, mental health, legal aid, and more |

---

## 🎥 Demo Script (3-5 Minutes)

For the video demonstration:

1. **Show architecture** (30s) — Walk through the README architecture diagram
2. **Run verification** (30s) — `python verify_run.py` to show all checks pass
3. **Launch UI** (15s) — `streamlit run frontend/app.py`
4. **Demo query** (60s) — Enter "I lost my job and need food and rent assistance in Chicago"
5. **Show results** (45s) — Walk through recommendations, scores, reasoning, timeline
6. **Show security** (30s) — Demonstrate input validation and path protection in code
7. **Show MCP tools** (30s) — Walk through `mcp/tools.py` and tool registration
8. **Download report** (15s) — Download and show the generated Markdown report
9. **Docker** (15s) — Show Dockerfile and docker-compose.yml

---

## 📝 License

MIT License — Built for educational purposes as part of the Kaggle × Google AI Agents Capstone.

---

*Made with ❤️ for the Agents for Good track*
