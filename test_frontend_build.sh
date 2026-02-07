#!/bin/bash

# Test script to verify frontend Docker build
echo "Testing frontend Docker build..."

# Check if docker is available
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed or not in PATH"
    exit 1
fi

echo "✅ Docker is available"

# Check if frontend directory exists
if [ ! -d "frontend" ]; then
    echo "❌ Frontend directory does not exist"
    exit 1
fi

echo "✅ Frontend directory exists"

# Check if Dockerfile exists
if [ ! -f "docker/frontend/Dockerfile" ]; then
    echo "❌ Frontend Dockerfile does not exist"
    exit 1
fi

echo "✅ Frontend Dockerfile exists"

# Check if package.json exists in frontend
if [ ! -f "frontend/package.json" ]; then
    echo "❌ package.json does not exist in frontend directory"
    exit 1
fi

echo "✅ package.json exists in frontend"

echo "Frontend build environment looks good!"
echo ""
echo "To build the frontend Docker image, run:"
echo "docker build -t todo-frontend:latest docker/frontend/."