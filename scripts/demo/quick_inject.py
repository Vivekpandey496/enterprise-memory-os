#!/usr/bin/env python3
"""Quick error injection that definitely works"""
import os
import sys
from datetime import datetime
from elasticsearch import Elasticsearch
from dotenv import load_dotenv
import time

# Load environment
backend_dir = '../../backend'
env_path = os.path.join(os.path.dirname(__file__), backend_dir, '.env')
load_dotenv(env_path)

ES_URL = os.getenv('ELASTICSEARCH_URL')
ES_API_KEY = os.getenv('ELASTICSEARCH_API_KEY')

es = Elasticsearch(ES_URL, api_key=ES_API_KEY, request_timeout=30)

service = sys.argv[1] if len(sys.argv) > 1 else 'payment-service'
count = int(sys.argv[2]) if len(sys.argv) > 2 else 30

print(f'\n🔥 Injecting {count} errors for {service}...\n')

errors = [
    'Database connection pool exhausted',
    'Transaction processing failed',
    'API rate limit exceeded',
    'Payment gateway timeout',
    'Connection refused'
]

for i in range(count):
    timestamp = datetime.utcnow().isoformat() + 'Z'
    error_msg = errors[i % len(errors)]
    
    log = {
        '@timestamp': timestamp,
        'service': {'name': service},
        'service.name': service,
        'log': {'level': 'ERROR'},
        'log.level': 'ERROR',
        'error': {'message': error_msg},
        'error.message': error_msg,
        'message': f'[{service}] {error_msg}',
        'host': {'name': f'{service}-pod-{i % 3 + 1}'},
        'severity': 'CRITICAL' if count > 25 else 'HIGH'
    }
    
    try:
        es.index(index='logs-demo', document=log)
        if (i + 1) % 10 == 0:
            print(f'   ✓ {i + 1}/{count} errors injected...')
        time.sleep(0.1)  # Small delay to avoid overwhelming
    except Exception as e:
        print(f'   ❌ Error at {i}: {e}')
        break

print(f'\n✅ Done! {count} errors injected for {service}')
print(f'📊 Monitoring should detect within 10-20 seconds')
print(f'🔗 Check: http://localhost:3002/live-monitor\n')
