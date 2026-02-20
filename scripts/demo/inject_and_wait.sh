#!/bin/bash
set -e

echo "🔥🔥🔥 LIVE OUTAGE TEST 🔥🔥🔥"
echo ""
echo "This will:"
echo "  1. Inject 30 errors RIGHT NOW"
echo "  2. Wait 15 seconds for monitoring detection"  
echo "  3. Check if outage was declared"
echo ""

# Step 1: Inject
echo "Step 1: Injecting errors..."
python3 inject_live.py payment-service 30

# Step 2: Wait
echo ""
echo "Step 2: Waiting 15 seconds for monitoring loop..."
for i in {15..1}; do
    echo -ne "  ⏰ $i seconds remaining...\r"
    sleep 1
done
echo ""

# Step 3: Check
echo "Step 3: Checking for detected incidents..."
curl -s http://localhost:5001/api/monitor/incidents | python3 -m json.tool | head -50

echo ""
echo "Also check: http://localhost:3002/live-monitor"
echo ""
