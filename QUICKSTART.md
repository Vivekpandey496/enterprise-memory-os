# 🚀 Enterprise Memory OS - Quick Start

## Prerequisites
- Python 3.8+
- Node.js 18+
- Elastic Cloud credentials

## Step 1: Backend Setup

```bash
cd /Users/vivek.pandey/Documents/vivek_space/hackathon/elasticsearch_agent_builder/enterprise-memory-os/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables  
export ELASTICSEARCH_URL="https://my-observability-project-d22085.es.asia-southeast1.gcp.elastic.cloud"
export ELASTICSEARCH_API_KEY="TV95T1Fad0JVaG9XVkFOWTQzUm86amVlV0p1ak5Rb3I0eFhrRHNyT2tRQQ=="

# Start backend
python app.py
```

Backend will start at: `http://localhost:5000`

## Step 2: Frontend Setup

```bash
# Open new terminal
cd /Users/vivek.pandey/Documents/vivek_space/hackathon/elasticsearch_agent_builder/enterprise-memory-os

# Install dependencies (already done during creation)
# npm install

# Start frontend
npm run dev
```

Frontend will start at: `http://localhost:3000` (or 3002 if 3000/3001 are taken)

## Step 3: Open Browser

Navigate to: `http://localhost:3000` (or the port shown)

## ✨ What You'll See

1. **Dashboard** - Overview of organizational memory
   - Total incidents learned from
   - Unique patterns discovered
   - Top recurring issues

2. **Causal Graph** - Cause-and-effect relationships
   - Root cause services
   - Cascade predictions
   - Impact scoring

3. **Counterfactual Analysis** - "What if" scenarios
   - Alternative action analysis
   - Time-travel debugging
   - Impact predictions

4. **Auto-Postmortems** - Generated incident reports
   - Historical context
   - Similar incident matching
   - Resolution recommendations

## 🎯 Demo Flow

1. **Start on Dashboard**
   - Show stats: incidents analyzed, patterns found
   - Highlight top recurring pattern

2. **Click "Causal Graph"**
   - Show root cause services
   - Select a service → see cascade predictions
   - Explain: "If payment-service fails, auth-service fails 85% of time"

3. **Go to "Counterfactual"**
   - Select an incident
   - Ask: "What if we scaled 30 minutes earlier?"
   - Show predicted savings

4. **Generate Postmortem**
   - Auto-generates comprehensive report
   - Includes historical context
   - Links to similar incidents
   - Suggests prevention measures

## 🧠 Key Differentiators

1. **Learns from History** - Every incident makes it smarter
2. **Causal Understanding** - Knows what causes what
3. **Predictive** - Warns before cascades happen
4. **Counterfactual** - Time-travel debugging
5. **Auto-Documentation** - Writes postmortems for you

## 💡 Try These Questions (if integrating with agents)

- "Show me patterns similar to the current database issue"
- "What would happen if payment-service fails right now?"
- "What if we had scaled earlier during incident INC-1234?"
- "Generate a postmortem for the latest incident"

## 🏆 Why This Wins

- **Novel Approach**: Organizational memory + causal graphs + counterfactuals
- **Real Impact**: Prevents repeated failures, reduces MTTR
- **Technically Impressive**: Complex analysis, graph algorithms, ML-ready
- **Production-Ready**: Scales with data, learns continuously
- **Great Demo**: Visual, interactive, tells a story

---

**Built for Elasticsearch Agent Builder Hackathon 2026** 🧠
