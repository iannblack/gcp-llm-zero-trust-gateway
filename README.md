# gcp-llm-zero-trust-gateway

Zero‑Trust LLM Gateway for Google Cloud: policy‑as‑code (OPA), PII/DLP guardrails, anti prompt‑injection,
tool sandbox and SOC‑friendly logging. Runs on Cloud Run with CI via OIDC (no keys) and optional Cosign signing.

## Highlights
- Guardrails: JSON schema validation, PII redaction (Google DLP or regex fallback), prompt‑injection heuristics.
- Policy‑as‑code: OPA (Rego) denies risky actions (PII present, tools not in allowlist, budget/tokens, etc.).
- Sandbox: allow‑list de herramientas, timeouts; egress restringido vía Cloud Run/VPC.
- Cloud Run: servicio stateless, IAM‑only (sin unauth), logs estructurados (Cloud Logging).
- CI/CD: GitHub Actions con OIDC → GCP; build, tests, (opcional) cosign sign/attest, deploy.

## Quickstart
1. **Infra mínima**
   ```bash
   PROJECT_ID=<your-project>
   REGION=us-central1
   bash scripts/one_time_setup.sh
   ```
2. **Despliegue**
   ```bash
   bash scripts/deploy_cloudrun.sh
   ```
3. **Probar**
   ```bash
   curl -X POST "$GATEWAY_URL/v1/chat" -H 'Content-Type: application/json'          -d '{"input":"Resume el siguiente texto...","tools":[],"meta":{"user":"demo"}}'
   ```

## Arquitectura
```mermaid
flowchart LR
  subgraph Client
    C1[Request /v1/chat]
  end
  subgraph Gateway[Cloud Run — LLM Zero‑Trust]
    V[validation]
    PII[PII/DLP]
    PG[prompt-guard]
    POL[OPA policy]
    SB[sandbox tools]
    L[logging]
  end
  subgraph Vertex[Vertex AI]
    G[Generative Model]
  end
  C1 --> V --> PII --> PG --> POL --> SB --> G --> L
```

## Secrets en GitHub (Actions ▸ Secrets and variables ▸ Actions)
- `GCP_PROJECT_ID` → your project id
- `GCP_SA_CI_EMAIL` → sa-ci@<project>.iam.gserviceaccount.com
- `GCP_SA_SERVE_EMAIL` → sa-serve@<project>.iam.gserviceaccount.com
- `GCP_WIF_PROVIDER` → projects/<PROJECT_NUMBER>/locations/global/workloadIdentityPools/github-pool/providers/github-provider

> Para OIDC pool/provider/binding, ver `docs/oidc.md`.
