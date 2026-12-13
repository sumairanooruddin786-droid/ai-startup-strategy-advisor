# API Documentation
Interactive version: `/docs` (Swagger).

## GET /api/health
`{"status": "ok", "groq_key_configured": true}`

## POST /api/step
Runs the next agent.
```json
{"idea": "20 to 1500 characters", "results": {}, "approved": false, "notes": ""}
```
Send back the returned `results` on the next call. Response:
```json
{"results": {"validation": {}}, "next": "market", "awaiting_approval": false}
```
When `awaiting_approval` is true, call again with `"approved": true`.

## POST /api/pdf
Same body with all six results. Returns `application/pdf`.

## Errors
| Code | Meaning |
|---|---|
| 400 | Report not finished (PDF) |
| 413 | Session too large |
| 422 | Invalid input or session |
| 500 | GROQ_API_KEY missing |
| 502 | Agent failed, retry after a minute |
