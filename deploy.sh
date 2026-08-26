#!/bin/bash
# Deploy script for Valoric UX Audit
# Supports: local, docker, railway, render

set -e

echo "🚀 Valoric UX Audit — Deploy"
echo ""

# Check if we have the build
if [ ! -f "frontend.zip" ] || [ ! -f"backend.zip" ]; then
    echo "📦 Building..."
    python -m reflex export
fi

# Parse deploy target
TARGET=${1:-local}

case $TARGET in
    local)
        echo "🖥️  Starting local server..."
        python -m reflex run --single-port --backend-port 3000
        ;;

    docker)
        echo "🐳 Building Docker image..."
        docker build -t valoric-ux-audit .
        echo "✅ Docker image built: valoric-ux-audit"
        echo ""
        echo "Run with:"
        echo "  docker run -p 3000:3000 valoric-ux-audit"
        echo ""
        echo "Or use docker-compose:"
        echo "  docker compose up -d"
        ;;

    docker-run)
        echo "🐳 Building and running with Docker..."
        docker build -t valoric-ux-audit .
        docker run -d --name valoric-ux-audit -p 3000:3000 --restart unless-stopped valoric-ux-audit
        echo "✅ Running at http://localhost:3000"
        ;;

    railway)
        echo "🚂 Deploying to Railway..."
        if ! command -v railway &> /dev/null; then
            echo "Installing Railway CLI..."
            curl -fsSL https://railway.app/install.sh | sh
        fi
        railway up
        ;;

    render)
        echo "📝 Render deployment config created."
        echo "Connect your GitHub repo to Render and use these settings:"
        echo "  Build Command: pip install -r requirements.txt && python -m reflex export"
        echo "  Start Command: python -m reflex run --single-port --backend-port \$PORT"
        ;;

    *)
        echo "Unknown target: $TARGET"
        echo "Usage: ./deploy.sh [local|docker|docker-run|railway|render]"
        exit 1
        ;;
esac
