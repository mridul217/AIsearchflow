#!/bin/bash
# Example: ./ingest_test.sh https://fastapi.tiangolo.com
URL=${1:-"https://fastapi.tiangolo.com"}

echo "Ingesting $URL..."
curl -X POST "http://localhost:8000/api/v1/ingest" \
     -H "Content-Type: application/json" \
     -d "{\"url\": \"$URL\", \"type\": \"url\"}"
echo "\nCheck logs for progress."
