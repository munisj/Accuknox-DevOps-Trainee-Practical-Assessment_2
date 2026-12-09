#!/usr/bin/env bash
set -euo pipefail

DOMAIN="${1:-wisecow.local}"
NAMESPACE="${2:-default}"
SECRET_NAME="wisecow-tls-secret"

TMPDIR=$(mktemp -d)
trap 'rm -rf "$TMPDIR"' EXIT

openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout "$TMPDIR/tls.key" \
  -out "$TMPDIR/tls.crt" \
  -subj "/CN=${DOMAIN}/O=Wisecow" \
  -addext "subjectAltName=DNS:${DOMAIN}"

kubectl create secret tls "$SECRET_NAME" \
  --cert="$TMPDIR/tls.crt" \
  --key="$TMPDIR/tls.key" \
  --namespace="$NAMESPACE" \
  --dry-run=client -o yaml | kubectl apply -f -

echo "TLS secret '$SECRET_NAME' created/updated in namespace '$NAMESPACE' for domain '$DOMAIN'."
