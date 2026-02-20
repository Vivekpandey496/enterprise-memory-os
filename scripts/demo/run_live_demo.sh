#!/bin/bash

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${PURPLE}"
cat << "EOF"
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🚨 LIVE OUTAGE DETECTION & AI RESPONSE DEMO 🤖          ║
║                                                           ║
║   Enterprise Memory OS - Hackathon Demo                  ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo -e "${CYAN}This demo will:${NC}"
echo "  1. Check that all services are running"
echo "  2. Open the Live Monitor in your browser"
echo "  3. Trigger a realistic service outage"
echo "  4. Show AI-powered auto-response"
echo ""

# Check if backend is running
echo -e "${YELLOW}Checking services...${NC}"
if curl -s http://localhost:5001/api/health > /dev/null 2>&1; then
    echo -e "  ${GREEN}✓${NC} Backend API (port 5001)"
else
    echo -e "  ${RED}✗${NC} Backend API not running"
    echo -e "    ${YELLOW}Start it with:${NC} cd backend && python3 app.py"
    exit 1
fi

if curl -s http://localhost:3002 > /dev/null 2>&1; then
    echo -e "  ${GREEN}✓${NC} Frontend (port 3002)"
else
    echo -e "  ${RED}✗${NC} Frontend not running"
    echo -e "    ${YELLOW}Start it with:${NC} npm run dev"
    exit 1
fi

# Start monitoring
echo ""
echo -e "${YELLOW}Starting incident monitor...${NC}"
curl -s -X POST http://localhost:5001/api/monitor/start > /dev/null 2>&1
echo -e "  ${GREEN}✓${NC} Monitor active"

# Open browser
echo ""
echo -e "${YELLOW}Opening Live Monitor in browser...${NC}"
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open http://localhost:3002/live-monitor
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    xdg-open http://localhost:3002/live-monitor
else
    echo -e "  ${YELLOW}→${NC} Open manually: http://localhost:3002/live-monitor"
fi

sleep 2

# Show options
echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✨ READY FOR DEMO!${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "${YELLOW}Choose a demo scenario:${NC}"
echo ""
echo -e "  ${BLUE}1.${NC} 💳 Payment Service Outage"
echo "     └─ Best for: Pattern matching & solution recommendations"
echo "     └─ Shows: Historical similarity, proven resolutions"
echo ""
echo -e "  ${BLUE}2.${NC} 🗄️  Database Service Outage ⚡ ${RED}RECOMMENDED${NC}"
echo "     └─ Best for: Cascade prediction & root cause analysis"
echo "     └─ Shows: Multi-service impact, dependency mapping"
echo ""
echo -e "  ${BLUE}3.${NC} 🔔 Notification Service Outage"
echo "     └─ Best for: Resource exhaustion detection"
echo "     └─ Shows: Memory leak patterns, preventive measures"
echo ""
echo -e "  ${BLUE}4.${NC} 🎲 Random Service (Surprise!)"
echo ""
echo -e "  ${BLUE}X.${NC} Exit"
echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo ""
read -p "Enter your choice (1-4 or X): " choice

case $choice in
    1)
        SERVICE="payment-service"
        EMOJI="💳"
        ;;
    2)
        SERVICE="database-service"
        EMOJI="🗄️"
        ;;
    3)
        SERVICE="notification-service"
        EMOJI="🔔"
        ;;
    4)
        SERVICES=("payment-service" "database-service" "notification-service" "api-gateway" "auth-service")
        SERVICE="${SERVICES[$RANDOM % ${#SERVICES[@]}]}"
        EMOJI="🎲"
        ;;
    [Xx])
        echo -e "${YELLOW}Demo cancelled${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

# Countdown
echo ""
echo -e "${RED}${EMOJI} TRIGGERING OUTAGE: ${SERVICE}${NC}"
echo ""
echo -e "${YELLOW}Starting in...${NC}"
for i in 3 2 1; do
    echo -e "  ${i}..."
    sleep 1
done
echo -e "  ${RED}🔥 GO!${NC}"
echo ""

# Trigger outage
cd "$(dirname "$0")"
python3 inject_errors.py "$SERVICE" quick

echo ""
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✅ OUTAGE TRIGGERED!${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "${CYAN}What to expect:${NC}"
echo -e "  ${YELLOW}→${NC} Within 15-20 seconds: Outage detected"
echo -e "  ${YELLOW}→${NC} AI agent will automatically analyze"
echo -e "  ${YELLOW}→${NC} Solution with confidence score will appear"
echo ""
echo -e "${CYAN}Watch the Live Monitor:${NC}"
echo -e "  ${BLUE}http://localhost:3002/live-monitor${NC}"
echo ""
echo -e "${CYAN}Demo talking points:${NC}"
echo -e "  1. Point out the real-time detection speed"
echo -e "  2. Explain which ES|QL tools the agent is using"
echo -e "  3. Highlight the confidence score (based on historical data)"
echo -e "  4. Show cascade predictions (if database outage)"
echo -e "  5. Mention how this would auto-remediate in production"
echo ""
echo -e "${PURPLE}═══════════════════════════════════════════════════════════${NC}"
echo -e "${PURPLE}Good luck with your demo! 🚀${NC}"
echo -e "${PURPLE}═══════════════════════════════════════════════════════════${NC}"
echo ""
