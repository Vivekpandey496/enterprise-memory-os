# 🧠 Enterprise Memory OS

**An AI-powered incident intelligence platform that learns from every outage, performs real-time detection, and provides instant solutions based on organizational history.**

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Elasticsearch](https://img.shields.io/badge/Elasticsearch-8.x-005571?logo=elasticsearch)
![Next.js](https://img.shields.io/badge/Next.js-16-black?logo=next.js)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python)

---

## 🎯 What It Does

Enterprise Memory OS transforms your incident history into a living knowledge base that:

- **🚨 Detects Outages in Real-Time** - Sub-20 second detection across 7 microservices
- **🤖 AI-Powered Root Cause Analysis** - Leverages Kibana AI Agent with custom ES|QL tools
- **📊 Pattern Recognition** - Identifies recurring issues across 150+ historical incidents
- **🔮 Counterfactual Analysis** - "What if we scaled 5 minutes earlier?" scenario testing
- **📝 Auto-Generated Postmortems** - Comprehensive incident reports with historical context
- **🔗 Causal Graph Visualization** - Maps dependencies and cascade failures
- **🧠 Self-Improving** - Learns from every resolution via engineer feedback loop

---

## 🏗️ Architecture

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│   Next.js UI    │─────▶│   Flask API      │─────▶│ Elasticsearch   │
│   (Port 3002)   │◀─────│   (Port 5001)    │◀─────│   (Cloud)       │
└─────────────────┘      └──────────────────┘      └─────────────────┘
                                   │
                                   │ Agent API
                                   ▼
                         ┌──────────────────┐
                         │  Kibana AI Agent │
                         │  w/ ES|QL Tools  │
                         └──────────────────┘
```

### Tech Stack

- **Frontend**: Next.js 16, TypeScript, React 19, TailwindCSS
- **Backend**: Flask, Python 3.10+, elasticsearch-py
- **Data Store**: Elasticsearch Cloud (3 indices)
- **AI/ML**: Kibana AI Agent Builder with custom ES|QL tools
- **Real-time**: Python threading for 10-second monitoring loops

---

## 🚀 Quick Start

### Prerequisites

- Node.js 18+
- Python 3.10+
- Elasticsearch Cloud account
- Kibana with AI Agent Builder enabled

### 1. Clone Repository

```bash
git clone <your-repo-url>
cd enterprise-memory-os
```

### 2. Setup Environment Variables

**Frontend** - Create `.env.local`:
```bash
cp .env.example .env.local
```

Edit `.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:5001
KIBANA_URL=https://your-project.kb.region.gcp.elastic.cloud
ELASTICSEARCH_API_KEY=your_api_key_here
```

**Backend** - Create `backend/.env`:
```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env`:
```
ELASTICSEARCH_URL=https://your-project.es.region.gcp.elastic.cloud
ELASTICSEARCH_API_KEY=your_api_key_here
```

### 3. Install Dependencies

**Frontend:**
```bash
npm install
```

**Backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Setup Kibana AI Agent

1. Go to Kibana → Management → AI Agent Builder
2. Create a new agent: "Organizational Memory Agent"
3. Add custom ES|QL tools (see `agents/organizational-memory-agent.json`)
4. Copy the Agent ID and add to your environment

### 5. Populate Sample Data (Optional)

```bash
cd scripts
python3 setup_sample_data.py  # Creates 150+ sample incidents
```

### 6. Run the Application

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
python3 app.py
```

**Terminal 2 - Frontend:**
```bash
npm run dev
```

**Terminal 3 - Real-time Data Stream (Optional):**
```bash
cd scripts
python3 realistic_data_stream.py
```

### 7. Access the Dashboard

Open your browser to: **http://localhost:3002**

---

## 📁 Project Structure

```
enterprise-memory-os/
├── app/                          # Next.js pages
│   ├── page.tsx                  # Main dashboard
│   ├── live-monitor/             # Real-time incident monitor
│   ├── patterns/                 # Historical patterns view
│   ├── counterfactual/           # "What if?" analysis
│   └── postmortem/               # AI-generated postmortems
├── backend/                      # Flask API
│   ├── app.py                    # Main API server
│   ├── analysis/                 # Historical data analysis
│   ├── monitor/                  # Real-time incident detection
│   ├── graph/                    # Causal graph builder
│   ├── postmortem/               # Postmortem generator
│   └── requirements.txt          # Python dependencies
├── scripts/                      # Utility scripts
│   ├── setup_sample_data.py      # Sample data generator
│   ├── realistic_data_stream.py  # Continuous log streaming
│   └── demo/                     # Demo error injection
│       └── inject_live.py        # Fast error injection
├── agents/                       # Kibana agent configs
│   └── organizational-memory-agent.json
└── tools/                        # ES|QL tool definitions
```

---

## 🎯 Key Features

### 1. Real-Time Incident Detection

Monitors 3 dimensions continuously (every 10 seconds):

- **Error Spikes**: 100+ errors in 2-minute window
- **Metric Anomalies**: CPU/Memory/Latency thresholds
- **Cascade Failures**: 5+ services affected simultaneously

### 2. AI-Powered Analysis

Custom Kibana AI Agent with structured ES|QL tools:

```sql
-- Example: Find similar incidents
FROM incidents-history
| WHERE service == "payment-service" 
| WHERE severity == "critical"
| STATS count = COUNT(*) BY resolution_method
| SORT count DESC
```

### 3. Learning Confidence Score

Quantifies system intelligence based on:

$$\text{Confidence} = \frac{\text{Incidents with Resolutions}}{\text{Total Incidents}} \times 100$$

Currently at **30%** (152 incidents with resolution data).

### 4. Feedback Loop

Engineers provide resolution notes after fixing incidents:
1. Notes stored in `incidents-history` index
2. AI agent queries this data for future recommendations
3. System improves with every resolved incident

---

## 🧪 Demo Instructions

### Simulate a Real Outage

```bash
cd scripts/demo
python3 inject_live.py database-service
```

**What happens:**
1. 120 errors injected in ~10 seconds
2. Live monitor detects outage in 10-20 seconds
3. Alert appears with service name and error count
4. Click "Ask AI for Analysis" to get instant recommendations
5. Provide resolution notes to train the system

---

## 📊 Elasticsearch Indices

The system uses 3 indices:

### 1. `logs-demo`
Real-time application logs:
- `service.name`: Service identifier
- `log.level.keyword`: ERROR, WARN, INFO, DEBUG
- `message`: Log message
- `@timestamp`: ISO timestamp

### 2. `incidents-history`
Historical incident records:
- `incident_id`: Unique identifier
- `service`: Affected service(s)
- `severity`: critical, high, medium, low
- `resolution_method`: How it was fixed
- `time_to_resolve`: Minutes to resolution
- `engineer_notes`: Human feedback

### 3. `metrics-demo`
Service metrics:
- `service.name`: Service identifier
- `cpu_usage`: Percentage (0-100)
- `memory_usage`: Percentage (0-100)
- `response_time_ms`: Latency in milliseconds

---

## 🛠️ Development

### Adding a New Detection Algorithm

Edit `backend/monitor/incident_detector.py`:

```python
def _check_your_new_algorithm(self):
    """Your detection logic here"""
    query = {
        "query": {
            "bool": {
                "must": [
                    {"range": {"@timestamp": {"gte": "now-5m"}}},
                    {"term": {"your_field.keyword": "your_value"}}
                ]
            }
        }
    }
    result = self.es.search(index="logs-demo", body=query)
    # Process and return incidents
```

### Adding a New ES|QL Tool for the AI Agent

1. Define tool in Kibana AI Agent Builder
2. Write ES|QL query logic
3. Test with sample data
4. Update agent configuration

---

## 🐛 Troubleshooting

### Issue: "Failed to fetch" errors in UI

**Solution**: Make sure backend is running on port 5001
```bash
lsof -ti:5001  # Check if port is in use
```

### Issue: Incidents not detected

**Solution**: Check Elasticsearch field mappings
```bash
# Ensure logs use log.level.keyword for filtering
curl -X GET "localhost:9200/logs-demo/_mapping"
```

### Issue: AI agent timeout

**Solution**: Increase timeout in `incident_detector.py`:
```python
response = requests.post(..., timeout=180)  # 3 minutes
```

---

## 📈 Performance

- **Detection Speed**: 10-20 seconds from outage start to alert
- **AI Analysis**: 30-60 seconds for historical pattern matching
- **Data Ingestion**: 120 errors in 10 seconds (optimized batch refresh)
- **Query Performance**: Sub-second for most ES|QL queries

---

## 🤝 Contributing

This project was built for the Elasticsearch Agent Builder Hackathon 2026. Contributions welcome!

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

MIT License - feel free to use this project as inspiration or foundation for your own incident intelligence systems.

---

## 🏆 Hackathon Highlights

### Technical Achievements

- ✅ Custom ES|QL tools for AI agent (not just prompt engineering)
- ✅ Real-time detection with 3 algorithms (spikes, metrics, cascades)
- ✅ Self-improving feedback loop with resolution notes
- ✅ 12x performance optimization (Elasticsearch batch refresh)
- ✅ Production-grade error handling and state management

### Business Impact

- **Reduced MTTR**: Instant access to similar incidents and proven solutions
- **Prevented Outages**: Pattern recognition identifies systemic issues before they cascade
- **Knowledge Retention**: Tribal knowledge captured in structured format
- **ROI**: Hours saved per incident × incidents per year = significant cost savings

---

## 📞 Contact

Built by Vivek Pandey for Elasticsearch Agent Builder Hackathon 2026

---

**"Because your infrastructure should remember and learn."** 🧠
