# System Architecture — AI-Powered Customer Complaint Management System

## High-Level System Overview

```mermaid
graph TD
    User[QA User / Intake] -->|Text / PDF / Instruction| React[React + Redux Toolkit Frontend]
    React -->|REST API Requests| FastAPI[FastAPI Backend]

    subgraph FastAPI Backend Layer
        FastAPI --> Routes[Routes: /complaints & /documents]
        Routes --> DocService[Document Processing Service]
        Routes --> CompService[Complaint CRUD Service]
        
        DocService -->|Extract Text| LangGraph[LangGraph AI Engine]
        CompService -->|Deterministic Patch| Postgres[(PostgreSQL Database)]
    end

    subgraph LangGraph AI Engine
        LangGraph --> ExtractionGraph[Extraction Workflow]
        LangGraph --> UpdateGraph[Partial Update Workflow]
        LangGraph --> RiskGraph[Risk Assessment Workflow]

        ExtractionGraph --> LLMProvider[LLM Provider Boundary]
        UpdateGraph --> LLMProvider
        RiskGraph --> LLMProvider

        LLMProvider -->|Groq API| Groq[Groq API: gemma2-9b-it]
    end
```

## Key Architectural Principles

1. **Structured Application Ownership**: The LLM interprets and extracts input; the application validates structured Pydantic models; the backend service deterministically mutates database state.
2. **Partial Update Guarantee**: Conversational field updates output Pydantic patch schemas (`ComplaintPatchSchema`) where unmentioned fields default to `None`. The backend applies patches deterministically (`apply_patch_to_complaint`), guaranteeing that unrelated fields remain 100% untouched.
3. **Conceptual Risk Separation**: AI Copilot Risk Assessments are stored in a dedicated `risk_assessments` database table, keeping factual complaint fields strictly decoupled from advisory AI classifications.
