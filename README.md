# AI-Powered GitHub PR Review Agent

A fully containerised, self-hosted system that acts as an automated assistant for your GitHub repository. Whenever a Pull Request is opened or updated, the agent automatically fetches the diff, analyses the code for bugs, security vulnerabilities, or style issues using Google's Gemini LLM (via LangGraph), and posts a structured, actionable review comment back to the PR on GitHub.

---

## 🏗️ Architecture overview

The architecture has been designed around scalability and decoupling, dividing the system into two discrete async microservices that communicate using a Redis list. 

1. **Webhook Service (`FastAPI`)**: 
   - Exposes an endpoint to receive events from GitHub.
   - Securely validates payloads using HMAC (`x-hub-signature-256`) against your Webhook Secret.
   - Pushes valid pull request event dicts into a Redis `review_jobs` queue.
   - Responds to GitHub immediately so Webhook delivery is never stalled.

2. **Worker Service (`LangGraph`)**: 
   - Long-running async processes polling Redis (`blpop`). 
   - ReAct-style graph execution engine powered by **LangGraph** parsing. 
   - State checkpointing managed internally, storing states within Redis.
   - Writes all processed analyses and resulting PR suggestions tracking data back to asynchronous PostgreSQL.

### LangGraph Agent State Machine
The agent traverses through the following state nodes for each Pull Request job:
- `fetch_diff`: Communicates with GitHub's REST API to obtain the raw patch difference and modified files layer.
- `analyse`: Submits the diff to Gemini 1.5 Pro to identify concrete issues, outputting them strictly as structured JSON arrays.
- `suggest` *(Conditional)*: If issues are found, the LLM processes them again to formulate brief Markdown code snippets as suggested patches.
- `post_comment`: Collates the discovered issues, formats them with severity emojis, and posts them directly to the target GitHub Pull Request.

---

## 🛠️ Tech Stack

- **Python 3.12**
- **LangChain / LangGraph** for orchestrating multi-node LLM communication.
- **Google GenAI (Gemini 1.5 Pro)** as the main analytical model (`langchain-google-genai`).
- **FastAPI** for asynchronous REST & webhook endpoints.
- **Redis (Alpine)** as our job queue and node state checkpointer.
- **PostgreSQL 16** with **SQLAlchemy (asyncpg)** for persistent review metrics and histories.
- **Docker & Docker Compose** unifying the entire stack.

---

## 🚀 Getting Started

### Prerequisites
- Docker and Docker Compose installed.
- A GitHub Personal Access Token (with `repo` access).
- A Google Gemini API Key.
- (Optional) `ngrok` or `localtunnel` for local testing without deploying.

### 1. Configure the Environment
Clone the repository and copy the environment template:
```bash
cp .env.example .env
```
Open `.env` and fill in your keys:
```env
GOOGLE_API_KEY=your_gemini_api_key
GITHUB_TOKEN=your_github_token
GITHUB_WEBHOOK_SECRET=your_custom_secret_string
REDIS_URL=redis://redis:6379
POSTGRES_DSN=postgresql+asyncpg://user:pass@postgres:5432/reviews
MAX_DIFF_LINES=500
```

### 2. Boot the infrastructure
Execute docker compose to automatically build the images, initialise the PostgreSQL schemas (`uuid` tables), start Redis, and launch the webhook and worker services. 
*Note: The worker service scales automatically to 2 replicas based on configuration.*
```bash
docker compose up --build
```

### 3. Expose the Application (Local Testing)
To receive incoming GitHub webhooks locally, expose port `8000`:
```bash
ngrok http 8000
```
Note down the resulting forwarding URL (e.g., `https://abcdef.ngrok-free.app`).

### 4. Configure GitHub Webhooks
Navigate to your GitHub repository > **Settings** > **Webhooks** > **Add webhook**.
- **Payload URL**: `https://<your-ngrok-url>/webhook`
- **Content type**: `application/json`
- **Secret**: The exact string you set for `GITHUB_WEBHOOK_SECRET`.
- **Events**: Select **Let me select individual events** -> check **Pull requests**.
- Make sure to disable everything else to save API calls.

### 5. Open a Pull Request!
Every time you open, reopen, or synchronise (push new commits) a PR, the agent works quietly in the background and comments exactly what to fix!

---

## 🗄️ Database Schema

The agent stores metrics on its work in PostgreSQL with the following automatically deployed schema:
- **`reviews`**: Tracks the Repo, PR URL, completion status, and how many issues were identified.
- **`suggestions`**: Represents individual issues found (severity, lines modified, message description, and the LLM's suggested code patch).

Enjoy highly readable, rigorously reviewed pull requests!
