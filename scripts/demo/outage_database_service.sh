#!/bin/bash
# Quick outage simulation for database-service
echo "🔥 Triggering database-service outage (will cascade to multiple services)..."
cd "$(dirname "$0")"
python3 inject_errors.py database-service quick
