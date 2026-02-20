#!/usr/bin/env python3
"""
Register ES|QL Tools and Create Memory Agent via Agent Builder API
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

print("=" * 80)
print("🧠 Enterprise Memory OS - Full Agent Setup")
print("=" * 80)
print(f"Kibana URL: {KIBANA_URL}")
print("=" * 80)

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# ES|QL tools to register
TOOLS = [
    {
        "file": "../tools/esql/historical-incident-patterns.json",
        "name": "memory.historical_incident_patterns"
    },
    {
        "file": "../tools/esql/causal-relationship-detector.json",
        "name": "memory.causal_relationships"
    },
    {
        "file": "../tools/esql/incident-similarity-matcher.json",
        "name": "memory.incident_similarity"
    },
    {
        "file": "../tools/esql/resolution-effectiveness.json",
        "name": "memory.resolution_effectiveness"
    },
    {
        "file": "../tools/esql/temporal-pattern-detector.json",
        "name": "memory.temporal_patterns"
    }
]

print("\n🔧 STEP 1: Registering ES|QL Tools")
print("=" * 80)

registered_tools = []
failed_tools = []

for tool_info in TOOLS:
    tool_file = os.path.join(script_dir, tool_info['file'])
    
    print(f"\n📤 Registering: {tool_info['name']}")
    
    try:
        # Read tool definition
        with open(tool_file, 'r') as f:
            tool_def = json.load(f)
        
        # Try Agent Builder Tools API
        url = f"{KIBANA_URL}/api/agent_builder/tools"
        
        # Payload for Agent Builder
        payload = {
            "id": tool_def['name'],  # Use name as ID
            "name": tool_def['name'],
            "description": tool_def['description'],
            "type": "esql",
            "configuration": {
                "query": tool_def['definition']
            }
        }
        
        print(f"   Payload: {json.dumps(payload, indent=2)[:200]}...")
        
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code in [200, 201]:
            print(f"   ✅ SUCCESS!")
            result = response.json()
            registered_tools.append({
                'name': tool_def['name'],
                'id': result.get('id', tool_def['name'])
            })
        else:
            print(f"   ❌ Failed: {response.text[:300]}")
            failed_tools.append(tool_def)
            
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        failed_tools.append(tool_def)

print("\n" + "=" * 80)
print("📊 TOOL REGISTRATION SUMMARY")
print("=" * 80)
print(f"✅ Successfully registered: {len(registered_tools)}")
for tool in registered_tools:
    print(f"   - {tool['name']}")

if failed_tools:
    print(f"\n⚠️ Failed: {len(failed_tools)}")
    for tool in failed_tools:
        print(f"   - {tool['name']}")

# Only proceed to agent creation if at least some tools were registered
if len(registered_tools) >= 3:
    print("\n" + "=" * 80)
    print("🤖 STEP 2: Creating Organizational Memory Agent")
    print("=" * 80)
    
    # Load agent definition
    agent_file = os.path.join(script_dir, '../agents/organizational-memory-agent.json')
    
    try:
        with open(agent_file, 'r') as f:
            agent_def = json.load(f)
        
        # Create agent via API
        url = f"{KIBANA_URL}/api/agent_builder/agents"
        
        # Use the tool IDs we just registered
        tool_ids = [tool['id'] for tool in registered_tools]
        
        payload = {
            "name": agent_def['name'],
            "instructions": agent_def['instructions'],
            "model": agent_def.get('model', 'gpt-4o'),
            "tools": tool_ids
        }
        
        print(f"\n📤 Creating agent: {agent_def['name']}")
        print(f"   Model: {payload['model']}")
        print(f"   Tools: {len(tool_ids)} tools assigned")
        
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code in [200, 201]:
            result = response.json()
            agent_id = result.get('id', 'unknown')
            print(f"   ✅ SUCCESS!")
            print(f"   Agent ID: {agent_id}")
            
            print("\n" + "=" * 80)
            print("🎉 SETUP COMPLETE!")
            print("=" * 80)
            print(f"✅ Registered {len(registered_tools)} ES|QL tools")
            print(f"✅ Created Organizational Memory Agent")
            print(f"\n🧪 Test the agent in Kibana:")
            print(f"   1. Go to: {KIBANA_URL}")
            print(f"   2. Navigate to: Agent Builder → Agents")
            print(f"   3. Select: {agent_def['name']}")
            print(f"   4. Try: 'Show me the top recurring incident patterns'")
            print("=" * 80)
            
        else:
            print(f"   ❌ Failed: {response.text[:500]}")
            print("\n⚠️ Agent creation failed. You can create it manually:")
            print(f"   File: {agent_file}")
            
    except Exception as e:
        print(f"   ❌ ERROR: {e}")
        print(f"\n⚠️ You can create the agent manually using:")
        print(f"   {agent_file}")

else:
    print("\n⚠️ Not enough tools registered to create agent")
    print("   Manual registration may be required via Kibana UI")

print("\n" + "=" * 80)
print("📝 MANUAL FALLBACK INSTRUCTIONS")
print("=" * 80)
print("If automatic registration failed, follow AGENT_SETUP.md:")
print(f"   {os.path.join(script_dir, '../AGENT_SETUP.md')}")
print("=" * 80)

