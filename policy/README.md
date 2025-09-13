# OPA policy

`gateway.rego` define una política simple: **deny** si hay PII o si se solicitan herramientas fuera del allowlist.

Endpoints OPA típicos:
- `POST /v1/data/gateway/allow` con `{ "input": { ... } }`
