#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID=${PROJECT_ID:-<your-project>}
REGION=${REGION:-us-central1}
REPO=${REPO:-llm-gateway}

SA_CI=sa-ci@${PROJECT_ID}.iam.gserviceaccount.com
SA_SERVE=sa-serve@${PROJECT_ID}.iam.gserviceaccount.com

# APIs
gcloud services enable run.googleapis.com artifactregistry.googleapis.com aiplatform.googleapis.com secretmanager.googleapis.com

# SAs
gcloud iam service-accounts create sa-ci --display-name="CI" || true
gcloud iam service-accounts create sa-serve --display-name="Cloud Run" || true

# Roles mínimos
gcloud projects add-iam-policy-binding $PROJECT_ID --member=serviceAccount:$SA_CI --role=roles/artifactregistry.writer
gcloud projects add-iam-policy-binding $PROJECT_ID --member=serviceAccount:$SA_SERVE --role=roles/run.invoker

# Artifact Registry Docker repo
gcloud artifacts repositories create $REPO --repository-format=docker --location=$REGION --description="LLM Gateway images" || true

echo "Bootstrap done."
