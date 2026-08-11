# L3-04 — Public LLM + Local LLM Hybrid Routing Gateway

A standalone backend gateway that intelligently routes LLM requests between a **local Ollama model** and a **public/mock LLM provider** using configurable routing policies.

The gateway exposes a single REST API, so clients do not need to know which LLM provider processes their request.

---

## 1. Project Overview

The **Hybrid LLM Gateway** is a FastAPI-based backend service that sits between client applications and multiple LLM providers.

It supports:

* Local LLM inference using Ollama
* Public LLM provider abstraction
* Privacy-aware routing
* Cost-based routing
* Latency-based routing
* Availability-based automatic failover
* Provider health monitoring
* Latency tracking
* Request metrics
* Unified JSON responses
* Structured routing logs

### Core idea

```text
                    Client
                       |
                       v
              +-------------------+
              |   FastAPI Gateway |
              |    /generate      |
              +---------+---------+
                        |
                        v
              +-------------------+
              | Routing Policy    |
              |     Engine        |
              +---------+---------+
                        |
              +---------+---------+
              |                   |
              v                   v
       +-------------+     +-------------+
       |   Ollama    |     |   Public    |
       | Local LLM   |     |  Provider   |
       +-------------+     +-------------+
              |                   |
              +---------+---------+
                        |
                        v
                 Unified Response
```

The client receives the same response structure regardless of which provider handles the request.

---

# 2. Key Features

### Privacy Routing

Sensitive requests are always routed to the local provider.

```text
privacy = sensitive
        ↓
Local Ollama
```

This prevents sensitive prompts from being intentionally sent to the public provider.

---

### Cost Routing

The gateway prefers the local provider for normal-sized prompts.

```text
Prompt <= 1000 characters
        ↓
Local provider
```

For unusually long prompts:

```text
Prompt > 1000 characters
        ↓
Public provider
```

The threshold is configurable in the routing logic.

---

### Latency Routing

The gateway records the latency of successful requests.

It keeps the latest 10 measurements for each provider and calculates the average latency.

The provider with the lower historical average latency is selected.

```text
Local average: 38,735 ms
Public average: 2,777 ms

        ↓

Public provider selected
```

---

### Availability Routing

The local provider is selected first.

If the local provider becomes unavailable, the gateway automatically falls back to the public provider.

```text
Client
  ↓
Availability Policy
  ↓
Local Provider ❌
  ↓
Automatic Fallback
  ↓
Public Provider ✅
  ↓
200 OK
```

The response contains:

```json
{
  "fallback_used": true
}
```

so the client knows that failover occurred.

---

# 3. Technology Stack

| Technology    | Purpose                     |
| ------------- | --------------------------- |
| Python        | Backend programming         |
| FastAPI       | REST API framework          |
| Uvicorn       | ASGI server                 |
| Ollama        | Local LLM runtime           |
| Llama 3.2     | Local model                 |
| HTTPX         | HTTP communication          |
| Pydantic      | Request/response validation |
| OpenAI SDK    | Public provider integration |
| python-dotenv | Environment configuration   |

---

# 4. Project Structure

```text
llm-hybrid-gateway/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── router.py
│   ├── health.py
│   ├── config.py
│   ├── logger.py
│   ├── metrics.py
│   │
│   └── providers/
│       ├── base.py
│       ├── local_provider.py
│       ├── public_provider.py
│       └── mock_public_provider.py
│
├── tests/
│   └── sample_requests.http
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

# 5. Provider Abstraction

The gateway uses an abstract `LLMProvider` interface.

```python
class LLMProvider(ABC):

    @abstractmethod
    async def generate(
        self,
        prompt: str,
    ) -> ProviderResult:
        pass
```

Both local and public providers follow the same interface.

This means the router does not need provider-specific implementation details.

### Benefit

A future provider such as Anthropic, Gemini, or another local model can be added by implementing the same interface.

---

# 6. Configuration

Create a `.env` file:

```env
OPENAI_API_KEY=
OLLAMA_BASE_URL=http://localhost:11434

ROUTING_POLICY=availability

LOCAL_MODEL_NAME=llama3.2
PUBLIC_MODEL_NAME=gpt-4o-mini
```

> The current demonstration uses `MockPublicProvider`, so an OpenAI API key is not required for the tested failover demonstrations.

Never commit a real API key to GitHub.

---

# 7. Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd llm-hybrid-gateway
```

Create a virtual environment:

### Windows

```powershell
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

# 8. Ollama Setup

Install Ollama and download the local model:

```bash
ollama pull llama3.2
```

Ollama normally runs on:

```text
http://localhost:11434
```

Verify Ollama:

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:11434/api/tags" `
  -Method GET
```

The response should contain the installed model.

---

# 9. Start the Gateway

From the project directory:

```powershell
uvicorn app.main:app --reload
```

The gateway will run at:

```text
http://127.0.0.1:8000
```

FastAPI documentation is available at:

```text
http://127.0.0.1:8000/docs
```

---

# 10. API Endpoints

## GET `/`

Checks whether the gateway is running.

Example response:

```json
{
  "message": "Hybrid LLM Gateway is running"
}
```

---

## GET `/health`

Returns the health status of the gateway and providers.

Example:

```json
{
  "gateway": "ok",
  "local_provider": "healthy",
  "public_provider": "healthy"
}
```

---

## GET `/latency`

Returns historical latency information.

Example:

```json
{
  "local": {
    "samples": 6,
    "average_ms": 38735.11
  },
  "public": {
    "samples": 1,
    "average_ms": 2777.01
  }
}
```

---

## GET `/metrics`

Returns gateway request metrics.

---

## POST `/generate`

Main LLM gateway endpoint.

### Request

```json
{
  "prompt": "What is Python?",
  "policy": "cost",
  "privacy": "standard"
}
```

### Response

```json
{
  "response": "Python is a high-level programming language...",
  "provider_used": "local",
  "fallback_used": false,
  "latency_ms": 52306.3
}
```

---

# 11. Routing Policies

## Privacy

Request:

```json
{
  "prompt": "Explain our internal project.",
  "policy": "privacy",
  "privacy": "standard"
}
```

Result:

```text
Local provider
```

If the request itself is marked sensitive:

```json
{
  "prompt": "Internal company information",
  "privacy": "sensitive",
  "policy": "privacy"
}
```

The gateway forces local routing.

---

## Cost

For a normal prompt:

```json
{
  "prompt": "What is Python?",
  "policy": "cost",
  "privacy": "standard"
}
```

Result:

```text
Local provider
```

For a long prompt exceeding 1000 characters:

```text
Prompt length = 1960 characters
```

Result:

```text
Public provider
```

Test result:

```json
{
  "provider_used": "public",
  "fallback_used": false,
  "latency_ms": 0.3
}
```

This confirms that the routing decision was made by the cost policy, not by failover.

---

# 12. Latency Policy

The gateway records successful request latency.

Example:

```text
Local average:
38735.11 ms

Public average:
2777.01 ms
```

Therefore:

```text
Latency Policy
      ↓
Public provider is faster
      ↓
Public provider selected
```

The gateway maintains the latest 10 measurements for each provider.

---

# 13. Availability and Automatic Failover

Availability policy always tries the local provider first.

To simulate failure, Ollama can be stopped.

Verify that Ollama is unavailable:

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:11434/api/tags" `
  -Method GET
```

When Ollama is stopped, the request should fail.

Then send:

```json
{
  "prompt": "Test automatic failover",
  "policy": "availability",
  "privacy": "standard"
}
```

The gateway automatically switches to the public provider.

Example successful response:

```json
{
  "response": "Mock public provider response. The local provider was unavailable, so the gateway successfully performed a fallback.",
  "provider_used": "public",
  "fallback_used": true,
  "latency_ms": 2777.01
}
```

This demonstrates the main failover requirement.

---

# 14. Health Check Demonstration

When both providers are available:

```json
{
  "gateway": "ok",
  "local_provider": "healthy",
  "public_provider": "healthy"
}
```

When Ollama is stopped:

```json
{
  "gateway": "ok",
  "local_provider": "unhealthy",
  "public_provider": "healthy"
}
```

This allows the gateway to expose provider health independently from gateway health.

---

# 15. Error Handling

The gateway handles provider failures using a common exception:

```python
class ProviderUnavailable(Exception):
    pass
```

This allows the router to treat different provider failures consistently.

Examples include:

* Provider connection failure
* Ollama unavailable
* Public provider unavailable
* API timeout
* API rate limit
* Invalid routing policy
* Both providers unavailable

If both providers fail, the gateway returns:

```text
HTTP 503 Service Unavailable
```

Invalid routing policies return:

```text
HTTP 400 Bad Request
```

---

# 16. Design Decisions

### Why use an abstract provider interface?

The router should not depend on provider-specific implementation details.

Instead:

```text
Router
  ↓
LLMProvider interface
  ↓
LocalProvider / PublicProvider
```

This follows the **Open/Closed Principle**.

Adding another provider should require creating a new provider implementation rather than rewriting the routing engine.

---

### Why centralize routing?

Without a gateway, every application would need its own provider-switching logic.

With the gateway:

```text
Application A ─┐
Application B ─┼──> Gateway ──> LLM Providers
Application C ─┘
```

Routing, privacy, failover, logging, and monitoring are centralized.

---

### Why record latency?

The latency policy needs historical information to make routing decisions.

The gateway therefore stores recent measurements and calculates average latency.

A production system could replace this with:

* Percentile latency
* Exponentially weighted moving averages
* Provider-specific SLA monitoring
* Real-time health scoring

---

# 17. Production Improvements

For a production deployment, the gateway could be extended with:

* API authentication
* Rate limiting
* Redis-based metrics
* Prometheus monitoring
* Grafana dashboards
* Docker Compose
* Kubernetes deployment
* Circuit breakers
* Retry with exponential backoff
* Request tracing
* Token-based cost estimation
* Automatic sensitive-data detection
* Multiple local models
* Multiple public providers
* Persistent routing statistics

---

# 18. Interview Talking Points

### Q: Why use a gateway?

The gateway centralizes routing and failover logic so individual client applications do not need to implement provider selection themselves.

### Q: Why use an abstract provider?

It allows multiple providers to expose the same interface and makes the system easier to extend.

### Q: How does failover work?

The router selects the primary provider. If the provider raises `ProviderUnavailable` under the availability policy, the gateway calls the other provider and sets:

```json
"fallback_used": true
```

### Q: How does latency routing work?

The gateway stores the latest successful latency measurements and compares the average latency of the local and public providers.

### Q: Why use local LLMs?

Local models can provide privacy, eliminate per-request API costs, and allow inference without sending data to an external service.

### Q: Why use a public provider?

Hosted models may provide stronger capabilities, larger context windows, or better performance for certain workloads.

### Q: What happens if both providers fail?

The gateway returns HTTP `503 Service Unavailable`.

---

# 19. Testing Summary

The following scenarios were successfully tested:

| Test                             | Expected         | Result   |
| -------------------------------- | ---------------- | -------- |
| Privacy-sensitive request        | Local            | ✅ Passed |
| Cost + short prompt              | Local            | ✅ Passed |
| Cost + >1000 character prompt    | Public           | ✅ Passed |
| Latency routing                  | Faster provider  | ✅ Passed |
| Availability with Ollama running | Local            | ✅ Passed |
| Availability with Ollama stopped | Public fallback  | ✅ Passed |
| Health endpoint                  | Provider status  | ✅ Passed |
| Python compilation               | No syntax errors | ✅ Passed |

---

# 20. Project Status

```text
L3-04 Hybrid LLM Gateway
        │
        ├── FastAPI Gateway             ✅
        ├── Provider Abstraction        ✅
        ├── Ollama Integration           ✅
        ├── Public Provider Abstraction  ✅
        ├── Privacy Routing              ✅
        ├── Cost Routing                 ✅
        ├── Latency Routing              ✅
        ├── Availability Routing         ✅
        ├── Automatic Failover           ✅
        ├── Health Checks                ✅
        ├── Latency Tracking             ✅
        ├── Metrics                      ✅
        ├── Error Handling               ✅
        └── Documentation                ✅
```

---

# 21. Author

**Prachi Parab**

BE Computer Engineering

Interested in:

* Backend Development
* Python
* REST APIs
* Artificial Intelligence
* NLP
* Machine Learning
* LLM Applications

---

## License

This project is developed for educational and portfolio purposes.

```
```
