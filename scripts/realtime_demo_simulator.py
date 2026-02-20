#!/usr/bin/env python3
"""
Real-Time Demo Simulator for Enterprise Memory OS
Generates live incidents, logs, and metrics for demonstration
"""

import os
import sys
import random
import time
from datetime import datetime, timezone
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Elasticsearch connection
ES_URL = os.getenv('ELASTICSEARCH_URL')
ES_API_KEY = os.getenv('ELASTICSEARCH_API_KEY')

es = Elasticsearch(
    ES_URL,
    api_key=ES_API_KEY,
    request_timeout=30
)

# Configuration
SERVICES = [
    'api-gateway', 'auth-service', 'payment-service',
    'user-service', 'notification-service', 'database-service'
]

ERROR_SCENARIOS = [
    {
        "service": "payment-service",
        "error": "Database connection pool exhausted",
        "severity": "CRITICAL",
        "expected_resolution": "Increased connection pool size",
        "log_pattern": "Connection timeout after 30s"
    },
    {
        "service": "notification-service",
        "error": "Out of memory: Java heap space",
        "severity": "CRITICAL",
        "expected_resolution": "Scaled up infrastructure",
        "log_pattern": "Memory allocation failed"
    },
    {
        "service": "database-service",
        "error": "Database query timeout after 30s",
        "severity": "CRITICAL",
        "expected_resolution": "Rolled back deployment",
        "log_pattern": "Query execution timeout"
    },
    {
        "service": "api-gateway",
        "error": "API rate limit exceeded",
        "severity": "HIGH",
        "expected_resolution": "Increased connection pool size",
        "log_pattern": "Rate limit: 1000 requests/minute exceeded"
    },
]


def print_header():
    """Print demo header"""
    print("\n" + "=" * 80)
    print("🎬 ENTERPRISE MEMORY OS - LIVE DEMO SIMULATOR")
    print("=" * 80)
    print(f"📡 Connected to: {ES_URL}")
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    print("\n💡 DEMO SCENARIO:")
    print("   1. Historical patterns are already loaded (90 days)")
    print("   2. We'll now trigger NEW incidents in real-time")
    print("   3. Watch the UI as patterns get matched and resolutions recommended")
    print("   4. The AI will recognize similar past incidents")
    print("\n" + "=" * 80 + "\n")


def generate_error_log(service, error_message, log_pattern):
    """Generate an error log entry"""
    return {
        "@timestamp": datetime.now(timezone.utc).isoformat(),
        "service.name": service,
        "service.version": f"2.{random.randint(0, 5)}.0",
        "host.name": f"{service}-{random.randint(1, 5)}",
        "log.level": "ERROR",
        "message": log_pattern,
        "error.message": error_message,
        "error.type": "ServiceError",
        "region": random.choice(['us-east-1', 'us-west-2', 'eu-west-1']),
        "trace.id": f"trace-{random.randint(100000, 999999)}",
        "environment": "production"
    }


def generate_degraded_metric(service):
    """Generate degraded metrics during incident"""
    return {
        "@timestamp": datetime.now(timezone.utc).isoformat(),
        "service.name": service,
        "host.name": f"{service}-{random.randint(1, 5)}",
        "system.cpu.total.pct": random.uniform(0.75, 0.95),  # High CPU
        "system.memory.usage.pct": random.uniform(0.80, 0.95),  # High memory
        "http.response.time_ms": random.uniform(2000, 5000),  # High latency
        "http.request.rate": random.uniform(50, 200),
        "http.response.status_code": random.choice([500, 503, 504]),
        "region": random.choice(['us-east-1', 'us-west-2', 'eu-west-1']),
        "environment": "production"
    }


def create_incident_record(scenario):
    """Create an incident record"""
    incident_id = f"INC-{random.randint(20000, 29999)}"
    
    return {
        "@timestamp": datetime.now(timezone.utc).isoformat() + "Z",
        "incident.id": incident_id,
        "title": f"{scenario['service']} experiencing high error rates",
        "description": f"Automated detection: {scenario['error']}",
        "severity": scenario["severity"],
        "status": "open",
        "service.name": scenario["service"],
        "error.message": scenario["error"],
        "resolution": None,  # Will be resolved later
        "affected_hosts": [f"{scenario['service']}-{i}" for i in range(1, random.randint(3, 6))],
        "created_at": datetime.now(timezone.utc).isoformat() + "Z",
    }


def trigger_incident(scenario, duration_seconds=60):
    """Trigger an incident scenario"""
    print(f"\n🚨 TRIGGERING INCIDENT: {scenario['service']}")
    print(f"   Error: {scenario['error']}")
    print(f"   Severity: {scenario['severity']}")
    print(f"   Expected Resolution: {scenario['expected_resolution']}")
    print(f"   Duration: {duration_seconds}s")
    print("-" * 80)
    
    # Create incident record
    incident = create_incident_record(scenario)
    incident_id = incident['incident.id']
    
    try:
        es.index(index='incidents-history', document=incident)
        print(f"✅ Created incident: {incident_id}")
    except Exception as e:
        print(f"❌ Failed to create incident: {e}")
        return
    
    # Generate error logs and degraded metrics
    start_time = time.time()
    logs_sent = 0
    metrics_sent = 0
    
    print(f"\n📊 Streaming data (refresh your dashboard!)...")
    
    while time.time() - start_time < duration_seconds:
        # Generate 3-5 error logs
        for _ in range(random.randint(3, 5)):
            log = generate_error_log(
                scenario['service'],
                scenario['error'],
                scenario['log_pattern']
            )
            try:
                es.index(index='logs-demo', document=log)
                logs_sent += 1
            except:
                pass
        
        # Generate 2-4 degraded metrics
        for _ in range(random.randint(2, 4)):
            metric = generate_degraded_metric(scenario['service'])
            try:
                es.index(index='metrics-demo', document=metric)
                metrics_sent += 1
            except:
                pass
        
        # Progress indicator
        elapsed = int(time.time() - start_time)
        sys.stdout.write(f"\r   Progress: {elapsed}/{duration_seconds}s | Logs: {logs_sent} | Metrics: {metrics_sent}")
        sys.stdout.flush()
        
        time.sleep(2)  # Stream every 2 seconds
    
    print(f"\n\n✅ Incident data streaming complete!")
    print(f"   Total logs: {logs_sent}")
    print(f"   Total metrics: {metrics_sent}")
    
    # Mark incident as investigating
    try:
        incident['status'] = 'investigating'
        incident['@timestamp'] = datetime.now(timezone.utc).isoformat() + "Z"
        es.index(index='incidents-history', id=incident_id, document=incident)
        print(f"📝 Updated incident status: investigating")
    except:
        pass
    
    return incident_id


def resolve_incident(incident_id, resolution):
    """Resolve an incident"""
    try:
        # Update incident with resolution
        doc = {
            "doc": {
                "status": "resolved",
                "resolution": resolution,
                "resolved_at": datetime.now(timezone.utc).isoformat() + "Z"
            }
        }
        es.update(index='incidents-history', id=incident_id, body=doc)
        print(f"✅ Resolved incident {incident_id} with: {resolution}")
    except Exception as e:
        print(f"⚠️ Failed to resolve incident: {e}")


def run_demo_sequence():
    """Run a full demo sequence"""
    print_header()
    
    input("Press ENTER to start the live demo... ")
    
    # Demo sequence
    demo_scenarios = [
        ("payment-service", 45, True),  # 45 seconds, will resolve
        ("notification-service", 30, False),  # 30 seconds, leave open
    ]
    
    for i, (service_name, duration, should_resolve) in enumerate(demo_scenarios, 1):
        scenario = next(s for s in ERROR_SCENARIOS if s['service'] == service_name)
        
        print(f"\n\n{'=' * 80}")
        print(f"📍 DEMO STEP {i}/{len(demo_scenarios)}")
        print(f"{'=' * 80}")
        
        incident_id = trigger_incident(scenario, duration)
        
        if should_resolve:
            print(f"\n⏳ Waiting 5 seconds before resolution...")
            time.sleep(5)
            resolve_incident(incident_id, scenario['expected_resolution'])
        else:
            print(f"\n⚠️ Leaving incident open for demonstration")
        
        if i < len(demo_scenarios):
            wait_time = 10
            print(f"\n⏸️  Waiting {wait_time}s before next incident...")
            time.sleep(wait_time)
    
    print("\n\n" + "=" * 80)
    print("🎉 DEMO COMPLETE!")
    print("=" * 80)
    print("\n💡 WHAT TO SHOW:")
    print("   1. Go to your Enterprise Memory OS dashboard")
    print("   2. Check 'Historical Patterns' - new patterns should appear")
    print("   3. Check 'Causal Graph' - relationships between services")
    print("   4. Ask the Organizational Memory Agent about recent incidents")
    print("\n💬 Sample Questions for the Agent:")
    print("   - 'Show me what happened in the last hour'")
    print("   - 'What's the best resolution for payment-service failures?'")
    print("   - 'Are there any similar patterns to the current incident?'")
    print("\n" + "=" * 80 + "\n")


def interactive_mode():
    """Interactive mode for custom incident triggers"""
    print_header()
    print("🎮 INTERACTIVE MODE")
    print("=" * 80)
    print("\nAvailable scenarios:")
    for i, scenario in enumerate(ERROR_SCENARIOS, 1):
        print(f"   {i}. {scenario['service']}: {scenario['error']}")
    print("   0. Exit")
    print()
    
    while True:
        try:
            choice = input("\nSelect scenario (0-4): ").strip()
            
            if choice == '0':
                print("👋 Goodbye!")
                break
            
            idx = int(choice) - 1
            if 0 <= idx < len(ERROR_SCENARIOS):
                duration = int(input("Duration in seconds (default 60): ") or "60")
                scenario = ERROR_SCENARIOS[idx]
                
                incident_id = trigger_incident(scenario, duration)
                
                resolve = input("\nResolve this incident? (y/n): ").lower()
                if resolve == 'y':
                    resolve_incident(incident_id, scenario['expected_resolution'])
            else:
                print("Invalid choice!")
        except KeyboardInterrupt:
            print("\n\n👋 Demo stopped by user")
            break
        except Exception as e:
            print(f"Error: {e}")


def main():
    """Main entry point"""
    print("\n🚀 Enterprise Memory OS - Demo Simulator")
    print("\nMode:")
    print("  1. Auto Demo (recommended for presentation)")
    print("  2. Interactive Mode (manual control)")
    
    try:
        mode = input("\nSelect mode (1 or 2): ").strip()
        
        if mode == '1':
            run_demo_sequence()
        elif mode == '2':
            interactive_mode()
        else:
            print("Invalid choice!")
    except KeyboardInterrupt:
        print("\n\n👋 Bye!")


if __name__ == '__main__':
    main()
