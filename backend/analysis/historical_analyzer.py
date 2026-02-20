"""
Historical Incident Analyzer - Finds patterns and learns from past incidents
"""

from typing import Dict, List, Tuple
from collections import defaultdict, Counter
from datetime import datetime, timedelta
import re


class HistoricalAnalyzer:
    """Analyzes historical incidents to find patterns and learn"""
    
    def __init__(self):
        self.patterns = []
        self.incident_database = []
    
    def load_incidents(self, incidents: List[Dict]):
        """Load historical incidents into memory"""
        self.incident_database = incidents
        self._analyze_patterns()
    
    def _analyze_patterns(self):
        """Analyze loaded incidents to find recurring patterns"""
        # Group by similarity
        pattern_groups = defaultdict(list)
        
        for incident in self.incident_database:
            # Create a pattern signature
            signature = self._create_signature(incident)
            pattern_groups[signature].append(incident)
        
        # Convert to pattern objects
        self.patterns = []
        for signature, incidents in pattern_groups.items():
            if len(incidents) >= 2:  # Only patterns that occurred multiple times
                pattern = self._create_pattern(signature, incidents)
                self.patterns.append(pattern)
        
        # Sort by frequency
        self.patterns.sort(key=lambda p: p['frequency'], reverse=True)
    
    def _create_signature(self, incident: Dict) -> str:
        """Create a signature for pattern matching"""
        # Use service, severity, and simplified error message
        service = incident.get('service.name', 'unknown')
        severity = incident.get('severity', 'unknown')
        
        # Simplify error message (remove numbers, IDs, etc.)
        error = incident.get('error.message', '')
        error = re.sub(r'\d+', 'N', error)  # Replace numbers
        error = re.sub(r'[a-f0-9-]{32,}', 'ID', error)  # Replace IDs/hashes
        
        return f"{service}::{severity}::{error[:50]}"
    
    def _create_pattern(self, signature: str, incidents: List[Dict]) -> Dict:
        """Create a pattern object from grouped incidents"""
        # Extract pattern details
        timestamps = [datetime.fromisoformat(inc['@timestamp'].replace('Z', '+00:00')) 
                     for inc in incidents if '@timestamp' in inc]
        
        resolutions = [inc.get('resolution') for inc in incidents if inc.get('resolution')]
        resolution_times = []
        
        for inc in incidents:
            if inc.get('status') == 'resolved' and '@timestamp' in inc and 'updated_at' in inc:
                try:
                    start = datetime.fromisoformat(inc['@timestamp'].replace('Z', '+00:00'))
                    end = datetime.fromisoformat(inc['updated_at'].replace('Z', '+00:00'))
                    resolution_times.append((end - start).total_seconds() / 3600)  # hours
                except:
                    pass
        
        # Find most effective resolution
        resolution_effectiveness = Counter(resolutions)
        best_resolution = resolution_effectiveness.most_common(1)[0] if resolutions else ('Unknown', 0)
        
        # Detailed incident list with all info
        detailed_incidents = []
        for inc in incidents:
            detailed_incidents.append({
                'incident_id': inc.get('incident.id', 'unknown'),
                'title': inc.get('title', 'No title'),
                'timestamp': inc.get('@timestamp'),
                'resolution': inc.get('resolution'),
                'status': inc.get('status', 'unknown'),
                'error_message': inc.get('error.message', 'No error'),
            })
        
        # Sort by timestamp
        detailed_incidents.sort(key=lambda x: x['timestamp'] if x['timestamp'] else '', reverse=True)
        
        # Calculate resolution effectiveness (what worked vs what didn't)
        resolution_attempts = {}
        for inc in incidents:
            res = inc.get('resolution')
            if res:
                if res not in resolution_attempts:
                    resolution_attempts[res] = {'total': 0, 'successful': 0}
                resolution_attempts[res]['total'] += 1
                if inc.get('status') == 'resolved':
                    resolution_attempts[res]['successful'] += 1
        
        return {
            'id': hash(signature) % 10000,
            'signature': signature,
            'frequency': len(incidents),
            'first_occurrence': min(timestamps) if timestamps else None,
            'last_occurrence': max(timestamps) if timestamps else None,
            'services': list(set(inc.get('service.name') for inc in incidents if inc.get('service.name'))),
            'severity': incidents[0].get('severity', 'UNKNOWN'),
            'error_message': incidents[0].get('error.message', 'No error message'),
            'best_resolution': best_resolution[0],
            'resolution_success_rate': best_resolution[1] / len(incidents) if len(incidents) > 0 else 0,
            'avg_resolution_time_hours': sum(resolution_times) / len(resolution_times) if resolution_times else None,
            'incidents': [inc.get('incident.id', 'unknown') for inc in incidents],
            'detailed_incidents': detailed_incidents,  # NEW: Full incident details
            'resolution_attempts': resolution_attempts,  # NEW: What was tried and what worked
        }
    
    def find_similar_incidents(self, current_incident: Dict, top_n: int = 5) -> List[Dict]:
        """Find similar past incidents"""
        current_signature = self._create_signature(current_incident)
        
        # Calculate similarity scores
        similarities = []
        for pattern in self.patterns:
            score = self._calculate_similarity(current_signature, pattern['signature'])
            if score > 0.5:  # Threshold
                similarities.append({
                    'pattern': pattern,
                    'similarity_score': score,
                    'recommendation': self._create_recommendation(pattern),
                })
        
        # Sort by similarity
        similarities.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return similarities[:top_n]
    
    def _calculate_similarity(self, sig1: str, sig2: str) -> float:
        """Calculate similarity between two signatures"""
        parts1 = set(sig1.split('::'))
        parts2 = set(sig2.split('::'))
        
        # Jaccard similarity
        intersection = len(parts1 & parts2)
        union = len(parts1 | parts2)
        
        return intersection / union if union > 0 else 0.0
    
    def _create_recommendation(self, pattern: Dict) -> str:
        """Create action recommendation based on pattern"""
        resolution = pattern.get('best_resolution', 'Unknown')
        success_rate = pattern.get('resolution_success_rate', 0)
        frequency = pattern.get('frequency', 0)
        
        if resolution and resolution != 'Unknown':
            return (
                f"This pattern has occurred {frequency} times. "
                f"Resolution '{resolution}' worked in {success_rate*100:.0f}% of cases. "
                f"Average resolution time: {pattern.get('avg_resolution_time_hours', 0):.1f} hours."
            )
        else:
            return f"This pattern has occurred {frequency} times but no clear resolution pattern found."
    
    def get_top_patterns(self, limit: int = 10) -> List[Dict]:
        """Get most frequent patterns"""
        return self.patterns[:limit]
    
    def get_recent_patterns(self, days: int = 30) -> List[Dict]:
        """Get patterns that occurred recently"""
        cutoff = datetime.now() - timedelta(days=days)
        
        recent = [
            p for p in self.patterns 
            if p['last_occurrence'] and p['last_occurrence'] >= cutoff
        ]
        
        return sorted(recent, key=lambda p: p['last_occurrence'], reverse=True)
    
    def predict_next_occurrence(self, pattern_id: int) -> Dict:
        """Predict when a pattern might occur next based on historical frequency"""
        pattern = next((p for p in self.patterns if p['id'] == pattern_id), None)
        
        if not pattern or not pattern['first_occurrence'] or not pattern['last_occurrence']:
            return {'prediction': 'Insufficient data'}
        
        # Calculate average time between occurrences
        time_span = (pattern['last_occurrence'] - pattern['first_occurrence']).total_seconds()
        frequency = pattern['frequency']
        
        if frequency <= 1:
            return {'prediction': 'Insufficient data'}
        
        avg_interval_days = (time_span / (frequency - 1)) / 86400  # Convert to days
        
        # Project next occurrence
        next_occurrence = pattern['last_occurrence'] + timedelta(days=avg_interval_days)
        
        # Calculate confidence based on regularity
        confidence = min(0.9, frequency / 10)  # More occurrences = higher confidence
        
        return {
            'predicted_date': next_occurrence.isoformat(),
            'confidence': confidence,
            'avg_interval_days': avg_interval_days,
            'based_on_occurrences': frequency,
        }
    
    def get_stats(self) -> Dict:
        """Get overall statistics"""
        # Count incidents per service and track highest severity
        service_stats = {}
        severity_priority = {'CRITICAL': 3, 'HIGH': 2, 'MEDIUM': 1, 'LOW': 0}
        
        for inc in self.incident_database:
            service_name = inc.get('service.name')
            if not service_name:
                continue
            
            severity = inc.get('severity', 'MEDIUM')
            
            if service_name not in service_stats:
                service_stats[service_name] = {
                    'name': service_name,
                    'incident_count': 0,
                    'severity': severity,
                    'severity_priority': severity_priority.get(severity, 0)
                }
            
            service_stats[service_name]['incident_count'] += 1
            
            # Update to highest severity
            current_priority = severity_priority.get(severity, 0)
            if current_priority > service_stats[service_name]['severity_priority']:
                service_stats[service_name]['severity'] = severity
                service_stats[service_name]['severity_priority'] = current_priority
        
        # Convert to list and sort by incident count
        services_list = [
            {'name': s['name'], 'incident_count': s['incident_count'], 'severity': s['severity']}
            for s in service_stats.values()
        ]
        services_list.sort(key=lambda x: x['incident_count'], reverse=True)
        
        return {
            'total_incidents': len(self.incident_database),
            'unique_patterns': len(self.patterns),
            'avg_pattern_frequency': sum(p['frequency'] for p in self.patterns) / len(self.patterns) if self.patterns else 0,
            'most_frequent_pattern': self.patterns[0] if self.patterns else None,
            'services_affected': len(service_stats),
            'services': services_list,
        }

