# 🎬 Demo Error Injection Scripts

Quick scripts to simulate service outages for live demonstrations.

## 🚀 Quick Start

```bash
# Run any script to trigger an outage
./outage_payment_service.sh
./outage_database_service.sh
./outage_notification_service.sh
```

Then check the Live Monitor at: **http://localhost:3002/live-monitor**

---

## 📜 Available Scripts

### 1. `outage_payment_service.sh`
**Simulates:** Payment processing failure  
**Errors:** Database connection pool exhaustion, Payment gateway timeout  
**Cascade:** Affects database-service and notification-service  
**Good for:** Showing pattern matching and resolution recommendations

### 2. `outage_database_service.sh` ⚡
**Simulates:** Database service failure (ROOT CAUSE)  
**Errors:** Connection timeouts, Query failures, Deadlocks  
**Cascade:** Affects api-gateway, user-service, payment-service  
**Good for:** Showing cascade prediction and root cause analysis

### 3. `outage_notification_service.sh`
**Simulates:** Notification system memory leak  
**Errors:** Out of memory, SMTP timeouts, Queue full  
**Cascade:** Affects user-service  
**Good for:** Showing resource exhaustion detection

---

## 🛠️ Interactive Mode

Run the main script without arguments for an interactive menu:

```bash
cd /path/to/enterprise-memory-os/scripts/demo
python3 inject_errors.py
```

**Options:**
- Choose any service from the list
- Select **Quick spike** (30 errors instantly) or **Sustained outage** (2 minutes)
- System will auto-detect and call AI agent

---

## 🔧 Advanced Usage

### Inject Errors Programmatically

```bash
# Quick spike (instant outage)
python3 inject_errors.py payment-service quick

# Sustained outage
python3 inject_errors.py database-service sustained 120  # 120 seconds
```

### Custom Error Count

```python
# Edit inject_errors.py
quick_spike('payment-service', count=50)  # More intense
```

---

## 📊 What Happens When You Run a Script

1. **Errors Injected** → Elasticsearch `logs-demo` index
2. **Monitor Detects** → Within 10-20 seconds
3. **Outage Declared** → Backend logs `🚨 OUTAGE DECLARED`
4. **AI Agent Called** → Analyzes historical data
5. **Solution Shown** → Live Monitor displays recommendation

**Timeline:**
```
0s    - Run script
5s    - Errors appear in Elasticsearch
15s   - Monitor detects spike, declares outage
20s   - AI agent called
35s   - AI analysis complete
40s   - Solution displayed on UI
```

---

## 🎭 Demo Tips

### For Best Results:

1. **Keep monitor open** before triggering outage (http://localhost:3002/live-monitor)
2. **Show backend terminal** - See real-time detection logs
3. **Explain the cascade** - How one service affects others
4. **Highlight AI tools** - Which ES|QL queries it's using
5. **Show confidence score** - Based on historical data

### Demo Script:

> "Let me simulate a payment service outage... [run script]  
> Notice how within 15 seconds, the system detects the error spike...  
> Now the AI agent is searching through 90 days of historical incidents...  
> Here's the recommendation - it found 12 similar cases, 10 were resolved by scaling connections.  
> That's an 83% confidence score based on real data."

---

## 🐛 Troubleshooting

### "Outage not detected"

**Check:**
```bash
# 1. Verify logs were indexed
curl -X GET "$KIBANA_URL/api/console/proxy?path=logs-demo/_count&method=GET" \
  -H "Authorization: ApiKey $ELASTICSEARCH_API_KEY"

# 2. Check monitor status
curl http://localhost:5001/api/monitor/status

# 3. Restart monitor
curl -X POST http://localhost:5001/api/monitor/start
```

### "Script fails with module not found"

**Fix:**
```bash
# Install dependencies
pip install elasticsearch python-dotenv

# Or use virtual environment
cd enterprise-memory-os/backend
source venv/bin/activate  # or 'venv\Scripts\activate' on Windows
```

### "Permission denied"

**Fix:**
```bash
chmod +x *.sh
```

---

## 🔄 Reset / Cleanup

To clear all incidents and start fresh:

```bash
# Delete old logs (optional, they auto-rotate)
curl -X DELETE "$KIBANA_URL/api/console/proxy?path=logs-demo&method=DELETE" \
  -H "Authorization: ApiKey $ELASTICSEARCH_API_KEY"

# Restart data stream
cd ../
python3 realistic_data_stream.py
```

---

## 🎯 Service Details

Each service has:
- **5 realistic error messages** (rotating)
- **Cascade targets** (dependent services that fail next)
- **Configurable thresholds** (edit `inject_errors.py`)

**All 8 Services Available:**
1. payment-service
2. database-service
3. notification-service
4. api-gateway
5. auth-service
6. user-service
7. inventory-service
8. checkout-service

---

## 🚀 Create Your Own Scenario

Add to `inject_errors.py`:

```python
SERVICES = {
    'your-new-service': {
        'errors': [
            'Your custom error message 1',
            'Your custom error message 2',
        ],
        'cascade': ['dependent-service-1']
    }
}
```

Then create a shell script:

```bash
#!/bin/bash
echo "🔥 Triggering your-new-service outage..."
cd "$(dirname "$0")"
python3 inject_errors.py your-new-service quick
```

---

**Happy Demo-ing! 🎬**

For full demo guide, see: `LIVE_DEMO_OUTAGE_DETECTION.md`
