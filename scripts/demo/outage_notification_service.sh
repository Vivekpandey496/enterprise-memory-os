#!/bin/bash
# Quick outage simulation for notification-service
echo "🔥 Triggering notification-service outage..."
cd "$(dirname "$0")"
python3 inject_errors.py notification-service quick
