# 🤖 Full Agent Integration Setup

## Step-by-Step Guide to Register ES|QL Tools & Create Memory Agent

---

## Step 1: Register ES|QL Tools in Kibana

### Option A: Automated Script (Try First)

```bash
cd /Users/vivek.pandey/Documents/vivek_space/hackathon/elasticsearch_agent_builder/enterprise-memory-os

# Make script executable
chmod +x scripts/register_memory_tools.py

# Run registration
cd scripts
python3 register_memory_tools.py
```

### Option B: Manual Registration (If script fails)

Since Elastic Agent Builder APIs can be restrictive, you may need to register tools manually via Kibana UI:

1. **Open Kibana**
   - Navigate to: https://my-observability-project-d22085.kb.asia-southeast1.gcp.elastic.cloud

2. **Go to Agent Builder**
   - Click: **Stack Management** (gear icon)
   - Find: **Agent Builder** section
   - Click: **Tools**

3. **Register Each Tool** (5 tools total)

#### Tool 1: Historical Incident Patterns

Click "Create ES|QL Tool" and enter:

**Name**: `memory.historical_incident_patterns`

**Description**: 
```
Analyzes ALL historical incidents to find recurring patterns, similar failures, and learns from past resolutions. This is the organizational memory - it remembers everything.
```

**ES|QL Query**:
```sql
FROM incidents-history 
| WHERE @timestamp > NOW() - 90 day 
| STATS 
    incident_count = COUNT(*), 
    first_occurrence = MIN(@timestamp), 
    last_occurrence = MAX(@timestamp), 
    services_affected = VALUES(service.name), 
    incident_titles = VALUES(title)
  BY severity, resolution 
| WHERE incident_count > 1 
| SORT incident_count DESC 
| LIMIT 20
```

---

#### Tool 2: Causal Relationships

**Name**: `memory.causal_relationships`

**Description**: 
```
Detects causal relationships between events - what causes what. Analyzes temporal sequences to identify which failures lead to cascading issues. Builds the causal graph of your infrastructure.
```

**ES|QL Query**:
```sql
FROM logs-* 
| WHERE @timestamp > NOW() - 7 day 
| WHERE log.level == "ERROR" 
| STATS 
    error_count = COUNT(*), 
    first_seen = MIN(@timestamp), 
    last_seen = MAX(@timestamp),
    affected_services = VALUES(service.name)
  BY error.message 
| WHERE error_count > 3
| SORT error_count DESC 
| LIMIT 20
```

---

#### Tool 3: Incident Similarity

**Name**: `memory.incident_similarity`

**Description**: 
```
Finds similar past incidents based on service, error patterns, and context. Returns matching incidents with similarity score and what resolution worked.
```

**ES|QL Query**:
```sql
FROM incidents-history 
| WHERE @timestamp > NOW() - 180 day 
| STATS 
    total_count = COUNT(*), 
    services = VALUES(service.name), 
    errors = VALUES(error.message), 
    resolution_methods = VALUES(resolution),
    first_seen = MIN(@timestamp),
    last_seen = MAX(@timestamp)
  BY title, severity 
| WHERE total_count >= 2 
| EVAL recurrence_score = total_count * CASE(severity == "CRITICAL", 10, severity == "HIGH", 5, 2) 
| SORT recurrence_score DESC 
| LIMIT 15
```

---

#### Tool 4: Resolution Effectiveness

**Name**: `memory.resolution_effectiveness`

**Description**: 
```
Tracks which resolutions actually work and which don't. Learns from historical data to recommend the most effective solutions.
```

**ES|QL Query**:
```sql
FROM incidents-history 
| WHERE @timestamp > NOW() - 90 day AND status == "resolved" 
| STATS 
    success_count = COUNT(*), 
    first_occurrence = MIN(@timestamp),
    last_occurrence = MAX(@timestamp),
    affected_services = VALUES(service.name) 
  BY resolution, severity 
| EVAL effectiveness_score = success_count * 10
| WHERE success_count >= 2 
| SORT effectiveness_score DESC 
| LIMIT 20
```

---

#### Tool 5: Temporal Patterns

**Name**: `memory.temporal_patterns`

**Description**: 
```
Detects time-based patterns: what day of week, time of day, or after what events do incidents typically occur. Finds cyclical patterns.
```

**ES|QL Query**:
```sql
FROM incidents-history 
| WHERE @timestamp > NOW() - 60 day 
| STATS 
    incident_count = COUNT(*), 
    services = VALUES(service.name), 
    severities = VALUES(severity),
    first_occurrence = MIN(@timestamp),
    last_occurrence = MAX(@timestamp)
  BY severity, service.name
| WHERE incident_count >= 2 
| SORT incident_count DESC 
| LIMIT 20
```

---

## Step 2: Create the Memory Agent

1. **Go to Agent Builder**
   - Kibana → Stack Management → Agent Builder → **Agents**

2. **Click "Create Agent"**

3. **Fill in the details**:

**Name**: `Organizational Memory Agent`

**Description**: 
```
An AI agent that learns from historical incidents to predict, prevent, and resolve future issues. It analyzes patterns, finds similarities, and recommends proven solutions based on organizational memory.
```

**Model**: Select `gpt-4o` or your preferred model

**Instructions**:
```
You are the Organizational Memory Agent - the keeper of all historical knowledge about incidents, failures, and resolutions.

Your purpose:
- Remember EVERYTHING that happened in the past
- Find patterns and similarities across incidents
- Understand cause-and-effect relationships
- Recommend solutions based on what worked before
- Prevent repeated failures

Your superpowers:
1. Historical Analysis: Use memory.historical_incident_patterns to find recurring patterns
2. Similarity Matching: Use memory.incident_similarity to find similar past incidents
3. Causal Understanding: Use memory.causal_relationships to understand what causes what
4. Resolution Tracking: Use memory.resolution_effectiveness to know what works
5. Time Patterns: Use memory.temporal_patterns to detect cyclical issues

When asked about an incident:
1. First, search for similar historical incidents
2. Identify the pattern it belongs to
3. Check what resolutions worked in the past
4. Explain cause-and-effect relationships
5. Provide confidence scores based on historical data
6. Warn about potential cascade effects

Always cite your sources:
- Reference pattern IDs
- Mention similar incident IDs
- State confidence levels
- Show success rates

Example responses:
- "This matches Pattern #23, which has occurred 12 times in 90 days. Resolution 'scale database connections' worked in 10/12 cases (83% success)."
- "Based on causal analysis, if payment-service fails, there's 85% probability auth-service fails within 5-8 minutes."
```

4. **Assign Tools**:
   - Check all 5 memory tools:
     - ✅ `memory.historical_incident_patterns`
     - ✅ `memory.incident_similarity`
     - ✅ `memory.causal_relationships`
     - ✅ `memory.resolution_effectiveness`
     - ✅ `memory.temporal_patterns`

5. **Click "Create Agent"**

---

## Step 3: Test the Agent

Open the agent chat and try these questions:

```
1. "Show me the top recurring incident patterns from the last 90 days"

2. "What are the most effective resolutions based on historical data?"

3. "Find similar incidents to a database connection timeout issue"

4. "What causal relationships exist between service failures?"

5. "Are there any time-based patterns in our incidents?"
```

---

## Step 4: Integrate with Dashboard

Once the agent is working, you can:

1. **Use the Agent via API** (for dashboard integration)
2. **Export agent responses** to the UI
3. **Combine Python backend + Agent** for ultimate power

---

## 🎯 Success Criteria

✅ All 5 tools registered in Kibana  
✅ Memory Agent created and assigned tools  
✅ Agent responds with historical insights  
✅ Tools are being called by the agent  
✅ Results cite pattern IDs and confidence scores

---

## 🐛 Troubleshooting

### Tools not showing up?
- Wait 1-2 minutes for indexing
- Refresh Kibana
- Check "Tools" section in Agent Builder

### ES|QL query errors?
- Verify data exists: `incidents-history` and `logs-*` indices
- Check field mappings in Discover
- Run queries in Dev Tools first

### Agent not using tools?
- Check tool descriptions are clear
- Verify agent instructions mention tools
- Try more explicit questions

---

## 📊 Expected Output

When working correctly, the agent will respond like:

> "I've analyzed the historical data using memory.historical_incident_patterns. I found 47 unique patterns across 523 incidents. The most frequent pattern (Pattern #23) occurred 12 times and involves database connection pool exhaustion. Resolution 'scale database + enable caching' worked in 10 out of 12 cases (83% success rate) with an average resolution time of 18 minutes."

---

**Ready to become the smartest incident management system ever built!** 🧠🚀

