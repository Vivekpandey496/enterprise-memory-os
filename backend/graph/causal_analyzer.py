"""
Causal Graph Analyzer - Builds cause-and-effect relationships
from historical incident and log data.
"""

import networkx as nx
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from collections import defaultdict


class CausalGraphAnalyzer:
    """Analyzes temporal sequences to build causal relationships"""
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.correlation_threshold = 0.6
        self.time_window_minutes = 15
    
    def build_graph_from_logs(self, logs_data: List[Dict]) -> nx.DiGraph:
        """
        Build causal graph from log data.
        
        Looks for temporal sequences where:
        - Service A has errors
        - Shortly after (within time window), Service B has errors
        - This pattern repeats multiple times
        
        Returns directed graph where edges represent causality
        """
        # Group errors by time buckets
        time_buckets = defaultdict(list)
        
        for log in logs_data:
            if log.get('log.level') in ['ERROR', 'FATAL', 'CRITICAL']:
                timestamp = datetime.fromisoformat(log['@timestamp'].replace('Z', '+00:00'))
                bucket = timestamp.replace(second=0, microsecond=0)
                
                time_buckets[bucket].append({
                    'service': log.get('service.name'),
                    'error': log.get('error.message', 'Unknown error'),
                    'timestamp': timestamp
                })
        
        # Find temporal correlations
        causality_pairs = defaultdict(int)
        
        sorted_buckets = sorted(time_buckets.keys())
        for i, bucket in enumerate(sorted_buckets):
            current_services = {item['service'] for item in time_buckets[bucket]}
            
            # Look ahead in next few time windows
            for j in range(i + 1, min(i + self.time_window_minutes + 1, len(sorted_buckets))):
                next_bucket = sorted_buckets[j]
                next_services = {item['service'] for item in time_buckets[next_bucket]}
                
                # Record potential causal relationships
                for service_a in current_services:
                    for service_b in next_services:
                        if service_a != service_b:
                            causality_pairs[(service_a, service_b)] += 1
        
        # Build graph from strong correlations
        if causality_pairs:
            max_count = max(causality_pairs.values())
            
            for (service_a, service_b), count in causality_pairs.items():
                correlation = count / max_count
                
                if correlation >= self.correlation_threshold:
                    self.graph.add_edge(
                        service_a, 
                        service_b,
                        weight=correlation,
                        count=count,
                        type='temporal_correlation'
                    )
        
        return self.graph
    
    def find_cascade_paths(self, start_service: str) -> List[List[str]]:
        """Find all cascade failure paths starting from a service"""
        if start_service not in self.graph:
            return []
        
        # Find all simple paths from start to any leaf node
        paths = []
        for node in self.graph.nodes():
            if self.graph.out_degree(node) == 0:  # Leaf node
                try:
                    all_paths = list(nx.all_simple_paths(
                        self.graph, 
                        start_service, 
                        node, 
                        cutoff=5  # Max depth
                    ))
                    paths.extend(all_paths)
                except nx.NetworkXNoPath:
                    continue
        
        return paths
    
    def get_root_causes(self) -> List[str]:
        """Identify services that are often root causes (have no incoming edges)"""
        root_causes = [
            node for node in self.graph.nodes() 
            if self.graph.in_degree(node) == 0 and self.graph.out_degree(node) > 0
        ]
        return root_causes
    
    def get_impact_score(self, service: str) -> float:
        """Calculate impact score based on how many services it can affect"""
        if service not in self.graph:
            return 0.0
        
        # Use PageRank to measure importance
        try:
            pagerank = nx.pagerank(self.graph)
            return pagerank.get(service, 0.0)
        except:
            # Fallback to out-degree
            return self.graph.out_degree(service) / max(1, len(self.graph.nodes()))
    
    def predict_cascade(self, current_failing_service: str) -> List[Dict]:
        """Predict which services will likely fail next based on causal graph"""
        if current_failing_service not in self.graph:
            return []
        
        predictions = []
        
        # Get direct successors with their weights
        for successor in self.graph.successors(current_failing_service):
            edge_data = self.graph.get_edge_data(current_failing_service, successor)
            
            predictions.append({
                'service': successor,
                'confidence': edge_data.get('weight', 0.0),
                'historical_count': edge_data.get('count', 0),
                'estimated_time_minutes': 5,  # Based on time window used
            })
        
        # Sort by confidence
        predictions.sort(key=lambda x: x['confidence'], reverse=True)
        
        return predictions
    
    def get_graph_stats(self) -> Dict:
        """Get statistics about the causal graph"""
        return {
            'total_services': len(self.graph.nodes()),
            'total_relationships': len(self.graph.edges()),
            'root_causes': self.get_root_causes(),
            'most_impactful': sorted(
                [(node, self.get_impact_score(node)) for node in self.graph.nodes()],
                key=lambda x: x[1],
                reverse=True
            )[:5],
            'isolated_services': list(nx.isolates(self.graph)),
        }
    
    def to_json(self) -> Dict:
        """Convert graph to JSON for frontend visualization"""
        nodes = [
            {
                'id': node,
                'label': node,
                'impact_score': self.get_impact_score(node),
                'is_root_cause': node in self.get_root_causes(),
                'out_degree': self.graph.out_degree(node),
                'in_degree': self.graph.in_degree(node),
            }
            for node in self.graph.nodes()
        ]
        
        edges = [
            {
                'source': source,
                'target': target,
                'weight': data.get('weight', 0),
                'count': data.get('count', 0),
            }
            for source, target, data in self.graph.edges(data=True)
        ]
        
        return {
            'nodes': nodes,
            'edges': edges,
            'stats': self.get_graph_stats(),
        }
