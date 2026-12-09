# The MCF Chatbot
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-package%20manager-DE5FE9?logo=uv&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-frontend-FF4B4B?logo=streamlit&logoColor=white)
![PydanticAI](https://img.shields.io/badge/PydanticAI-agent-E92063?logo=pydantic&logoColor=white)
![NVIDIA](https://img.shields.io/badge/NVIDIA-LLM-76B900?logo=nvidia&logoColor=white)
![Cohere](https://img.shields.io/badge/Cohere-embeddings-39594D)
![LanceDB](https://img.shields.io/badge/LanceDB-vector%20database-4B32C3)
![Firecrawl](https://img.shields.io/badge/Firecrawl-scraping-FF6B00)
![Logfire](https://img.shields.io/badge/Logfire-observability-E520E9)
![Docker](https://img.shields.io/badge/Docker-containers-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI%2FCD-2088FF?logo=githubactions&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-linting-D7FF64?logo=ruff&logoColor=black)
![Azure](https://img.shields.io/badge/Azure-deployment-0078D4)

This chatbot answers questions about emergency preparedness and civil defence in Sweden, based on https://www.mcf.se/sv/rad-till-privatpersoner/.

## What we have built
- Scraping of MCF's section Råd till privatpersoner with Firecrawl: 105 pages saved as markdown, each with its title and url
- Chunking and embeddings: the pages are cleaned, split at every heading (about 800 chunks) and embedded with Cohere's multilingual model, stored in LanceDB
- RAG agent (PydanticAI + an NVIDIA LLM) that always searches MCF's texts first, answers only from them and returns its sources
- FastAPI backend with a /chat endpoint
- Streamlit frontend where you ask questions and get answers with clickable sources
- Logfire for tracing every question and for versioning the agent's prompt
- Docker: backend and frontend in separate containers, started with one command
- CI/CD with GitHub Actions: lint, tests and a Docker test on every pull request, and deploy to Azure on every push to `main`

## VG parts

- **Logfire:** every question is traced (search, LLM call, time per step), and the agent's prompt is versioned in Logfire
- **CI/CD:** GitHub Actions runs Ruff, tests and a Docker test on every pull request, and builds, pushes and deploys the app to Azure on every push to `main`
- **Azure:** the app is deployed to Azure with Terraform (see below)

## How to use

Add your API keys to a `.env` file in the repo root:

```
NVIDIA_API=nvapi-...
COHERE_API_KEY=...
LOGFIRE_API_KEY=...
LOGFIRE_TOKEN=...
FIRECRAWL_API_KEY=... #only if you want to fetch new data
```

Build the database once, then start the app:

```bash
cd backend/src
uv run python ingestion.py
cd ../..
docker compose up --build
```

Open http://localhost:8501, write a question and click **Send**.

## Streamlit

This is how the app looks in Streamlit. You can ask questions based on the MCF website, and use the topic buttons to get started with common questions in Swedish.

![The chatbot in Streamlit](docs/streamlit_mcf_project.png)

## Azure

The app is deployed to Azure with **Terraform** (`infra/`): the backend runs as a Container App, the frontend as a Web App, and the images are stored in a Container Registry.

- **Terraform** creates the infrastructure once, from your own computer
- **GitHub Actions** builds, pushes and deploys new images on every push to `main`
- API keys are stored as Azure secrets and become environment variables in the backend
- The backend and frontend pull their images from the registry with managed identities, and GitHub logs in to Azure with a managed identity (OIDC), so no passwords are stored in the code

First deploy (add your API keys to `infra/terraform.tfvars` first):

```bash
az login
cd infra
terraform init
terraform apply
```

Then add these secrets in GitHub (**Settings → Secrets and variables → Actions**): `REGISTRY_URL`, `REGISTRY_USERNAME`, `REGISTRY_PASSWORD`, `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`. After that, every push to `main` deploys the app automatically.

Shut down (the App Service Plan costs money):

```bash
cd infra
terraform destroy
```
## LLM
LLM has been used for some parts of code and error handling. However it hasn't been used for whole code parts. 

## The creators and members of group 7
Hannah, Ghalia and Filippa

