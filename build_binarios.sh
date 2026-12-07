#!/bin/bash
echo "=== Compilando ARKHE-QG para todos los sistemas ==="
mkdir -p dist

echo "Linux 64-bit..."
GOOS=linux GOARCH=amd64 go build -o dist/arkhe-verify-linux-amd64 ./cmd/arkhe-verify

echo "Linux ARM64 (Android / Raspberry)..."
GOOS=linux GOARCH=arm64 go build -o dist/arkhe-verify-linux-arm64 ./cmd/arkhe-verify

echo "Windows 64-bit..."
GOOS=windows GOARCH=amd64 go build -o dist/arkhe-verify-windows-amd64.exe ./cmd/arkhe-verify

echo "Mac Intel..."
GOOS=darwin GOARCH=amd64 go build -o dist/arkhe-verify-mac-intel ./cmd/arkhe-verify

echo "Mac M1/M2/M3..."
GOOS=darwin GOARCH=arm64 go build -o dist/arkhe-verify-mac-arm64 ./cmd/arkhe-verify

echo "Android Termux..."
GOOS=android GOARCH=arm64 go build -o dist/arkhe-verify-android-arm64 ./cmd/arkhe-verify

ls -lh dist/
echo "LISTO - 6 binarios creados"
