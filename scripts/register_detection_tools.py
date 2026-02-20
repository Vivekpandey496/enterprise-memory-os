#!/usr/bin/env python3
"""
Register Incident Detection ES|QL Tools with Kibana Agent Builder
"""
import os
import sys
import requests
import json
from dotenv import load_dotenv

# Load environment from backend
backend_dir = os.path.join(os.path.dirname(__file__), '..', 'backend')
env_path = os.path.join(backend_dir, '.env')
load_dotenv(env_path)

KIBANA_URL = os.getenv('KIBANA_URL')
API_KEY = os.getenv('ELASTICSEARCH_API_KEY')

print("🔧 Registering Incident Detection Tools")
print("=" * 60)
print(f"Kibana: {KIBANA_URL}")
print("=" * 60)

# Detection tools to register
TOOLS = [
    {
        "name": "incident_detector",
        "description": "Detects active incidents and outages by finding services with high error rates in the last 2 minutes. Returns services exceeding error thresholds (>15 errors = OUTAGE).",
        "query": 'FROM logs-demo | WHERE @timestamp > NOW() - 2 minutes AND log.level IN ("ERROR", "FATAL") | STATS error_count = COUNT(*), error_messages = VALUES(error.message) BY service.name | WHERE error_count > 15 | EVAL severity = CASE(error_count > 50, "CRITICAL", error_count > 30, "HIGH", "MEDIUM") | SORT error_count DESC | LIMIT 20'
    },
    {
        "name": "service_health_monitor",
        "description": "Real-time health monitoring of all services. Shows error rates, warning counts, and service status over the last 5 minutes. Use this to get a quick overview of system health.",
        "query": 'FROM logs-demo | WHERE @timestamp > NOW() - 5 minutes | STATS total_logs = COUNT(*), errors = COUNT_DISTINCT(CASE(log.level == "ERROR" OR log.level == "FATAL", message, null)), warnings = COUNT_DISTINCT(CASE(log.level == "WARN", message, null)), info = COUNT_DISTINCT(CASE(log.level == "INFO", message, null)) BY service.name | EVAL error_rate = ROUND(errors * 100.0 / total_logs, 2), health_status = CASE(errors > 15, "OUTAGE", errors > 5, "DEGRADED", "HEALTHY") | SORT errors DESC'
    }
]

headers = {
    'Authorization': f'ApiKey {API_KEY}',
    'Content-Type': 'application/json',
    'kbn-xsrf': 'true'
}

print("\n📝 Registering tools...\n")

for tool in TOOLS:
    print(f"  → {tool['name']}...")
    
    payload = {
        "name": tool['name'],
        "description": tool['description'],
        "type": "esql",
        "query": tool['query']
    }
    
    try:
        # Try to create the tool
        response = requests.post(
            f"{KIBANA_URL}/api/agent_builder/tools",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.ok:
            print(f"    ✅ Registered successfully!")
        elif response.status_code == 409:
            print(f"    ⚠️  Already exists (this is OK)")
        else:
            print(f"    ❌ Failed: {response.status_code}")
            print(f"       {response.text[:200]}")
    except Exception as e:
        print(f"    ❌ Error: {e}")

print("\n" + "=" * 60)
print("✅ Tool registration complete!")
print("\n📋 Next Steps:")
print("  1. Go to Kibana → Agent Builder → Tools")
print("  2. Verify tools are registered")
print("  3. Add them to your agent's available tools")
print("=" * 60)
