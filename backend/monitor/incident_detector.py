"""
Real-time Incident Detection and Auto-Response System
Detects error spikes and declares service outages with AI-powered analysis
"""

import time
import requests
from datetime import datetime, timedelta
from collections import defaultdict
from threading import Thread

class IncidentDetector:
    def __init__(self, es_client, agent_id, kibana_url, api_key):
        self.es = es_client
        self.agent_id = agent_id
        self.kibana_url = kibana_url
        self.api_key = api_key
        self.error_counts = defaultdict(list)
        self.active_incidents = []
        self.monitoring = False
        self.outages = []
        
    def start_monitoring(self):
        """Start continuous monitoring"""
        self.monitoring = True
        thread = Thread(target=self._monitor_loop, daemon=True)
        thread.start()
        print("🚨 Incident Detector Started!")
        return True
        
    def _monitor_loop(self):
        """Main monitoring loop"""
        import sys
        print("🔍 Monitoring loop started, checking every 10 seconds...", flush=True)
        sys.stdout.flush()
        iteration = 0
        while self.monitoring:
            try:
                iteration += 1
                print(f"🔄 Check #{iteration} at {datetime.utcnow().strftime('%H:%M:%S')} UTC", flush=True)
                sys.stdout.flush()
                
                # Check for error spikes and outages
                self._check_error_spikes()
                
                # Check for metric anomalies
                self._check_metric_anomalies()
                
                # Check for cascade failures
                self._check_cascade_failures()
                
                # Check for service recovery
                self._check_service_recovery()
                
                print(f"  ✓ Check #{iteration} complete, sleeping 10s...", flush=True)
                sys.stdout.flush()
                time.sleep(10)  # Check every 10 seconds
            except Exception as e:
                print(f"❌ Monitor error in loop: {e}", flush=True)
                import traceback
                traceback.print_exc()
                sys.stdout.flush()
                time.sleep(10)  # Keep trying even after errors
                
    def _check_error_spikes(self):
        """Detect error rate spikes and declare outages"""
        try:
            # Query last 2 minutes of ERROR logs
            query = {
                "size": 0,
                "query": {
                    "bool": {
                        "must": [
                            {"range": {"@timestamp": {"gte": "now-2m"}}},
                            {"terms": {"log.level.keyword": ["ERROR", "FATAL"]}}
                        ]
                    }
                },
                "aggs": {
                    "by_service": {
                        "terms": {"field": "service.name.keyword", "size": 20},
                        "aggs": {
                            "errors_by_message": {
                                "terms": {"field": "error.message.keyword", "size": 10}
                            }
                        }
                    }
                }
            }
            
            result = self.es.search(index='logs-demo', body=query)
            total = result['hits']['total']['value']
            buckets = result['aggregations']['by_service']['buckets']
            
            print(f"  → Found {total} total errors across {len(buckets)} services", flush=True)
            
            if len(buckets) > 0:
                for bucket in buckets:
                    service = bucket['key']
                    error_count = bucket['doc_count']
                    print(f"    {service}: {error_count} errors (threshold: >100)", flush=True)
                    
                    # OUTAGE THRESHOLD: >100 errors in 2 minutes = SERVICE OUTAGE (realistic production threshold)
                    if error_count > 100:
                        error_messages = [
                            msg['key'] 
                            for msg in bucket['errors_by_message']['buckets']
                        ]
                        
                        print(f"    🚨 TRIGGERING OUTAGE for {service}!", flush=True)
                        
                        # Declare outage
                        self._declare_outage(
                            service=service,
                            error_count=error_count,
                            error_messages=error_messages
                        )
        except Exception as e:
            print(f"❌ Error in error spike check: {e}", flush=True)
            import traceback
            traceback.print_exc()
            import sys
            sys.stdout.flush()
    
    def _check_metric_anomalies(self):
        """Detect metric anomalies"""
        try:
            query = {
                "size": 0,
                "query": {
                    "range": {"@timestamp": {"gte": "now-3m"}}
                },
                "aggs": {
                    "by_service": {
                        "terms": {"field": "service.keyword", "size": 20},
                        "aggs": {
                            "avg_cpu": {"avg": {"field": "metrics.cpu_percent"}},
                            "avg_memory": {"avg": {"field": "metrics.memory_percent"}},
                            "avg_error_rate": {"avg": {"field": "metrics.error_rate"}}
                        }
                    }
                }
            }
            
            result = self.es.search(index='metrics-demo', body=query)
            
            for bucket in result['aggregations']['by_service']['buckets']:
                service = bucket['key']
                cpu = bucket.get('avg_cpu', {}).get('value', 0)
                memory = bucket.get('avg_memory', {}).get('value', 0)
                error_rate = bucket.get('avg_error_rate', {}).get('value', 0)
                
                # Threshold: CPU/Memory >90% or error_rate >20%
                if cpu and memory and (cpu > 90 or memory > 90 or error_rate > 20):
                    # Check if not already in outage
                    if not self._is_in_outage(service):
                        self._declare_outage(
                            service=service,
                            error_count=0,
                            error_messages=[f"Resource exhaustion: CPU {cpu:.1f}%, Memory {memory:.1f}%"]
                        )
        except Exception as e:
            print(f"Error in metric check: {e}")
    
    def _check_cascade_failures(self):
        """Detect cascade failures"""
        try:
            query = {
                "size": 0,
                "query": {
                    "bool": {
                        "must": [
                            {"range": {"@timestamp": {"gte": "now-5m"}}},
                            {"term": {"log.level.keyword": "ERROR"}}
                        ]
                    }
                },
                "aggs": {
                    "failing_services": {
                        "cardinality": {"field": "service.name.keyword"}
                    }
                }
            }
            
            result = self.es.search(index='logs-demo', body=query)
            failing_count = result['aggregations']['failing_services']['value']
            
            # Threshold: 5+ services failing = CASCADE (increased to avoid false positives from background noise)
            if failing_count >= 5:
                # Create cascade incident
                if not any(inc.get('type') == 'CASCADE_FAILURE' and inc.get('status') == 'active' for inc in self.active_incidents):
                    self._trigger_incident(
                        service='MULTIPLE_SERVICES',
                        trigger_type='CASCADE_FAILURE',
                        details=f"⚠️ {failing_count} services affected - Cascade detected",
                        error_messages=[f"{failing_count} services experiencing failures"]
                    )
        except Exception as e:
            print(f"Error in cascade check: {e}")
    
    def _check_service_recovery(self):
        """Check if services with active incidents have recovered"""
        import sys
        try:
            # Get active incidents that might be recovering
            for incident in self.active_incidents:
                if incident.get('status') not in ['active', 'solution_ready']:
                    continue
                    
                service = incident.get('service')
                if not service or service == 'MULTIPLE_SERVICES':
                    continue
                
                # Check current error rate for this service
                query = {
                    "size": 0,
                    "query": {
                        "bool": {
                            "must": [
                                {"range": {"@timestamp": {"gte": "now-2m"}}},
                                {"term": {"service.name.keyword": service}},
                                {"terms": {"log.level.keyword": ["ERROR", "FATAL"]}}
                            ]
                        }
                    }
                }
                
                result = self.es.search(index='logs-demo', body=query)
                current_errors = result['hits']['total']['value']
                
                # If error count dropped below recovery threshold (< 5 errors in 2 min)
                if current_errors < 5 and incident.get('status') != 'awaiting_confirmation':
                    print(f"\n✅ RECOVERY DETECTED: {service}", flush=True)
                    print(f"   Error count dropped to {current_errors} (was {incident.get('error_count', 'N/A')})", flush=True)
                    print(f"   Asking user for confirmation...", flush=True)
                    sys.stdout.flush()
                    
                    # Mark as awaiting confirmation
                    incident['status'] = 'awaiting_confirmation'
                    incident['recovery_detected_at'] = datetime.utcnow().isoformat() + 'Z'
                    incident['current_error_count'] = current_errors
                    
        except Exception as e:
            print(f"❌ Error in recovery check: {e}", flush=True)
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
    
    def _is_in_outage(self, service):
        """Check if service is already in outage"""
        return any(
            outage['service'] == service and outage['status'] == 'active'
            for outage in self.outages
        )
    
    def _declare_outage(self, service, error_count, error_messages):
        """Declare a service outage and trigger AI analysis"""
        # Check if already in outage
        if self._is_in_outage(service):
            return
        
        print(f"\n🚨 ═══════════════════════════════════════")
        print(f"🔥 SERVICE OUTAGE DECLARED")
        print(f"═══════════════════════════════════════")
        print(f"   Service: {service}")
        print(f"   Errors: {error_count} in last 2 minutes")
        print(f"   Time: {datetime.utcnow().isoformat()}")
        print(f"   Status: INVESTIGATING")
        print(f"═══════════════════════════════════════\n")
        
        # Create outage record
        outage = {
            'service': service,
            'detected_at': datetime.utcnow().isoformat() + 'Z',
            'error_count': error_count,
            'error_messages': error_messages[:5],  # Top 5 errors
            'status': 'active',
            'severity': 'CRITICAL' if error_count > 30 else 'HIGH',
        }
        
        self.outages.append(outage)
        
        # Also create incident record
        incident = {
            'key': f"{service}_outage_{int(time.time())}",
            'service': service,
            'type': 'SERVICE_OUTAGE',
            'details': f"🔥 {error_count} errors detected in 2 minutes - Service declared DOWN",
            'detected_at': outage['detected_at'],
            'status': 'active',  # Changed from 'analyzing' to 'active'
            'error_messages': error_messages[:5],
            'severity': outage['severity'],
        }
        
        self.active_incidents.append(incident)
        
        # Don't auto-call agent - let user decide when to analyze
    
    def _trigger_incident(self, service, trigger_type, details, error_messages=None):
        """Trigger incident (non-outage)"""
        incident_key = f"{service}_{trigger_type}_{int(time.time())}"
        
        # Check if similar incident already active
        if any(inc.get('key', '').startswith(f"{service}_{trigger_type}") and inc.get('status') == 'analyzing' for inc in self.active_incidents):
            return
        
        print(f"\n⚠️  INCIDENT DETECTED: {trigger_type}")
        print(f"   Service: {service}")
        print(f"   Details: {details}\n")
        
        incident = {
            'key': incident_key,
            'service': service,
            'type': trigger_type,
            'details': details,
            'detected_at': datetime.utcnow().isoformat() + 'Z',
            'status': 'active',  # Changed from 'analyzing'
            'error_messages': error_messages or [],
            'severity': 'HIGH',
        }
        
        self.active_incidents.append(incident)
        
        # Don't auto-call agent - let user decide
    
    def analyze_incident_with_agent(self, incident_key):
        """Manually trigger AI agent analysis for a specific incident"""
        # Find the incident
        incident = next((inc for inc in self.active_incidents if inc.get('key') == incident_key), None)
        if not incident:
            return False
        
        # Mark as analyzing
        incident['status'] = 'analyzing'
        
        # Call agent
        self._call_agent_for_solution(incident)
        return True
    
    def _call_agent_for_solution(self, incident):
        """Call AI agent to find solution (internal method)"""
        print(f"🤖 Calling AI Agent for analysis...\n")
        
        # Build context-rich question for agent
        error_context = ""
        if incident['error_messages']:
            error_context = f"\n- Error Messages: {', '.join(incident['error_messages'][:3])}"
        
        question = f"""🚨 URGENT INCIDENT - NEED IMMEDIATE RESPONSE

**Incident Report:**
- Service: {incident['service']}
- Severity: {incident.get('severity', 'HIGH')}
- Type: {incident['type']}
- Details: {incident['details']}
- Detected: {incident['detected_at']}{error_context}

**Required from you:**
1. **Find Similar Historical Incidents** - Use memory.incident_similarity to find matching past cases
2. **Identify Pattern** - Use memory.historical_incident_patterns to see if this is recurring
3. **Check Proven Solutions** - Use memory.resolution_effectiveness to see what worked before
4. **Predict Cascade Risk** - Use memory.causal_relationships to check if other services will fail
5. **Immediate Action Plan** - Specific steps to resolve NOW

**Response Format:**
- **Confidence Level**: [0-100%] based on similar historical cases
- **Similar Past Incidents**: [IDs and how they were resolved]
- **Root Cause**: [What's causing this based on patterns]
- **Recommended Action**: [SPECIFIC solution to apply immediately]
- **Expected Resolution Time**: [Minutes based on history]
- **Cascade Risk**: [Which services might fail next]
- **Escalate to Humans?**: [YES if confidence < 70% or unknown pattern]

Remember: This is a LIVE production outage. People are waiting. Be specific and action-oriented."""
        
        try:
            response = requests.post(
                f"{self.kibana_url}/api/agent_builder/converse",
                headers={
                    'Authorization': f'ApiKey {self.api_key}',
                    'Content-Type': 'application/json',
                    'kbn-xsrf': 'true',
                },
                json={
                    'agent_id': self.agent_id,
                    'input': question
                },
                timeout=180  # 3 minutes for complex historical analysis
            )
            
            if response.ok:
                data = response.json()
                solution = data.get('response', {}).get('message', 'No response')
                
                incident['agent_response'] = solution
                incident['status'] = 'solution_ready'
                incident['analyzed_at'] = datetime.utcnow().isoformat() + 'Z'
                
                print(f"✅ AI Agent Analysis Complete!")
                print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
                print(f"{solution[:300]}...")
                print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
                
            else:
                print(f"❌ Agent call failed: {response.status_code}")
                incident['status'] = 'agent_failed'
                incident['agent_response'] = f"Agent API error: {response.status_code}"
                
        except Exception as e:
            print(f"❌ Error calling agent: {e}")
            incident['status'] = 'agent_failed'
            incident['agent_response'] = f"Error: {str(e)}"
    
    def get_active_incidents(self):
        """Get list of active incidents"""
        return self.active_incidents
    
    def get_outages(self):
        """Get list of active outages"""
        return [o for o in self.outages if o['status'] == 'active']
    
    def resolve_incident(self, incident_key):
        """Mark incident as resolved"""
        for inc in self.active_incidents:
            if inc.get('key') == incident_key:
                inc['status'] = 'resolved'
                inc['resolved_at'] = datetime.utcnow().isoformat() + 'Z'
                
                # Also resolve related outage
                service = inc.get('service')
                for outage in self.outages:
                    if outage['service'] == service and outage['status'] == 'active':
                        outage['status'] = 'resolved'
                        outage['resolved_at'] = datetime.utcnow().isoformat() + 'Z'
                        print(f"✅ Outage resolved for {service}")
                
                return True
        return False
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        print("🛑 Monitoring stopped")

