#!/bin/bash
# Build the site and deploy to the LXC
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Building site..."
uv run --script "$SCRIPT_DIR/build.py"

echo "Deploying to claude-feed LXC..."
scp "$SCRIPT_DIR/dist/index.html" claude-feed:/var/www/claude-feed/index.html

echo "Done! https://claude.theimes.com"
