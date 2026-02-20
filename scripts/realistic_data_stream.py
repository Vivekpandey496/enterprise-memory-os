#!/usr/bin/env python3
"""
Realistic Real-Time Data Generator for Enterprise Memory OS
Simulates a production environment with mostly successful operations and occasional errors
"""

import os
import random
import time
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Elasticsearch connection
es = Elasticsearch(
    os.getenv('ELASTICSEARCH_URL'),
    api_key=os.getenv('ELASTICSEARCH_API_KEY')
)

# Services with realistic weights (some services are busier than others)
SERVICES = [
    {'name': 'payment-service', 'weight': 30},
    {'name': 'api-gateway', 'weight': 25},
    {'name': 'auth-service', 'weight': 20},
    {'name': 'notification-service', 'weight': 10},
    {'name': 'user-service', 'weight': 8},
    {'name': 'database-service', 'weight': 3},
    {'name': 'inventory-service', 'weight': 2},
    {'name': 'checkout-service', 'weight': 2},
]

# Realistic log levels distribution (99.5% success, 0.5% errors)
# This prevents false outage triggers while streaming
LOG_LEVELS = [
    {'level': 'INFO', 'weight': 85},
    {'level': 'DEBUG', 'weight': 14},
    {'level': 'WARN', 'weight': 0.5},
    {'level': 'ERROR', 'weight': 0.4},
    {'level': 'FATAL', 'weight': 0.1},
]

# Realistic error messages with probabilities
ERROR_MESSAGES = [
    {'message': 'Database connection pool exhausted', 'severity': 'CRITICAL', 'weight': 2},
    {'message': 'Out of memory: Java heap space', 'severity': 'CRITICAL', 'weight': 2},
    {'message': 'API rate limit exceeded', 'severity': 'HIGH', 'weight': 3},
    {'message': 'Database query timeout after 30s', 'severity': 'HIGH', 'weight': 3},
    {'message': 'Redis connection refused on port 6379', 'severity': 'HIGH', 'weight': 2},
    {'message': 'SSL certificate validation failed', 'severity': 'MEDIUM', 'weight': 3},
    {'message': 'Transaction rolled back due to deadlock', 'severity': 'MEDIUM', 'weight': 3},
    {'message': 'Thread pool exhaustion detected', 'severity': 'MEDIUM', 'weight': 2},
    {'message': 'Network timeout connecting to upstream service', 'severity': 'MEDIUM', 'weight': 5},
    {'message': 'Invalid user token - authentication failed', 'severity': 'LOW', 'weight': 10},
]

# Successful operations messages
SUCCESS_MESSAGES = [
    'Request processed successfully',
    'Transaction completed',
    'User authenticated successfully',
    'Payment processed',
    'Order created successfully',
    'Notification sent',
    'Cache hit - returning cached data',
    'Database query completed in 45ms',
    'API call successful',
    'Session created',
    'Data validation passed',
    'File uploaded successfully',
    'Email queued for delivery',
    'WebSocket connection established',
    'Configuration loaded',
]

# Resolutions for incidents
RESOLUTIONS = [
    'Increased connection pool size',
    'Rolled back deployment',
    'Restarted service pods',
    'Scaled up infrastructure',
    'Fixed configuration',
    'Updated timeout settings',
    'Cleared cache',
    'Applied security patch',
]

def weighted_choice(items):
    """Choose item based on weight"""
    total = sum(item['weight'] for item in items)
    r = random.uniform(0, total)
    upto = 0
    for item in items:
        if upto + item['weight'] >= r:
            return item
    return items[-1]

def generate_log():
    """Generate a realistic log entry"""
    service = weighted_choice(SERVICES)
    log_level_obj = weighted_choice(LOG_LEVELS)
    log_level = log_level_obj['level']
    
    # Generate message based on log level
    if log_level in ['ERROR', 'FATAL']:
        error = weighted_choice(ERROR_MESSAGES)
        message = error['message']
        error_message = message
    else:
        message = random.choice(SUCCESS_MESSAGES)
        error_message = None
    
    log = {
        '@timestamp': datetime.utcnow().isoformat() + 'Z',
        'log.level': log_level,
        'service.name': service['name'],
        'host.name': f"{service['name']}-{random.randint(1, 5)}",
        'message': message,
        'response_time_ms': random.randint(10, 500) if log_level in ['INFO', 'DEBUG'] else random.randint(500, 5000),
        'user_id': f"user_{random.randint(1000, 9999)}",
        'request_id': f"req_{int(time.time())}_{random.randint(1000, 9999)}",
    }
    
    if error_message:
        log['error.message'] = error_message
    
    return log

def generate_metric():
    """Generate realistic metrics"""
    service = weighted_choice(SERVICES)
    
    # Mostly healthy metrics (70-90% CPU, 60-80% memory for normal, spikes for errors)
    is_healthy = random.random() > 0.05  # 95% healthy
    
    if is_healthy:
        cpu_usage = random.uniform(30, 75)
        memory_usage = random.uniform(50, 70)
        error_rate = random.uniform(0, 2)
    else:
        cpu_usage = random.uniform(85, 99)
        memory_usage = random.uniform(80, 95)
        error_rate = random.uniform(10, 30)
    
    metric = {
        '@timestamp': datetime.utcnow().isoformat() + 'Z',
        'service.name': service['name'],
        'host.name': f"{service['name']}-{random.randint(1, 5)}",
        'metrics.cpu_percent': round(cpu_usage, 2),
        'metrics.memory_percent': round(memory_usage, 2),
        'metrics.request_count': random.randint(100, 1000) if is_healthy else random.randint(10, 100),
        'metrics.error_rate': round(error_rate, 2),
        'metrics.response_time_p95': random.randint(50, 200) if is_healthy else random.randint(500, 2000),
        'metrics.active_connections': random.randint(10, 100),
    }
    
    return metric

def generate_incident():
    """Generate a realistic incident (rare - only when errors cluster)"""
    service = weighted_choice(SERVICES)
    error = weighted_choice(ERROR_MESSAGES)
    
    # Most incidents get resolved quickly
    status = 'resolved' if random.random() > 0.1 else 'open'
    
    incident = {
        '@timestamp': datetime.utcnow().isoformat() + 'Z',
        'incident.id': f"INC-{random.randint(10000, 99999)}",
        'service.name': service['name'],
        'severity': error['severity'],
        'title': f"{service['name']} experiencing issues",
        'description': error['message'],
        'error.message': error['message'],
        'status': status,
        'services_affected': [service['name']] + random.sample(
            [s['name'] for s in SERVICES if s['name'] != service['name']], 
            k=random.randint(0, 2)
        ),
    }
    
    if status == 'resolved':
        incident['resolution'] = random.choice(RESOLUTIONS)
        incident['time_to_resolve_minutes'] = random.randint(5, 120)
    
    return incident

def simulate_cascade_failure():
    """Simulate a realistic cascade failure scenario"""
    print("\n🔥 SIMULATING CASCADE FAILURE...")
    
    # Start with one service failing
    primary_service = weighted_choice(SERVICES)
    error = weighted_choice([e for e in ERROR_MESSAGES if e['severity'] in ['CRITICAL', 'HIGH']])
    
    print(f"   Primary failure: {primary_service['name']} - {error['message']}")
    
    # Generate incident
    incident = generate_incident()
    es.index(index='incidents-history', document=incident)
    
    # Generate error logs for primary service
    for _ in range(5):
        log = generate_log()
        log['service.name'] = primary_service['name']
        log['log.level'] = 'ERROR'
        log['error.message'] = error['message']
        es.index(index='logs-demo', document=log)
        time.sleep(0.2)
    
    # Cascade to dependent services
    affected_services = random.sample([s for s in SERVICES if s['name'] != primary_service['name']], k=2)
    
    for service in affected_services:
        print(f"   Cascade to: {service['name']}")
        
        # Generate errors for affected service
        for _ in range(3):
            log = generate_log()
            log['service.name'] = service['name']
            log['log.level'] = 'ERROR'
            log['error.message'] = 'Upstream service unavailable'
            es.index(index='logs-demo', document=log)
            time.sleep(0.2)
    
    print("   ✅ Cascade simulation complete\n")

def main():
    """Main continuous data generation loop"""
    print("=" * 70)
    print("🚀 REALISTIC REAL-TIME DATA GENERATOR FOR ENTERPRISE MEMORY OS")
    print("=" * 70)
    print(f"Elasticsearch: {os.getenv('ELASTICSEARCH_URL')}")
    print("=" * 70)
    print("\n📊 Generation Rates:")
    print("   - Logs: 10-20 per second (99.5% success, 0.5% errors)")
    print("   - Metrics: 1 per second")
    print("   - Incidents: Every 5-10 minutes (historical only)")
    print("   - Cascade Failures: Every 30-60 minutes (very rare)")
    print("\n🎯 Data Distribution:")
    print("   - 99% Normal Operations (INFO, DEBUG)")
    print("   - 0.5% Warnings")
    print("   - 0.5% Errors (won't trigger false outages)")
    print("\n⏸️  Press Ctrl+C to stop\n")
    print("=" * 70)
    
    iteration = 0
    last_incident_time = time.time()
    last_cascade_time = time.time()
    
    try:
        while True:
            iteration += 1
            current_time = time.time()
            
            # Generate logs (10-20 per second)
            num_logs = random.randint(10, 20)
            for _ in range(num_logs):
                log = generate_log()
                es.index(index='logs-demo', document=log)
            
            # Generate metric (1 per second)
            metric = generate_metric()
            es.index(index='metrics-demo', document=metric)
            
            # Generate incident occasionally (every 5-10 minutes)
            if current_time - last_incident_time > random.randint(300, 600):
                incident = generate_incident()
                es.index(index='incidents-history', document=incident)
                last_incident_time = current_time
                print(f"💥 Incident created: {incident['incident.id']} - {incident['service.name']}")
            
            # Generate cascade failure very rarely (every 30-60 minutes)
            if current_time - last_cascade_time > random.randint(1800, 3600):
                simulate_cascade_failure()
                last_cascade_time = current_time
            
            # Progress indicator
            if iteration % 10 == 0:
                print(f"✓ Iteration {iteration} - Generated {num_logs} logs, 1 metric", end='\r')
            
            # Sleep for 1 second
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping data generation...")
        print(f"✅ Generated data for {iteration} seconds")
        print("=" * 70)

if __name__ == '__main__':
    main()

