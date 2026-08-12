# AI-Powered Customer Complaint Management System (Aivoa.ai Internship Assignment)

An AI-powered pharmaceutical customer complaint management system prototype built for **Aivoa.ai AI Product Engineer internship assignment**.

The system automates complaint intake, structured data extraction, conversational partial updates, and AI Copilot risk triage for pharmaceutical manufacturing QMS workflows.

> [!NOTE]
> **Groq Model Compatibility Note**: The original assignment specified `gemma2-9b-it`. At implementation time, Groq decommissioned `gemma2-9b-it` (returning API error `model_decommissioned`). Consequently, the application runs on **`llama-3.3-70b-versatile`** as the active supported Groq production model. Model selection remains fully configurable via `LLM_MODEL` in `.env`.

---

## Key Features & Demonstrated Workflows

1. **Conversational & Document Intake**:
   - Paste unstructured customer complaints or upload pharmaceutical complaint PDF documents.
   - Automatically parses text and populates the **"Log Customer Complaint"** form.
2. **Conversational Partial Update Engine (Core Requirement)**:
   - Make single or multi-field natural language corrections (e.g. *"Change the quantity to 3000 kg."* or *"Actually, the customer is Zenith Pharma."*).
   - The system generates a structured JSON patch modifying **ONLY** explicitly requested fields.
   - **Unrelated fields remain 100% untouched** (verified via unit test assertions).
3. **AI Copilot Risk Assessment**:
   - Automated pharmaceutical risk classification (**LOW**, **MEDIUM**, **HIGH**), confidence score, risk factors, missing info checklist, and QA recommended triage steps.
   - Factual complaint fields are kept strictly decoupled from advisory AI assessment outputs.
4. **PostgreSQL Persistence**:
   - Complete database CRUD operations for complaints and risk assessments.

---

## Tech Stack

- **Frontend**: React, Redux Toolkit, Google Inter font, Custom QMS Dark/Light Theme, Lucide Icons.
- **Backend**: Python 3.14, FastAPI, SQLAlchemy, Pydantic v2.
- **AI & Orchestration**: LangGraph, Groq API (`llama-3.3-70b-versatile`), Isolated LLM Provider Service.
- **Document Processing**: `pypdf`, `reportlab` (sample PDF generation).
- **Database**: PostgreSQL (`aivoa_db`), SQLite (testing fallback).
- **Testing**: `pytest`, `TestClient` (10 automated unit & integration tests).

---

## Project Structure

```
aivoa/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI app entry point & CORS
│   │   ├── config.py                   # Environment settings & config
│   │   ├── db/                         # PostgreSQL connection & SQLAlchemy models
│   │   ├── schemas/                    # Pydantic schemas (Complaint, Patch, Risk)
│   │   ├── services/                   # PDF extraction & deterministic patch applicator
│   │   ├── ai/                         # LangGraph extraction, update & risk graphs
│   │   └── routes/                     # REST API endpoints (/complaints, /documents)
│   ├── tests/                          # Pytest suite (partial update safety, extraction, API)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/                 # IntakePanel, ComplaintForm, ChatCorrection, CopilotPanel
│   │   ├── store/                      # Redux Toolkit store & complaintSlice thunks
│   │   ├── services/                   # Axios API service
│   │   ├── App.jsx                     # QMS Dashboard layout
│   │   └── index.css                   # Custom theme & typography
│   └── package.json
├── sample-data/                        # Sample complaint text prompts & generated PDFs
├── docs/                               # System architecture documentation
├── .env.example
└── README.md
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js v18+ & npm
- PostgreSQL database server

### 1. Environment Setup
Copy the environment template:
```bash
cp .env.example .env
```
Edit `.env` to configure your database and Groq API key:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/aivoa_db
GROQ_API_KEY=your_actual_groq_api_key
LLM_MODEL=llama-3.3-70b-versatile
```

### 2. Backend Setup
```bash
# Create and activate virtual environment
python3 -m venv backend/.venv
source backend/.venv/bin/activate

# Install backend dependencies
pip install -r backend/requirements.txt

# Initialize PostgreSQL tables
PYTHONPATH=backend python -c "from app.db.database import init_db; init_db()"

# Start FastAPI server
PYTHONPATH=backend uvicorn app.main:app --reload --port 8000
```
FastAPI interactive docs will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## Running Automated Tests

Run the complete test suite (verifying partial update safety, missing field null handling, PDF parsing, and REST endpoints):

```bash
PYTHONPATH=backend backend/.venv/bin/pytest backend/tests/ -v
```

---

## Demonstration Walkthrough

1. **Intake Analysis**:
   - Click one of the quick sample buttons (e.g. *"Particulate Contamination in Paracetamol API"*) or paste unstructured complaint text.
   - Click **Analyze & Auto-Populate**. Form fields will be populated automatically.
2. **PDF Ingestion**:
   - Switch tab to **Upload PDF Document**. Select `sample-data/sample_particulate_complaint.pdf`.
   - Click **Extract PDF Complaint Data**.
3. **Conversational Partial Update**:
   - In the **Conversational Field Correction** widget, type: *"Change the quantity to 3000 kg."*
   - Observe that **ONLY** `quantity` changes to `3000 kg`. All other 9 fields remain untouched.
4. **Multi-Field Update**:
   - Type: *"Change customer to Zenith Pharma and batch to ZP-2026-01."*
   - Observe that ONLY `customer_name` and `batch_number` update.
5. **AI Copilot Risk Assessment**:
   - Click **Run Copilot Risk Assessment**. Review the preliminary risk badge, confidence score, risk factors, missing info checklist, and recommended actions.
