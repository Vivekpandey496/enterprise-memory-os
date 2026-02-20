#!/usr/bin/env python3
"""
Error Injection Script for Live Demo
Simulates outages for specific services by injecting error logs
"""

import os
import sys
import time
from datetime import datetime
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

# Load environment from backend directory
script_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(script_dir, '..', '..', 'backend')
env_path = os.path.join(backend_dir, '.env')
load_dotenv(env_path)

# Initialize Elasticsearch
ES_URL = os.getenv('ELASTICSEARCH_URL')
ES_API_KEY = os.getenv('ELASTICSEARCH_API_KEY')

if not ES_URL or not ES_API_KEY:
    print(f"❌ Error: ELASTICSEARCH_URL or ELASTICSEARCH_API_KEY not found in {env_path}")
    print(f"   Please check your .env file exists at: {env_path}")
    sys.exit(1)

es = Elasticsearch(
    ES_URL,
    api_key=ES_API_KEY,
    request_timeout=30
)

# Service configurations with realistic error scenarios
SERVICES = {
    'payment-service': {
        'errors': [
            'Database connection pool exhausted',
            'Payment gateway timeout after 30s',
            'Transaction processing failed',
            'Credit card validation error',
            'Payment API rate limit exceeded'
        ],
        'cascade': ['database-service', 'notification-service']
    },
    'database-service': {
        'errors': [
            'Database query timeout after 30s',
            'Connection refused on port 5432',
            'Deadlock detected in transaction',
            'Maximum connections reached',
            'Disk I/O error during write operation'
        ],
        'cascade': ['api-gateway', 'user-service', 'payment-service']
    },
    'notification-service': {
        'errors': [
            'Out of memory: Java heap space',
            'SMTP server connection timeout',
            'Message queue full',
            'Email delivery failed',
            'Push notification service unavailable'
        ],
        'cascade': ['user-service']
    },
    'api-gateway': {
        'errors': [
            'API rate limit exceeded',
            'Load balancer timeout',
            'SSL certificate validation failed',
            'Upstream service timeout',
            'Request routing failed'
        ],
        'cascade': ['user-service', 'payment-service', 'auth-service']
    },
    'auth-service': {
        'errors': [
            'Redis connection refused on port 6379',
            'Session validation failed',
            'JWT token expired',
            'OAuth provider timeout',
            'User authentication failed'
        ],
        'cascade': ['api-gateway', 'user-service']
    },
    'user-service': {
        'errors': [
            'User database query failed',
            'Cache miss - Redis unavailable',
            'User profile fetch timeout',
            'Data serialization error',
            'Invalid user session'
        ],
        'cascade': ['notification-service']
    },
    'inventory-service': {
        'errors': [
            'Stock count mismatch detected',
            'Warehouse API unavailable',
            'Product database locked',
            'Inventory sync failed',
            'Stock reservation timeout'
        ],
        'cascade': ['database-service']
    },
    'checkout-service': {
        'errors': [
            'Shopping cart session expired',
            'Order processing failed',
            'Inventory reservation failed',
            'Checkout timeout after 45s',
            'Order confirmation error'
        ],
        'cascade': ['payment-service', 'inventory-service', 'notification-service']
    }
}


def inject_error_log(service, error_message, count=1):
    """Inject error logs for a service"""
    logs = []
    timestamp = datetime.utcnow().isoformat() + 'Z'
    
    for i in range(count):
        log = {
            '@timestamp': timestamp,
            'service': {'name': service},
            'service.name': service,
            'log': {'level': 'ERROR'},
            'log.level': 'ERROR',
            'error': {'message': error_message},
            'error.message': error_message,
            'host': {'name': f'{service}-pod-{i % 3 + 1}'},
            'message': f'[{service}] {error_message}',
            'severity': 'CRITICAL' if count > 25 else 'HIGH'
        }
        logs.append(log)
    
    # Bulk index
    bulk_body = []
    for log in logs:
        bulk_body.append({'index': {'_index': 'logs-demo'}})
        bulk_body.append(log)
    
    try:
        response = es.bulk(body=bulk_body)
        if response.get('errors'):
            print(f"❌ Bulk indexing had errors:")
            for item in response['items']:
                if 'error' in item.get('index', {}):
                    print(f"   {item['index']['error']}")
            return False
        return True
    except Exception as e:
        print(f"❌ Error indexing logs: {e}")
        import traceback
        traceback.print_exc()
        return False


def inject_cascade_errors(primary_service, error_count):
    """Inject cascade failure logs for dependent services"""
    config = SERVICES.get(primary_service, {})
    cascade_services = config.get('cascade', [])
    
    print(f"   ⚡ Triggering cascade to {len(cascade_services)} dependent services...")
    
    for dep_service in cascade_services:
        cascade_error = f"Upstream dependency failure: {primary_service} unavailable"
        cascade_count = error_count // 3  # Fewer errors for cascaded services
        
        inject_error_log(dep_service, cascade_error, cascade_count)
        print(f"   ├─ {dep_service}: {cascade_count} errors (cascade)")
    
    return cascade_services


def simulate_outage(service, duration_seconds=120, error_rate=10):
    """
    Simulate a service outage
    
    Args:
        service: Service name
        duration_seconds: How long to inject errors (default 2 minutes)
        error_rate: Errors per 10 seconds (default 10)
    """
    if service not in SERVICES:
        print(f"❌ Unknown service: {service}")
        print(f"Available services: {', '.join(SERVICES.keys())}")
        return
    
    config = SERVICES[service]
    errors = config['errors']
    
    print(f"\n🔥 ════════════════════════════════════════════════════")
    print(f"🚨 SIMULATING OUTAGE: {service}")
    print(f"════════════════════════════════════════════════════")
    print(f"   Duration: {duration_seconds}s")
    print(f"   Error Rate: {error_rate} errors per 10s")
    print(f"   Total Expected Errors: ~{(duration_seconds // 10) * error_rate}")
    print(f"════════════════════════════════════════════════════\n")
    
    iterations = duration_seconds // 10
    total_errors = 0
    
    for i in range(iterations):
        # Randomly select error message
        import random
        error_message = random.choice(errors)
        
        # Inject errors
        success = inject_error_log(service, error_message, error_rate)
        
        if success:
            total_errors += error_rate
            print(f"⏱️  [{i+1}/{iterations}] Injected {error_rate} errors → {error_message[:50]}...")
        else:
            print(f"❌ [{i+1}/{iterations}] Failed to inject errors")
        
        # Inject cascade every 3rd iteration
        if i > 0 and i % 3 == 0:
            cascade_services = inject_cascade_errors(service, error_rate)
        
        time.sleep(10)
    
    print(f"\n✅ Outage simulation complete!")
    print(f"   Total Errors Injected: {total_errors}")
    print(f"   Service: {service}")
    print(f"\n💡 Check the Live Monitor at: http://localhost:3002/live-monitor")
    print(f"════════════════════════════════════════════════════\n")


def quick_spike(service, count=120):
    """Inject a quick spike of errors (for instant outage - 120 errors to exceed 100 threshold)"""
    if service not in SERVICES:
        print(f"❌ Unknown service: {service}")
        return
    
    config = SERVICES[service]
    errors = config['errors']
    
    print(f"\n🔥 QUICK SPIKE: {service}")
    print(f"   Injecting {count} errors immediately...")
    
    import random
    error_message = random.choice(errors)
    
    success = inject_error_log(service, error_message, count)
    
    if success:
        print(f"✅ {count} errors injected for {service}")
        print(f"   Error: {error_message}")
        
        # Trigger cascade
        cascade_services = inject_cascade_errors(service, count)
        
        print(f"\n💡 Outage should be detected within 10-20 seconds!")
        print(f"   Check: http://localhost:3002/live-monitor\n")
    else:
        print(f"❌ Failed to inject errors")


def show_menu():
    """Show interactive menu"""
    print("\n" + "="*60)
    print("🚨 ERROR INJECTION TOOL - LIVE DEMO")
    print("="*60)
    print("\nAvailable Services:")
    for idx, service in enumerate(SERVICES.keys(), 1):
        print(f"   {idx}. {service}")
    print("\nOptions:")
    print("   Q: Quick spike (120 errors instantly)")
    print("   S: Sustained outage (2 minutes)")
    print("   X: Exit")
    print("="*60)


if __name__ == '__main__':
    print("\n🎬 Enterprise Memory OS - Error Injection Demo Tool")
    
    # Check if service provided as argument
    if len(sys.argv) > 1:
        service = sys.argv[1]
        mode = sys.argv[2] if len(sys.argv) > 2 else 'quick'
        
        if mode == 'quick':
            quick_spike(service)  # Uses default count=120
        else:
            duration = int(sys.argv[3]) if len(sys.argv) > 3 else 120
            simulate_outage(service, duration_seconds=duration)
    else:
        # Interactive mode
        while True:
            show_menu()
            choice = input("\nEnter your choice: ").strip()
            
            if choice.upper() == 'X':
                print("👋 Exiting...")
                break
            
            # Select service
            try:
                service_idx = int(choice) - 1
                services_list = list(SERVICES.keys())
                
                if 0 <= service_idx < len(services_list):
                    service = services_list[service_idx]
                    
                    mode = input("\nMode? (Q)uick spike or (S)ustained outage: ").strip().upper()
                    
                    if mode == 'Q':
                        quick_spike(service)  # Uses default count=120
                    elif mode == 'S':
                        duration = input("Duration in seconds (default 120): ").strip()
                        duration = int(duration) if duration else 120
                        simulate_outage(service, duration_seconds=duration)
                    else:
                        print("❌ Invalid mode")
                else:
                    print("❌ Invalid service number")
            except ValueError:
                print("❌ Invalid input")
            
            input("\nPress Enter to continue...")

