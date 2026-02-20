#!/usr/bin/env python3
"""Test what the monitoring loop sees"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend'))

from elasticsearch import Elasticsearch
from dotenv import load_dotenv

# Load from backend
backend_dir = '../../backend'
env_path = os.path.join(os.path.dirname(__file__), backend_dir, '.env')
load_dotenv(env_path)

ES_URL = os.getenv('ELASTICSEARCH_URL')
ES_API_KEY = os.getenv('ELASTICSEARCH_API_KEY')

es = Elasticsearch(ES_URL, api_key=ES_API_KEY, request_timeout=30)

print("🔍 Simulating monitoring loop query...\n")

# Exact query from incident_detector.py
query = {
    "size": 0,
    "query": {
        "bool": {
            "must": [
                {"range": {"@timestamp": {"gte": "now-2m"}}},
                {"terms": {"log.level": ["ERROR", "FATAL"]}}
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

result = es.search(index='logs-demo', body=query)

print(f"Total errors in last 2 min: {result['hits']['total']['value']}\n")

if result['aggregations']['by_service']['buckets']:
    for bucket in result['aggregations']['by_service']['buckets']:
        service = bucket['key']
        error_count = bucket['doc_count']
        
        print(f"Service: {service}")
        print(f"  Error count: {error_count}")
        print(f"  Threshold: >15")
        print(f"  Would trigger: {'YES ✅' if error_count > 15 else 'NO ❌'}")
        
        if error_count > 15:
            print(f"\n  🚨 OUTAGE SHOULD BE DECLARED FOR {service}!\n")
        print()
else:
    print("❌ No services with errors found\n")
