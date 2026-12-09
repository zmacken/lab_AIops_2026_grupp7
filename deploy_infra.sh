#!/usr/bin/env bash
set -euo pipefail

IMAGE_TAG="${IMAGE_TAG:-latest}"
TF_DIR="./infra"

export ARM_SUBSCRIPTION_ID="${ARM_SUBSCRIPTION_ID:-$(az account show --query id -o tsv)}"

cd "$TF_DIR"

echo "[1] Terraform init"
terraform init -input=false

echo "[2] Deploy infrastructure"
terraform apply -auto-approve -var=image_tag="$IMAGE_TAG"

ACR_LOGIN_SERVER="$(terraform output -raw acr_login_server)"
ACR_NAME="$(terraform output -raw acr_name)"
RG="$(terraform output -raw resource_group_name)"
API_URL="$(terraform output -raw api_url)"
FRONTEND_URL="$(terraform output -raw frontend_url)"

echo "[3] Login to ACR"
az acr login --name "$ACR_NAME"

export IMAGE_TAG ACR_LOGIN_SERVER
export DOCKER_DEFAULT_PLATFORM=linux/amd64

cd ..

echo "[4] Build and push images"
docker compose build
docker compose push

echo "[5] Restart frontend"
WEBAPP="$(az webapp list -g "$RG" --query "[0].name" -o tsv)"
az webapp restart -n "$WEBAPP" -g "$RG"

echo ""
echo "Klart!"
echo "Koppla backend-imagen i portalen: $ACR_LOGIN_SERVER/backend:$IMAGE_TAG"
echo "Backend:  $API_URL"
echo "Frontend: $FRONTEND_URL"