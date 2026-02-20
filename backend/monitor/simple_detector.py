#!/usr/bin/env python3
"""
Simple, Reliable Incident Detector
No agents, no complexity - just works!
"""
import time
from datetime import datetime
from threading import Thread
from collections import defaultdict

class SimpleDetector:
    """Lightweight detector that just works"""
    
    def __init__(self, es_client):
        self.es = es_client
        self.monitoring = False
        self.active_incidents = {}
        self.incident_counter = 0
        
    def start_monitoring(self):
        """Start monitoring"""
        if self.monitoring:
            print("⚠️  Already monitoring!")
            return False
            
        self.monitoring = True
        thread = Thread(target=self._monitor_loop, daemon=True)
        thread.start()
        print("🚨 Simple Detector Started! Checking every 10 seconds...")
        return True
        
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        print("🛑 Monitoring stopped")
        
    def _monitor_loop(self):
        """Main monitoring loop - SIMPLIFIED"""
        import sys
        
        iteration = 0
        print("🔄 Monitoring loop starting...", flush=True)
        sys.stdout.flush()
        
        while self.monitoring:
            try:
                iteration += 1
                timestamp = datetime.utcnow().strftime('%H:%M:%S')
                
                print(f"\n{'='*60}", flush=True)
                print(f"🔍 Check #{iteration} at {timestamp} UTC", flush=True)
                print(f"{'='*60}", flush=True)
                sys.stdout.flush()
                
                # Check for errors
                self._check_for_errors()
                
                print(f"✅ Check #{iteration} complete. Sleeping 10s...\n", flush=True)
                sys.stdout.flush()
                
                time.sleep(10)
                
            except Exception as e:
                print(f"❌ ERROR in monitoring loop: {e}", flush=True)
                import traceback
                traceback.print_exc()
                sys.stdout.flush()
                time.sleep(10)  # Keep going even after error
                
    def _check_for_errors(self):
        """Check ES for error spikes"""
        import sys
        
        try:
            # Query last 2 minutes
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
                            "error_messages": {
                                "terms": {"field": "error.message.keyword", "size": 5}
                            }
                        }
                    }
                }
            }
            
            result = self.es.search(index='logs-demo', body=query)
            
            total = result['hits']['total']['value']
            buckets = result['aggregations']['by_service']['buckets']
            
            print(f"  📊 Total errors in last 2min: {total}", flush=True)
            print(f"  📦 Services with errors: {len(buckets)}", flush=True)
            sys.stdout.flush()
            
            if len(buckets) == 0:
                print(f"  ✅ No services with errors", flush=True)
                sys.stdout.flush()
                return
                
            # Check each service
            for bucket in buckets:
                service = bucket['key']
                error_count = bucket['doc_count']
                
                print(f"\n  🔹 {service}: {error_count} errors", flush=True)
                
                # THRESHOLD: >100 errors = OUTAGE
                if error_count > 100:
                    print(f"    🚨 OUTAGE THRESHOLD EXCEEDED!", flush=True)
                    print(f"    🚨 DECLARING OUTAGE FOR {service}!", flush=True)
                    sys.stdout.flush()
                    
                    # Get error messages
                    error_msgs = [msg['key'] for msg in bucket['error_messages']['buckets']]
                    
                    # Create incident
                    self.incident_counter += 1
                    incident_key = f"INC-{self.incident_counter}-{int(time.time())}"
                    
                    incident = {
                        'key': incident_key,
                        'service': service,
                        'error_count': error_count,
                        'error_messages': error_msgs,
                        'severity': 'CRITICAL' if error_count > 30 else 'HIGH',
                        'detected_at': datetime.utcnow().isoformat() + 'Z',
                        'status': 'active',
                        'type': 'error_spike'
                    }
                    
                    self.active_incidents[incident_key] = incident
                    
                    print(f"    💾 Incident created: {incident_key}", flush=True)
                    print(f"    📝 Severity: {incident['severity']}", flush=True)
                    print(f"    📝 Errors: {', '.join(error_msgs[:2])}...", flush=True)
                    
                else:
                    print(f"    ℹ️  Below threshold (need >100)", flush=True)
                    
                sys.stdout.flush()
                
        except Exception as e:
            print(f"  ❌ Error checking ES: {e}", flush=True)
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
            
    def get_active_incidents(self):
        """Get all active incidents"""
        return list(self.active_incidents.values())
        
    def resolve_incident(self, incident_key):
        """Mark incident as resolved"""
        if incident_key in self.active_incidents:
            self.active_incidents[incident_key]['status'] = 'resolved'
            self.active_incidents[incident_key]['resolved_at'] = datetime.utcnow().isoformat() + 'Z'
            return True
        return False
        
    def get_status(self):
        """Get monitoring status"""
        active = [i for i in self.active_incidents.values() if i['status'] == 'active']
        return {
            'monitoring': self.monitoring,
            'active_incidents': len(active),
            'total_detected': len(self.active_incidents)
        }

