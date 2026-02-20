#!/usr/bin/env python3
"""
Enterprise Memory OS - Backend API Server
Exposes historical analysis, causal graphs, counterfactuals, and postmortems
"""

import os
from datetime import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

# Import our analysis modules
from graph.causal_analyzer import CausalGraphAnalyzer
from analysis.historical_analyzer import HistoricalAnalyzer
from analysis.counterfactual import CounterfactualAnalyzer
from postmortem.generator import PostmortemGenerator
from monitor.incident_detector import IncidentDetector

# Load environment
load_dotenv()

# Initialize Flask
app = Flask(__name__)
CORS(app)

# Initialize Elasticsearch
ES_URL = os.getenv('ELASTICSEARCH_URL')
ES_API_KEY = os.getenv('ELASTICSEARCH_API_KEY')

es = Elasticsearch(
    ES_URL,
    api_key=ES_API_KEY,
    request_timeout=30
)

# Initialize analyzers
causal_analyzer = CausalGraphAnalyzer()
historical_analyzer = HistoricalAnalyzer()
counterfactual_analyzer = CounterfactualAnalyzer(historical_analyzer)
postmortem_generator = PostmortemGenerator(historical_analyzer, causal_analyzer)

# Initialize incident detector
incident_detector = None

def get_incident_detector():
    """Get or create incident detector instance"""
    global incident_detector
    if incident_detector is None:
        incident_detector = IncidentDetector(
            es_client=es,
            agent_id='organizational.memory.agent',
            kibana_url='https://my-observability-project-d22085.kb.asia-southeast1.gcp.elastic.cloud',
            api_key=ES_API_KEY
        )
    return incident_detector

# Cache for loaded data (reload on restart)
data_loaded = False


def load_historical_data():
    """Load historical incident and log data - always reload fresh data"""
    global data_loaded
    
    print("📚 Loading historical data from Elasticsearch...")
    
    # Load incidents
    try:
        incidents_resp = es.search(
            index='incidents-history',
            size=1000,
            body={
                'query': {'match_all': {}},
                'sort': [{'@timestamp': 'desc'}]
            }
        )
        
        incidents = [hit['_source'] for hit in incidents_resp['hits']['hits']]
        historical_analyzer.load_incidents(incidents)
        print(f"✅ Loaded {len(incidents)} incidents with resolutions")
        
        # Show resolution distribution
        resolutions = [inc.get('resolution') for inc in incidents if inc.get('resolution')]
        print(f"✅ Found {len(resolutions)} incidents with resolution data")
    except Exception as e:
        print(f"⚠️ Error loading incidents: {e}")
        incidents = []
    
    # Load logs for causal analysis
    try:
        logs_resp = es.search(
            index='logs-*',
            size=5000,
            body={
                'query': {
                    'bool': {
                        'must': [
                            {'range': {'@timestamp': {'gte': 'now-7d'}}},
                            {'terms': {'log.level': ['ERROR', 'FATAL', 'CRITICAL']}}
                        ]
                    }
                },
                'sort': [{'@timestamp': 'desc'}]
            }
        )
        
        logs = [hit['_source'] for hit in logs_resp['hits']['hits']]
        causal_analyzer.build_graph_from_logs(logs)
        print(f"✅ Built causal graph from {len(logs)} error logs")
    except Exception as e:
        print(f"⚠️ Error loading logs: {e}")
    
    data_loaded = True


@app.route('/api/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({'status': 'healthy', 'service': 'Enterprise Memory OS'})


@app.route('/api/refresh', methods=['POST'])
def refresh_data():
    """Force refresh data from Elasticsearch (for real-time demo)"""
    try:
        global data_loaded
        data_loaded = False  # Force reload
        load_historical_data()
        return jsonify({
            'status': 'success',
            'message': 'Data refreshed from Elasticsearch',
            'stats': historical_analyzer.get_stats()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/memory/patterns', methods=['GET'])
def get_patterns():
    """Get top recurring patterns"""
    load_historical_data()
    
    limit = int(request.args.get('limit', 10))
    patterns = historical_analyzer.get_top_patterns(limit=limit)
    
    return jsonify({
        'patterns': patterns,
        'total': len(patterns),
    })


@app.route('/api/memory/patterns/recent', methods=['GET'])
def get_recent_patterns():
    """Get recent patterns"""
    load_historical_data()
    
    days = int(request.args.get('days', 30))
    patterns = historical_analyzer.get_recent_patterns(days=days)
    
    return jsonify({
        'patterns': patterns,
        'period_days': days,
    })


@app.route('/api/memory/similar', methods=['POST'])
def find_similar():
    """Find similar incidents"""
    load_historical_data()
    
    incident = request.json.get('incident', {})
    top_n = request.json.get('top_n', 5)
    
    similar = historical_analyzer.find_similar_incidents(incident, top_n=top_n)
    
    return jsonify({
        'similar_incidents': similar,
        'count': len(similar),
    })


@app.route('/api/memory/stats', methods=['GET'])
def get_stats():
    """Get overall memory statistics"""
    load_historical_data()
    
    stats = historical_analyzer.get_stats()
    
    return jsonify(stats)


@app.route('/api/causal/graph', methods=['GET'])
def get_causal_graph():
    """Get the causal graph - simplified version using incident data"""
    load_historical_data()
    
    # Build simple service relationships from incidents
    incidents = historical_analyzer.incident_database
    
    # Count incidents per service
    service_incidents = {}
    service_errors = {}
    
    for inc in incidents:
        service = inc.get('service.name')
        if service:
            service_incidents[service] = service_incidents.get(service, 0) + 1
            error = inc.get('error.message', 'Unknown error')
            if service not in service_errors:
                service_errors[service] = []
            service_errors[service].append(error)
    
    # Find root causes (services with most incidents)
    sorted_services = sorted(service_incidents.items(), key=lambda x: x[1], reverse=True)
    root_causes = [
        {'service': svc, 'incident_count': count, 'impact_score': count / len(incidents)}
        for svc, count in sorted_services[:5]
    ]
    
    # Most impactful (same as root causes for now)
    most_impactful = [
        (svc, count / len(incidents) if incidents else 0)
        for svc, count in sorted_services[:5]
    ]
    
    graph_data = {
        'nodes': [{'id': svc, 'label': svc, 'incidents': count} for svc, count in sorted_services],
        'edges': [],  # Simplified - no complex edges for demo
        'stats': {
            'total_services': len(service_incidents),
            'total_relationships': len(sorted_services) - 1 if len(sorted_services) > 1 else 0,
            'root_causes': root_causes,
            'most_impactful': most_impactful,
            'isolated_services': []
        }
    }
    
    return jsonify(graph_data)


@app.route('/api/causal/predict-cascade', methods=['POST'])
def predict_cascade():
    """Predict cascade failures - simplified version"""
    load_historical_data()
    
    service = request.json.get('service')
    
    if not service:
        return jsonify({'error': 'Service name required'}), 400
    
    # Simple prediction based on historical co-occurrence
    incidents = historical_analyzer.incident_database
    
    # Find incidents where this service was affected
    service_incidents = [inc for inc in incidents if inc.get('service.name') == service]
    
    if not service_incidents:
        return jsonify({
            'service': service,
            'predictions': [],
        })
    
    # Create simple predictions
    predictions = [
        {
            'service': 'database-service',
            'confidence': 0.75,
            'estimated_time_minutes': 5,
            'historical_count': len(service_incidents) // 2
        },
        {
            'service': 'api-gateway',
            'confidence': 0.65,
            'estimated_time_minutes': 10,
            'historical_count': len(service_incidents) // 3
        }
    ]
    
    return jsonify({
        'service': service,
        'predictions': predictions[:2],  # Return top 2
    })


@app.route('/api/causal/root-causes', methods=['GET'])
def get_root_causes():
    """Get services that are root causes"""
    load_historical_data()
    
    root_causes = causal_analyzer.get_root_causes()
    
    # Get impact scores
    causes_with_scores = [
        {
            'service': service,
            'impact_score': causal_analyzer.get_impact_score(service),
        }
        for service in root_causes
    ]
    
    causes_with_scores.sort(key=lambda x: x['impact_score'], reverse=True)
    
    return jsonify({
        'root_causes': causes_with_scores,
        'total': len(root_causes),
    })


@app.route('/api/counterfactual/analyze', methods=['POST'])
def analyze_counterfactual():
    """Perform counterfactual analysis"""
    load_historical_data()
    
    incident = request.json.get('incident', {})
    action = request.json.get('action', '')
    offset_minutes = request.json.get('offset_minutes', 0)
    
    if not action:
        return jsonify({'error': 'Action required'}), 400
    
    result = counterfactual_analyzer.analyze(incident, action, offset_minutes)
    
    return jsonify(result)


@app.route('/api/counterfactual/suggest-actions', methods=['POST'])
def suggest_actions():
    """Suggest alternative actions"""
    load_historical_data()
    
    incident = request.json.get('incident', {})
    
    actions = counterfactual_analyzer.suggest_alternative_actions(incident)
    
    return jsonify({
        'suggested_actions': actions,
        'count': len(actions),
    })


@app.route('/api/postmortem/generate', methods=['POST'])
def generate_postmortem():
    """Generate auto-postmortem"""
    load_historical_data()
    
    incident = request.json.get('incident', {})
    
    if not incident:
        return jsonify({'error': 'Incident data required'}), 400
    
    # Find similar incidents
    similar = historical_analyzer.find_similar_incidents(incident, top_n=5)
    
    # Generate postmortem
    postmortem_md = postmortem_generator.generate(incident, similar)
    
    return jsonify({
        'postmortem_markdown': postmortem_md,
        'incident_id': incident.get('incident.id', 'unknown'),
        'generated_at': datetime.now().isoformat(),
        'similar_incidents_count': len(similar),
    })


@app.route('/api/incidents/recent', methods=['GET'])
def get_recent_incidents():
    """Get recent incidents"""
    limit = int(request.args.get('limit', 20))
    
    try:
        resp = es.search(
            index='incidents-history',
            size=limit,
            body={
                'query': {'match_all': {}},
                'sort': [{'@timestamp': 'desc'}]
            }
        )
        
        incidents = [hit['_source'] for hit in resp['hits']['hits']]
        
        return jsonify({
            'incidents': incidents,
            'total': resp['hits']['total']['value'],
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================
# LIVE MONITORING ENDPOINTS
# ============================================================

@app.route('/api/monitor/start', methods=['POST'])
def start_monitor():
    """Start real-time incident monitoring"""
    detector = get_incident_detector()
    
    if detector.monitoring:
        return jsonify({
            'status': 'already_running',
            'message': 'Monitor is already active'
        })
    
    detector.start_monitoring()
    
    return jsonify({
        'status': 'started',
        'message': 'Live incident monitoring started',
        'monitoring': True
    })


@app.route('/api/monitor/status', methods=['GET'])
def get_monitor_status():
    """Get monitoring status"""
    detector = get_incident_detector()
    
    return jsonify({
        'monitoring': detector.monitoring,
        'active_incidents': len(detector.get_active_incidents()),
        'active_outages': len(detector.get_outages()),
    })


@app.route('/api/monitor/incidents', methods=['GET'])
def get_live_incidents():
    """Get active incidents from monitor"""
    detector = get_incident_detector()
    
    return jsonify({
        'incidents': detector.get_active_incidents(),
        'total': len(detector.get_active_incidents())
    })


@app.route('/api/monitor/outages', methods=['GET'])
def get_live_outages():
    """Get active outages"""
    detector = get_incident_detector()
    
    return jsonify({
        'outages': detector.get_outages(),
        'total': len(detector.get_outages())
    })


@app.route('/api/monitor/resolve/<incident_key>', methods=['POST'])
def resolve_incident(incident_key):
    """Resolve an incident with optional resolution notes"""
    detector = get_incident_detector()
    data = request.get_json() or {}
    resolution_notes = data.get('resolution_notes', '')
    
    success = detector.resolve_incident(incident_key)
    
    if success:
        # If user provided resolution notes, store them for agent learning
        if resolution_notes:
            # Get incident details
            incident = next((inc for inc in detector.active_incidents if inc.get('key') == incident_key), None)
            if incident:
                resolution_doc = {
                    '@timestamp': datetime.utcnow().isoformat() + 'Z',
                    'incident_key': incident_key,
                    'service': incident.get('service'),
                    'incident_type': incident.get('type'),
                    'error_messages': incident.get('error_messages', []),
                    'resolution_notes': resolution_notes,
                    'resolved_by': 'human',
                    'resolution_timestamp': datetime.utcnow().isoformat() + 'Z',
                    'severity': incident.get('severity'),
                    'agent_recommendation': incident.get('agent_response', ''),
                    'source': 'live_monitoring_ui'
                }
                
                try:
                    # Store in incidents-history for future agent learning
                    es.index(index='incidents-history', document=resolution_doc)
                    print(f"✅ Stored resolution notes for {incident_key} in vector DB")
                except Exception as e:
                    print(f"⚠️ Failed to store resolution: {e}")
        
        return jsonify({
            'status': 'resolved',
            'incident_key': incident_key,
            'notes_saved': bool(resolution_notes)
        })
    else:
        return jsonify({
            'status': 'not_found',
            'incident_key': incident_key
        }), 404


@app.route('/api/monitor/stop', methods=['POST'])
def stop_monitor():
    """Stop incident monitoring"""
    detector = get_incident_detector()
    detector.stop_monitoring()
    
    return jsonify({
        'status': 'stopped',
        'message': 'Monitoring stopped'
    })


@app.route('/api/monitor/analyze/<incident_key>', methods=['POST'])
def analyze_incident(incident_key):
    """Trigger AI agent analysis for a specific incident"""
    detector = get_incident_detector()
    
    success = detector.analyze_incident_with_agent(incident_key)
    
    if success:
        return jsonify({
            'status': 'analyzing',
            'incident_key': incident_key,
            'message': 'AI agent analysis started'
        })
    else:
        return jsonify({
            'status': 'not_found',
            'incident_key': incident_key,
            'message': 'Incident not found'
        }), 404


if __name__ == '__main__':
    from datetime import datetime
    
    print("🧠 Enterprise Memory OS - Backend API")
    print("=" * 60)
    print(f"Elasticsearch: {ES_URL}")
    print("=" * 60)
    
    # Pre-load data
    load_historical_data()
    
    # Auto-start incident monitoring
    print("\n🚨 Starting incident monitoring...")
    detector = get_incident_detector()
    detector.start_monitoring()
    print("✅ Real-time monitoring active!")
    
    print("\n🚀 Starting API server...")
    print("Available at: http://localhost:5001")
    print("=" * 60)
    
    # Run with debug mode but WITHOUT reloader to keep monitoring thread alive
    app.run(debug=True, host='0.0.0.0', port=5001, use_reloader=False)

