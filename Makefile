PROJECT_ID?=your-gcp-project
REGION?=us-central1
REPO?=llm-gateway
IMAGE=$(REGION)-docker.pkg.dev/$(PROJECT_ID)/$(REPO)/gateway:dev

build:
	docker build -t $(IMAGE) .

push:
	gcloud auth configure-docker $(REGION)-docker.pkg.dev -q
	docker push $(IMAGE)

run-local:
	uvicorn src/app:app --host 0.0.0.0 --port 8080 --reload
