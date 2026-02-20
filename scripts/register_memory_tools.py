#!/usr/bin/env python3
"""
Register Enterprise Memory OS ES|QL Tools in Kibana
"""

import os
import json
import requests
from dotenv import load_dotenv

# Load environment
load_dotenv()

KIBANA_URL = os.getenv('KIBANA_URL')
ELASTICSEARCH_API_KEY = os.getenv('ELASTICSEARCH_API_KEY')

headers = {
    "Authorization": f"ApiKey {ELASTICSEARCH_API_KEY}",
    "Content-Type": "application/json",
    "kbn-xsrf": "true",
    "elastic-api-version": "2023-10-31"
}

# ES|QL tools to register
TOOLS = [
    {
        "file": "../tools/esql/historical-incident-patterns.json",
        "description": "Historical Pattern Analyzer"
    },
    {
        "file": "../tools/esql/causal-relationship-detector.json",
        "description": "Causal Relationship Detector"
    },
    {
        "file": "../tools/esql/incident-similarity-matcher.json",
        "description": "Incident Similarity Matcher"
    },
    {
        "file": "../tools/esql/resolution-effectiveness.json",
        "description": "Resolution Effectiveness Tracker"
    },
    {
        "file": "../tools/esql/temporal-pattern-detector.json",
        "description": "Temporal Pattern Detector"
    }
]

print("=" * 80)
print("🧠 Enterprise Memory OS - Tool Registration")
print("=" * 80)
print(f"Kibana URL: {KIBANA_URL}")
print(f"Registering {len(TOOLS)} ES|QL tools...")
print("=" * 80)

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

registered_tools = []
failed_tools = []

for tool_info in TOOLS:
    tool_file = os.path.join(script_dir, tool_info['file'])
    
    print(f"\n📤 Registering: {tool_info['description']}")
    print(f"   File: {tool_file}")
    
    try:
        # Read tool definition
        with open(tool_file, 'r') as f:
            tool_def = json.load(f)
        
        print(f"   Name: {tool_def['name']}")
        print(f"   Description: {tool_def['description'][:80]}...")
        
        # Register tool via Kibana API
        url = f"{KIBANA_URL}/api/actions/connector"
        
        # Create connector payload for ES|QL tool
        payload = {
            "name": tool_def['name'],
            "connector_type_id": ".gen-ai",  # May need adjustment based on Kibana version
            "config": {
                "description": tool_def['description'],
                "esql_query": tool_def['definition']
            }
        }
        
        # Try different API endpoints
        endpoints_to_try = [
            f"{KIBANA_URL}/api/actions/connector",
            f"{KIBANA_URL}/internal/elastic_assistant/tools",
            f"{KIBANA_URL}/api/elastic_assistant/tools",
        ]
        
        success = False
        for endpoint in endpoints_to_try:
            print(f"   Trying endpoint: {endpoint}")
            try:
                response = requests.post(
                    endpoint,
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                
                print(f"   Status: {response.status_code}")
                
                if response.status_code in [200, 201]:
                    print(f"   ✅ SUCCESS!")
                    registered_tools.append(tool_def['name'])
                    success = True
                    break
                else:
                    print(f"   Response: {response.text[:200]}")
            except Exception as e:
                print(f"   Error: {e}")
        
        if not success:
            print(f"   ❌ FAILED - Manual registration required")
            failed_tools.append({
                'name': tool_def['name'],
                'file': tool_file,
                'definition': tool_def
            })
            
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        failed_tools.append({
            'name': tool_info['description'],
            'error': str(e)
        })

print("\n" + "=" * 80)
print("📊 REGISTRATION SUMMARY")
print("=" * 80)
print(f"✅ Successfully registered: {len(registered_tools)}")
for tool in registered_tools:
    print(f"   - {tool}")

if failed_tools:
    print(f"\n⚠️ Failed to register: {len(failed_tools)}")
    print("\n📋 MANUAL REGISTRATION INSTRUCTIONS:")
    print("=" * 80)
    print("Go to Kibana → Stack Management → Agent Builder → Tools")
    print("For each tool below, click 'Create ES|QL Tool' and paste:")
    print()
    
    for i, tool in enumerate(failed_tools):
        if 'definition' in tool:
            print(f"\n🔧 Tool {i+1}: {tool['name']}")
            print(f"Description: {tool['definition']['description']}")
            print(f"\nES|QL Query:")
            print("-" * 80)
            print(tool['definition']['definition'])
            print("-" * 80)

print("\n" + "=" * 80)
print("NEXT STEPS:")
print("=" * 80)
print("1. Verify tools in Kibana UI: Stack Management → Agent Builder → Tools")
print("2. Create the Memory Agent: Use create_memory_agent.py")
print("3. Test the agent with memory-based queries")
print("=" * 80)
