#!/usr/bin/env bash
set -euo pipefail

: "${PROJECT_ID:?set PROJECT_ID}"
REGION=${REGION:-us-central1}
REPO=${REPO:-llm-gateway}
IMAGE_TAG=${IMAGE_TAG:-dev}
IMAGE="$REGION-docker.pkg.dev/$PROJECT_ID/$REPO/gateway:$IMAGE_TAG"

# Build & push
gcloud auth configure-docker $REGION-docker.pkg.dev -q
docker build -t $IMAGE .
docker push $IMAGE

# Deploy (IAM-only)
gcloud run deploy llm-zero-trust-gateway       --image $IMAGE       --region $REGION       --project $PROJECT_ID       --service-account sa-serve@$PROJECT_ID.iam.gserviceaccount.com       --no-allow-unauthenticated       --set-env-vars PROJECT_ID=$PROJECT_ID,LOCATION=$REGION,MODEL_NAME=gemini-1.5-flash,OPA_URL=,DLP_ENABLED=false
