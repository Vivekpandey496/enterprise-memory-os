#!/usr/bin/env python3
import os
import sys
from datetime import datetime
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

# Load environment
backend_dir = '../../backend'
env_path = os.path.join(os.path.dirname(__file__), backend_dir, '.env')
load_dotenv(env_path)

ES_URL = os.getenv('ELASTICSEARCH_URL')
ES_API_KEY = os.getenv('ELASTICSEARCH_API_KEY')

print(f'🔍 Testing Elasticsearch Connection...')
print(f'URL: {ES_URL}')
print(f'API Key exists: {bool(ES_API_KEY)}')

es = Elasticsearch(ES_URL, api_key=ES_API_KEY, request_timeout=30)

# Test connection
try:
    info = es.info()
    print(f'✅ Connected: {info["cluster_name"]}')
except Exception as e:
    print(f'❌ Connection failed: {e}')
    sys.exit(1)

# Test indexing
log = {
    '@timestamp': datetime.utcnow().isoformat() + 'Z',
    'service': {'name': 'test-service'},
    'service.name': 'test-service',
    'log': {'level': 'ERROR'},
    'log.level': 'ERROR',
    'error': {'message': 'Test error'},
    'error.message': 'Test error',
    'message': 'Test error message',
    'host': {'name': 'test-host'}
}

try:
    response = es.index(index='logs-demo', document=log)
    print(f'✅ Test log indexed: {response["result"]}')
    print(f'   Document ID: {response["_id"]}')
    
    # Verify it's there
    import time
    time.sleep(2)  # Wait for indexing
    
    result = es.search(index='logs-demo', body={
        'size': 1,
        'query': {'term': {'service.name.keyword': 'test-service'}},
        'sort': [{'@timestamp': 'desc'}]
    })
    
    if result['hits']['total']['value'] > 0:
        print(f'✅ Verified: Log found in Elasticsearch!')
    else:
        print(f'⚠️  Warning: Log indexed but not found in search')
        
except Exception as e:
    print(f'❌ Index failed: {e}')
    import traceback
    traceback.print_exc()
