#!/usr/bin/env python3
"""
Agent-Based Incident Detector
Python thread triggers the agent, agent uses ES|QL tools for smart detection
"""
import os
import requests
import time
from datetime import datetime
from threading import Thread

class AgentBasedDetector:
    """
    Hybrid approach:
    - Python thread = TRIGGER (calls agent every 15 sec)
    - AI Agent + ES|QL tools = DETECTION (smart analysis)
    """
    
    def __init__(self, kibana_url, api_key, agent_id):
        self.kibana_url = kibana_url
        self.api_key = api_key
        self.agent_id = agent_id
        self.monitoring = False
        self.active_incidents = {}
        
    def start_monitoring(self):
        """Start the trigger loop"""
        self.monitoring = True
        thread = Thread(target=self._trigger_loop, daemon=True)
        thread.start()
        print("🤖 Agent-Based Detector Started!")
        print("   Python: Triggers every 15 sec")
        print("   Agent: Does smart detection")
        return True
        
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        
    def _trigger_loop(self):
        """
        Simple trigger loop - just calls the agent periodically
        Agent does all the heavy lifting with ES|QL tools
        """
        import sys
        print("🔄 Trigger loop started (15 sec intervals)...", flush=True)
        sys.stdout.flush()
        
        iteration = 0
        while self.monitoring:
            try:
                iteration += 1
                current_time = datetime.utcnow().strftime('%H:%M:%S')
                print(f"\n🔔 Trigger #{iteration} at {current_time} UTC", flush=True)
                sys.stdout.flush()
                
                # Simple: Just ask agent to check
                self._trigger_agent_detection()
                
                print(f"  ✓ Trigger #{iteration} complete, sleeping 15s...", flush=True)
                sys.stdout.flush()
                
                time.sleep(15)  # Every 15 seconds
                
            except Exception as e:
                print(f"❌ Trigger error: {e}", flush=True)
                import traceback
                traceback.print_exc()
                sys.stdout.flush()
                time.sleep(15)
                
    def _trigger_agent_detection(self):
        """
        Trigger the agent to detect incidents
        Agent will use incident_detector ES|QL tool automatically
        """
        import sys
        
        # Short, clear prompt
        detection_prompt = """Check for active incidents NOW using incident_detector tool.

If incidents found: Report each service, error count, and immediate action needed.
If no incidents: Say "All systems healthy"

Be brief."""

        try:
            print(f"  🤖 Asking agent to detect...", flush=True)
            sys.stdout.flush()
            
            response = requests.post(
                f"{self.kibana_url}/api/agent_builder/converse",
                headers={
                    'Authorization': f'ApiKey {self.api_key}',
                    'Content-Type': 'application/json',
                    'kbn-xsrf': 'true',
                },
                json={
                    'agent_id': self.agent_id,
                    'input': detection_prompt
                },
                timeout=30
            )
            
            if response.ok:
                data = response.json()
                agent_response = data.get('response', {}).get('message', 'No response')
                
                # Check if incident detected
                is_healthy = any(phrase in agent_response.lower() for phrase in 
                                ['all systems healthy', 'no incidents', 'no active incidents'])
                
                if is_healthy:
                    print(f"  ✅ All systems healthy", flush=True)
                else:
                    print(f"  🚨 INCIDENT DETECTED!", flush=True)
                    print(f"  📊 Agent says: {agent_response[:200]}...", flush=True)
                    
                    # Store incident
                    incident_key = f"INC-{int(time.time())}"
                    self.active_incidents[incident_key] = {
                        'key': incident_key,
                        'detected_at': datetime.utcnow().isoformat() + 'Z',
                        'type': 'agent_detected',
                        'severity': 'HIGH',
                        'agent_analysis': agent_response,
                        'status': 'active'
                    }
                    print(f"  💾 Stored: {incident_key}", flush=True)
                    
                sys.stdout.flush()
                    
            else:
                print(f"  ❌ Agent API failed: {response.status_code}", flush=True)
                sys.stdout.flush()
                
        except requests.exceptions.Timeout:
            print(f"  ⏱️  Agent timeout (this is OK, will retry)", flush=True)
            sys.stdout.flush()
        except Exception as e:
            print(f"  ❌ Error: {e}", flush=True)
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
        active_count = len([i for i in self.active_incidents.values() if i['status'] == 'active'])
        return {
            'monitoring': self.monitoring,
            'active_incidents': active_count,
            'total_detected': len(self.active_incidents)
        }
