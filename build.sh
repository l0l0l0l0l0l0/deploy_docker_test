#!/bin/bash
set -e

IMAGE="demo:latest"
TAR="demo.tar"

echo "=== Building Docker image ==="
docker build -t $IMAGE .

echo ""
echo "=== Image size ==="
docker image inspect $IMAGE --format='{{.Size}}' | awk '{printf "%.1f MB\n", $1/1024/1024}'

echo ""
echo "=== Exporting image for offline deploy ==="
docker save $IMAGE -o $TAR
ls -lh $TAR

echo ""
echo "Done. Copy $TAR to the target server and run:"
echo "  docker load -i $TAR"
echo "  docker compose up -d"
