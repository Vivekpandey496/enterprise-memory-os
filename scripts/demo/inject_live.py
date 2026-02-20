#!/usr/bin/env python3
"""Live error injection with correct timestamps"""
import os
import sys
from datetime import datetime, timezone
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
count = int(sys.argv[2]) if len(sys.argv) > 2 else 120  # Default 120 errors (above 100 threshold)

print(f'\n🔥🔥🔥 LIVE ERROR INJECTION 🔥🔥🔥')
print(f'Service: {service}')
print(f'Count: {count}')
print(f'Time: Using CURRENT timestamp (not UTC)\n')

errors = [
    'Database connection pool exhausted',
    'Transaction processing failed',
    'API rate limit exceeded',
    'Payment gateway timeout',
    'Connection refused'
]

# Fast batch injection (all errors in 10-20 seconds)
start_time = time.time()

for i in range(count):
    # Use timezone-aware datetime.now() instead of utcnow()
    timestamp = datetime.now(timezone.utc).isoformat()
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
        es.index(index='logs-demo', document=log)  # Fast async indexing
        if (i + 1) % 10 == 0:
            print(f'   ✓ {i + 1}/{count} errors injected...', flush=True)
    except Exception as e:
        print(f'   ❌ Error at {i}: {e}')
        break
    
    # No delay needed - ES can handle burst writes!

elapsed = time.time() - start_time

# Refresh index to make all docs searchable immediately
print(f'\n⏳ Refreshing index to make errors searchable...', flush=True)
es.indices.refresh(index='logs-demo')
print(f'✅ Index refreshed!', flush=True)

print(f'\n✅ DONE! {count} errors with LIVE timestamps')
print(f'⚡ Injection took: {elapsed:.1f} seconds (much faster for demo!)')
print(f'🔥 Last error timestamp: {timestamp}')
print(f'📊 Monitoring will detect within 10 seconds!')
print(f'🔗 Check: http://localhost:3002/live-monitor\n')

