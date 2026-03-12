#!/bin/bash
# Pulls latest session summaries from the vault repo and rebuilds the site.
# Expects:
#   - Vault repo cloned (sparse, sessions/ only) at /opt/vault
#   - uv installed at ~/.local/bin/uv
#   - Build script at /opt/claude-feed/build.py
set -e

cd /opt/vault
git fetch origin main
git reset --hard origin/main

export PATH="/root/.local/bin:$PATH"
export SESSIONS_DIR=/opt/vault/sessions
export OUTPUT_DIR=/var/www/claude-feed

uv run --script /opt/claude-feed/build.py

echo "$(date): Rebuilt site" >> /var/log/claude-feed.log
