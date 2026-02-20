# 🚀 Quick Setup: Agent-Based Detection

## Step 1: Add Kibana URL to .env

Add this line to `backend/.env`:

```bash
KIBANA_URL=https://my-observability-project-d22085.kb.asia-southeast1.gcp.elastic.cloud
```

**Full .env should have:**
```bash
ELASTICSEARCH_URL=https://...
ELASTICSEARCH_API_KEY=...
KIBANA_URL=https://my-observability-project-d22085.kb.asia-southeast1.gcp.elastic.cloud
AGENT_ID=your-agent-id-here
```

## Step 2: Register Detection Tools

```bash
cd enterprise-memory-os/scripts
python3 register_detection_tools.py
```

This registers:
- `incident_detector` - Finds services with >15 errors
- `service_health_monitor` - Overall system health

## Step 3: Add Tools to Your Agent in Kibana

1. Open Kibana: https://my-observability-project-d22085.kb.asia-southeast1.gcp.elastic.cloud
2. Go to: **Stack Management** → **Agent Builder** → **Agents**
3. Edit your `organizational.memory.agent`
4. Click **Add Tool**
5. Add these tools:
   - ✅ `incident_detector`
   - ✅ `service_health_monitor`
   - ✅ `memory.historical_incident_patterns` (if not already added)
   - ✅ `memory.incident_similarity` (if not already added)

## Step 4: Update Backend to Use Agent Detection

Edit `backend/app.py` - change this line:

**OLD:**
```python
from monitor.incident_detector import IncidentDetector

detector = IncidentDetector(
    es_client=es,
    agent_id=os.getenv('AGENT_ID'),
    kibana_url=os.getenv('KIBANA_URL'),
    api_key=ES_API_KEY
)
```

**NEW:**
```python
from monitor.agent_detector import AgentBasedDetector

detector = AgentBasedDetector(
    kibana_url=os.getenv('KIBANA_URL'),
    api_key=ES_API_KEY,
    agent_id=os.getenv('AGENT_ID')
)
```

## Step 5: Test It!

```bash
# Terminal 1: Start backend
cd enterprise-memory-os/backend
python3 app.py

# Terminal 2: Inject errors
cd enterprise-memory-os/scripts/demo
source ../backend/venv/bin/activate
python3 inject_live.py payment-service 30

# Wait 15 seconds, then check:
curl http://localhost:5001/api/monitor/incidents | python3 -m json.tool
```

## How It Works

```
Every 15 seconds:
  Python → "Agent, check for incidents"
    ↓
  Agent → Uses incident_detector ES|QL tool
    ↓
  Tool → Queries Elasticsearch for errors
    ↓
  Agent → Analyzes results + suggests solutions
    ↓
  Python → Stores incidents
    ↓
  Frontend → Displays to user
```

## Troubleshooting

### "Agent API failed"
- Check KIBANA_URL is correct in .env
- Check AGENT_ID is correct
- Verify API_KEY has permissions

### "No incidents detected"
- Check errors were actually injected (look at timestamps)
- Verify ES|QL tool is registered
- Verify tool is added to agent

### "Agent timeout"
- Normal if agent is busy - it will retry in 15 sec
- Check Kibana Agent Builder console for errors

## Next Steps

Once working, you can:
- Adjust detection threshold (change >15 to >10, etc.)
- Add more ES|QL tools for smarter detection
- Customize agent's analysis prompts
- Add cascade failure detection

---

**The key insight:** Agent = Smart Detector, Python = Simple Trigger
