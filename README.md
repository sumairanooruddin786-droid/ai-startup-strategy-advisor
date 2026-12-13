# 🚀 VentureRoom: AI Startup Strategy Advisor

A multi-agent system that turns a startup idea into an investor-ready strategy, built with LangGraph, LangChain, Groq and FastAPI.

**Live demo:** ADD_VERCEL_LINK  |  **API docs:** ADD_VERCEL_LINK/docs

![ Home ](docs/screenshots/home.png)

![ Report Result ](docs/screenshots/result.png)


## Agents
| # | Agent | Output |
|---|---|---|
| 1 | Idea Validation | Problem, audience, feasibility, improvements |
| 2 | Market Research | Trends, TAM/SAM/SOM, needs, opportunities |
| 3 | Competitor Analysis | Comparison and differentiation |
| 4 | Business Model | Revenue, pricing, acquisition channels |
| 5 | Financial Planning | Costs, 24-month forecast, break-even |
| 6 | Investor Pitch | Summary, go-to-market, funding, pitch deck |

## Architecture
```mermaid
flowchart TD
    U[Browser: HTML, CSS, JS<br/>session memory] -->|POST /api/step| API[FastAPI on Vercel]
    API --> R{LangGraph router<br/>shared state}
    R --> A1[Validation] & A2[Market] & A3[Competitor] & A4[Business] & A5[Finance]
    R -->|only after human approval| A6[Investor Pitch]
    A1 & A2 & A3 & A4 & A5 & A6 --> G[Groq LLM]
    A5 --> C[Python finance calculator]
    API --> P[PDF export]
```
The agents run in order. Each request runs the next agent, so serverless calls stay short.

## Features
Shared state, Pydantic structured outputs, error handling with retry, logging, session memory and history, human approval, PDF export.

## Setup
    python -m venv venv
    venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env         # Mac/Linux: cp, then add your Groq key
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000

## Deploy on Vercel
1. Push this repository to GitHub.
2. On vercel.com/new import the repository.
3. Add the environment variable `GROQ_API_KEY`, then click Deploy.

## Structure
    app/         agents, graph, schemas, finance, PDF, API
    frontend/    HTML, CSS, JavaScript
    docs/        API docs, presentation, demo script
    screenshots/ application screenshots

## Limitations
Market, competitor and financial figures are AI estimates without live research. Verify them.
History is stored only in your browser. The public API has no login or rate limit, so it uses the owner's Groq quota.

## Author
Sumaira
