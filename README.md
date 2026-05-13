# ollama-api-gateway

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An authenticated proxy for local Ollama instances with rate limiting, request logging, and usage tracking.

## Why This Exists

Expose your homelab LLM with:
- API key authentication
- Per-key rate limiting
- Request/usage logging
- Minimal latency overhead (<5ms)

## Architecture

```
Client → Gateway (auth + rate limit + logging) → Ollama → GPU
```

## Quick Start

```bash
cp .env.example .env
# Edit API_KEYS and other settings
docker compose up -d
```

## API Reference

### POST /api/generate
Proxies to Ollama generate endpoint.

```bash
curl -X POST http://localhost:8080/api/generate   -H "X-API-Key: your-key"   -H "Content-Type: application/json"   -d '{"model": "llama3.1:8b", "prompt": "Hello"}'
```

### POST /api/chat
Proxies to Ollama chat endpoint with streaming support.

### GET /gateway/health
Returns gateway and Ollama connection status.

### GET /gateway/usage
Returns usage stats for the authenticated key.

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_BASE_URL` | Ollama instance URL | `http://localhost:11434` |
| `API_KEYS` | Comma-separated valid keys | - |
| `RATE_LIMIT_PER_MINUTE` | Per-key minute limit | `60` |
| `RATE_LIMIT_PER_DAY` | Per-key daily limit | `1000` |
| `DB_PATH` | SQLite DB path | `./data/usage.db` |

## Deployment Behind Reverse Proxy

```nginx
server {
    listen 443 ssl;
    server_name llm.yourdomain.com;
    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
    }
}
```

## License

MIT License — see [LICENSE](LICENSE)
