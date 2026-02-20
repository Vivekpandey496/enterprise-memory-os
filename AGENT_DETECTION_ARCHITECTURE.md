# 🤖 Agent-Based Detection Architecture

## How It Works

```
┌─────────────────────────────────────────────────────────────┐
│                    DETECTION FLOW                            │
└─────────────────────────────────────────────────────────────┘

Step 1: TRIGGER (Python Thread)
────────────────────────────────
  Every 15 seconds:
  └─> Python thread wakes up
      └─> Calls Agent API with: "Check for incidents"

Step 2: AGENT THINKS (AI Agent)
────────────────────────────────
  Agent receives request:
  └─> "I need to check for incidents"
      └─> Sees available tool: "incident_detector"
          └─> Decides to use it
              
Step 3: ES|QL TOOL RUNS (Elasticsearch)
────────────────────────────────────────
  incident_detector tool executes:
  └─> FROM logs-demo 
      WHERE @timestamp > NOW() - 2 minutes
      AND log.level IN ("ERROR", "FATAL")
      └─> Returns: Services with >15 errors
      
Step 4: AGENT ANALYZES (AI Agent)
────────────────────────────────
  Agent receives ES|QL results:
  └─> "payment-service has 30 errors!"
      └─> Uses memory.historical_incident_patterns
          └─> Finds similar past incidents
              └─> Suggests solution
              
Step 5: RESPONSE STORED (Python)
────────────────────────────────
  Python receives agent response:
  └─> Parses for incidents
      └─> Stores in active_incidents{}
          └─> Frontend polls and displays
```

## Benefits of This Approach

✅ **Agent does smart detection** - Uses ES|QL + AI analysis
✅ **Python just triggers** - Simple, reliable loop
✅ **No complex threading** - Agent handles the hard stuff
✅ **Leverages your existing setup** - Uses tools you already have
✅ **Scales better** - Can add more tools without changing code

## Components

### 1. ES|QL Tools (Elasticsearch)
- `incident_detector` - Finds services with >15 errors
- `service_health_monitor` - Overall system health
- `historical_incident_patterns` - Past incidents
- `incident_similarity` - Similar cases

### 2. AI Agent (Kibana Agent Builder)
- Receives trigger from Python
- Chooses which tools to use
- Analyzes results intelligently
- Returns structured response

### 3. Python Trigger (Backend)
- Lightweight loop every 15 sec
- Calls agent
- Stores incidents
- Serves API for frontend

### 4. Frontend (Next.js)
- Polls Python API
- Displays active incidents
- Shows agent analysis

## Setup Steps

1. **Register Detection Tools**
   ```bash
   cd enterprise-memory-os/scripts
   python3 register_detection_tools.py
   ```

2. **Add Tools to Agent**
   - Go to Kibana → Agent Builder
   - Edit your agent
   - Add tools: `incident_detector`, `service_health_monitor`

3. **Update Backend** 
   - Use `AgentBasedDetector` instead of `IncidentDetector`
   - Already done in app.py!

4. **Test It**
   ```bash
   # Start backend
   cd enterprise-memory-os/backend
   python3 app.py
   
   # Inject errors (different terminal)
   cd enterprise-memory-os/scripts/demo
   ./outage_payment_service.sh
   
   # Watch agent detect it!
   # Check: http://localhost:3002/live-monitor
   ```

## Why This Solves Your Problem

### Old Approach (Python Threading)
```python
while monitoring:
    query_elasticsearch()  # ❌ Manual queries
    check_thresholds()      # ❌ Hard-coded rules
    detect_patterns()       # ❌ Complex logic
    sleep(10)
```

### New Approach (Agent Triggering)
```python
while monitoring:
    agent.ask("Check for incidents")  # ✅ Agent does everything!
    sleep(15)
```

**The agent is your incident detector!** 🎯
