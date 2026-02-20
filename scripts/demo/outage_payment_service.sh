#!/bin/bash
# Quick outage simulation for payment-service
echo "🔥 Triggering payment-service outage..."
cd "$(dirname "$0")"
python3 inject_errors.py payment-service quick
