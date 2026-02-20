# 🚨 Live Outage Detection & AI Response - Demo Guide

## 🎯 **What This Does**

This system **automatically detects service outages** in real-time and **calls your AI agent** to:
- Find similar historical incidents
- Identify recurring patterns
- Recommend proven solutions
- Predict cascade failures
- Provide confidence scores

---

## 🏃 **Quick Start (30 seconds)**

### 1. Start All Services

```bash
# Terminal 1: Backend (if not running)
cd enterprise-memory-os/backend
python3 app.py

# Terminal 2: Frontend (if not running)
cd enterprise-memory-os
npm run dev

# Terminal 3: Data stream (if not running)
cd enterprise-memory-os/scripts
python3 realistic_data_stream.py
```

### 2. Open Live Monitor

Navigate to: **http://localhost:3002/live-monitor**

You should see "✅ All Systems Operational"

### 3. Trigger an Outage

In a new terminal:

```bash
cd enterprise-memory-os/scripts/demo
./outage_payment_service.sh
```

### 4. Watch the Magic ✨

Within 10-20 seconds, you'll see:

1. **🔥 OUTAGE DECLARED** - System detects error spike
2. **🤖 AI ANALYZING** - Agent searches historical data
3. **✅ SOLUTION READY** - AI provides recommendations

---

## 🎬 **Demo Scenarios**

### Scenario 1: Payment Service Outage
**Best for showing: Pattern matching & resolution recommendations**

```bash
./outage_payment_service.sh
```

**What happens:**
- 30+ errors injected instantly
- System declares OUTAGE within 20 seconds
- AI finds similar past incidents
- Recommends proven solution (e.g., "Scale database connections")
- Shows confidence score based on historical data

**Demo talking points:**
- "Watch how fast it detects the outage..."
- "The AI is now searching through 90 days of historical incidents..."
- "Here's the solution that worked 10 out of 12 times before..."

---

### Scenario 2: Database Service Outage (CASCADE)
**Best for showing: Cascade prediction & multi-service impact**

```bash
./outage_database_service.sh
```

**What happens:**
- Database errors trigger
- System detects **CASCADE FAILURE** to multiple services
- AI identifies root cause
- Predicts which other services will fail
- Recommends prevention steps

**Demo talking points:**
- "Database is the root cause - watch the cascade..."
- "AI predicts 3 more services will fail within 5 minutes..."
- "This pattern occurred 15 times before, here's what worked..."

---

### Scenario 3: Notification Service Memory Leak
**Best for showing: Resource exhaustion detection**

```bash
./outage_notification_service.sh
```

**What happens:**
- Memory errors detected
- AI identifies as "Out of memory" pattern
- Recommends immediate action
- Suggests long-term preventive measures

---

## 📊 **What The AI Agent Does**

When an outage is detected, the system automatically:

### 1. **Calls the Agent** with context:
```
🚨 URGENT INCIDENT - NEED IMMEDIATE RESPONSE

Service: payment-service
Severity: CRITICAL
Type: SERVICE_OUTAGE
Details: 30 errors detected in 2 minutes
Error Messages: Database connection pool exhausted, Payment timeout...
```

### 2. **Agent Uses Tools**:
- ✅ `memory.historical_incident_patterns` - Find recurring patterns
- ✅ `memory.incident_similarity` - Find similar past incidents  
- ✅ `memory.resolution_effectiveness` - Check what solutions worked
- ✅ `memory.causal_relationships` - Predict cascade risks
- ✅ `memory.temporal_patterns` - Check time-based patterns

### 3. **Agent Returns**:
```
Confidence Level: 85%
Similar Incidents: INC-10003, INC-10015 (both resolved)
Root Cause: Database connection pool exhaustion
Recommended Action: Scale database connection pool from 50 to 100
Expected Resolution Time: 12 minutes (based on history)
Cascade Risk: HIGH - auth-service likely to fail within 5-8 minutes
Escalate to Humans?: NO - high confidence in solution
```

---

## 🔥 **Outage Detection Thresholds**

The system declares an **OUTAGE** when:

| Condition | Threshold | Action |
|-----------|-----------|--------|
| Error spike | **>15 errors in 2 minutes** | Declare outage |
| CPU/Memory | **>90% for 3 minutes** | Declare resource outage |
| Error rate | **>20% of requests** | Declare service degradation |
| Cascade | **3+ services failing** | Declare cascade failure |

---

## 🎭 **Live Demo Script (3 minutes)**

### **Minute 0:00 - Setup**
> "Let me show you our AI-powered incident response system. Right now, all systems are operational."

*Show Live Monitor page with green status*

### **Minute 0:15 - Trigger Outage**
> "Let's simulate a real production outage in the payment service..."

```bash
./outage_payment_service.sh
```

*Show terminal output: "🔥 Injecting 30 errors"*

### **Minute 0:30 - Detection**
> "Watch this... within seconds, the system detects the error spike and declares an outage."

*Refresh Live Monitor - show red OUTAGE banner*

### **Minute 0:45 - AI Analysis**
> "Now here's the magic - it's automatically calling our AI agent to analyze historical data..."

*Show yellow "AI Analyzing" banner*

### **Minute 1:15 - Solution**
> "And here's the recommendation! The AI found 12 similar incidents in the past 90 days. 10 of them were resolved by scaling the database connection pool. It's giving us an 83% confidence score."

*Show green AI response with solution*

### **Minute 2:00 - Explain Tools**
> "Behind the scenes, the AI used 5 different ES|QL tools to query Elasticsearch - finding patterns, similarities, and proven solutions. It's like having a senior engineer with perfect memory of every past incident."

### **Minute 2:30 - Cascade Prediction**
> "It also warns us that if we don't act fast, the auth-service will likely fail within 5 minutes - based on 15 historical cascade patterns."

### **Minute 3:00 - Wrap Up**
> "In a real production environment, this would integrate with your deployment tools to auto-remediate, or alert the on-call engineer with actionable intelligence instead of just raw logs."

---

## 🛠️ **Technical Details**

### How It Works:

1. **Monitor Loop** (`incident_detector.py`)
   - Queries Elasticsearch every 10 seconds
   - Checks for error spikes, metric anomalies, cascades
   - Thresholds configurable

2. **Outage Declaration**
   - When threshold exceeded: `_declare_outage()`
   - Creates incident record
   - Logs to terminal

3. **AI Agent Call**
   - Builds context-rich question
   - Calls `/api/agent_builder/converse`
   - Waits for response (max 45 seconds)

4. **Frontend Display**
   - Polls `/api/monitor/incidents` every 5 seconds
   - Shows status: analyzing → solution_ready → resolved
   - Real-time updates

---

## 🎨 **Customization**

### Change Detection Thresholds

Edit `incident_detector.py`:

```python
# Line 84: Error spike threshold
if error_count > 15:  # Change to 10 for more sensitive

# Line 137: Metric threshold
if cpu > 90 or memory > 90:  # Change to 80 for earlier detection
```

### Add New Service

Edit `inject_errors.py`:

```python
SERVICES = {
    'your-service': {
        'errors': [
            'Your error message 1',
            'Your error message 2',
        ],
        'cascade': ['dependent-service-1', 'dependent-service-2']
    }
}
```

---

## 🐛 **Troubleshooting**

### "No incidents detected after triggering outage"

**Check:**
1. Is the monitor running? → `http://localhost:5001/api/monitor/status`
2. Are logs being indexed? → Check Kibana Discover for `logs-demo`
3. Check backend terminal for: `"🚨 OUTAGE DECLARED"`

**Fix:**
```bash
# Restart monitor
curl -X POST http://localhost:5001/api/monitor/start
```

### "AI Agent not responding"

**Check:**
1. Is agent created? → Kibana > AI Assistants
2. Agent ID correct? → Should be `organizational.memory.agent`
3. API key valid? → Check `.env`

**Logs:**
```bash
# Check backend terminal for:
❌ Agent call failed: 404
# or
✅ AI Agent Analysis Complete!
```

### "Cascade not showing"

**Note:** Cascade requires 3+ services failing within 5 minutes. Try:
```bash
./outage_database_service.sh
# Wait 30 seconds, then:
./outage_payment_service.sh
```

---

## 📈 **Metrics to Showcase**

| Metric | What It Shows |
|--------|---------------|
| **Detection Time** | How fast outage is declared (usually <20s) |
| **AI Response Time** | How long agent takes to analyze (usually 10-30s) |
| **Confidence Score** | Based on historical data volume |
| **Resolution Effectiveness** | Success rate of recommended solution |
| **Cascade Prediction** | Which services will fail next |

---

## 🚀 **Next Steps**

After demo, explain how this would integrate:

1. **Auto-Remediation**
   - Call Kubernetes API to scale pods
   - Restart services
   - Rollback deployments

2. **Alert Enrichment**
   - PagerDuty/Slack with AI recommendations
   - Include similar incident links
   - Runbook generation

3. **Feedback Loop**
   - Engineer marks solution as worked/didn't work
   - AI learns and improves confidence scores
   - Patterns refined over time

---

## 🏆 **Why This Wins the Hackathon**

✅ **Multi-step AI Agent** - Uses 5 ES|QL tools orchestrated
✅ **Real-world Use Case** - Production outage response
✅ **Historical Learning** - Gets smarter over time
✅ **Cascade Prevention** - Predicts downstream impacts
✅ **Actionable Intelligence** - Not just alerts, but solutions
✅ **Confidence Scoring** - Based on real data
✅ **Live Demo-able** - Works in real-time, not just screenshots

---

**Ready to impress the judges? Run the demo! 🎬**

```bash
./outage_payment_service.sh
```
