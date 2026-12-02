# Security

Strengths: production API key fail-closed, constant-time compare, HMAC HttpOnly operator cookie, JWT/JWKS-oriented Supabase path, tenant filters and restricted CORS defaults. Risks: development without DEVICE_API_KEY permits writes; public-demo rate limiting is process-local; credentials/config live in env and must be checked operationally. Never expose values.
