"""
Counterfactual Analyzer - "What if" scenario analysis
based on historical data
"""

from typing import Dict, List
from datetime import datetime, timedelta


class CounterfactualAnalyzer:
    """Performs counterfactual analysis on incidents"""
    
    def __init__(self, historical_analyzer):
        self.historical_analyzer = historical_analyzer
    
    def analyze(self, incident: Dict, counterfactual_action: str, action_time_offset_minutes: int = 0) -> Dict:
        """
        Analyze what would have happened if a different action was taken.
        
        Args:
            incident: The actual incident
            counterfactual_action: The action that could have been taken
            action_time_offset_minutes: How much earlier/later (negative for earlier)
        
        Returns:
            Analysis with predicted outcome, confidence, and comparison
        """
        
        # Find similar incidents
        similar = self.historical_analyzer.find_similar_incidents(incident, top_n=10)
        
        if not similar or len(similar) == 0:
            return {
                'analysis': 'insufficient_data',
                'message': 'Not enough historical data for counterfactual analysis',
                'confidence': 0.0,
            }
        
        # Filter for incidents where the counterfactual action was taken
        relevant_cases = []
        for sim in similar:
            pattern = sim['pattern']
            if pattern['best_resolution'] and counterfactual_action.lower() in pattern['best_resolution'].lower():
                relevant_cases.append(pattern)
        
        if not relevant_cases:
            return {
                'analysis': 'no_matching_action',
                'message': f'No historical cases found where "{counterfactual_action}" was used',
                'confidence': 0.0,
                'suggestion': f"Try analyzing: {similar[0]['pattern']['best_resolution']}" if similar else None,
            }
        
        # Analyze outcomes
        actual_resolution_time = self._get_resolution_time(incident)
        
        # Aggregate historical outcomes
        historical_resolution_times = [
            case.get('avg_resolution_time_hours', 0) 
            for case in relevant_cases 
            if case.get('avg_resolution_time_hours')
        ]
        
        if not historical_resolution_times:
            return {
                'analysis': 'incomplete_data',
                'message': 'Historical cases found but resolution times not available',
                'confidence': 0.3,
            }
        
        predicted_resolution_time = sum(historical_resolution_times) / len(historical_resolution_times)
        
        # Adjust for timing difference
        timing_impact_factor = self._calculate_timing_impact(action_time_offset_minutes)
        adjusted_prediction = predicted_resolution_time * timing_impact_factor
        
        # Calculate confidence based on sample size and similarity
        confidence = min(0.95, len(relevant_cases) / 10)  # Max 95% confidence
        avg_similarity = sum(sim['similarity_score'] for sim in similar[:len(relevant_cases)]) / len(relevant_cases)
        confidence *= avg_similarity
        
        # Generate analysis
        return {
            'analysis': 'success',
            'counterfactual_action': counterfactual_action,
            'action_timing': 'earlier' if action_time_offset_minutes < 0 else 'later' if action_time_offset_minutes > 0 else 'same',
            'action_offset_minutes': abs(action_time_offset_minutes),
            'actual_outcome': {
                'resolution_time_hours': actual_resolution_time,
                'action_taken': incident.get('resolution', 'Unknown'),
            },
            'predicted_outcome': {
                'resolution_time_hours': adjusted_prediction,
                'based_on_cases': len(relevant_cases),
            },
            'comparison': {
                'time_saved_hours': actual_resolution_time - adjusted_prediction if actual_resolution_time else None,
                'improvement_percentage': ((actual_resolution_time - adjusted_prediction) / actual_resolution_time * 100) 
                    if actual_resolution_time and actual_resolution_time > 0 else None,
            },
            'confidence': confidence,
            'evidence': {
                'historical_cases': len(relevant_cases),
                'avg_similarity': avg_similarity,
                'case_ids': [case['incidents'][0] if case['incidents'] else 'unknown' for case in relevant_cases[:5]],
            },
            'recommendation': self._generate_recommendation(
                actual_resolution_time,
                adjusted_prediction,
                counterfactual_action,
                action_time_offset_minutes,
                confidence
            ),
        }
    
    def _get_resolution_time(self, incident: Dict) -> float:
        """Calculate actual resolution time in hours"""
        if not incident.get('status') == 'resolved':
            return None
        
        try:
            start = datetime.fromisoformat(incident['@timestamp'].replace('Z', '+00:00'))
            end = datetime.fromisoformat(incident['updated_at'].replace('Z', '+00:00'))
            return (end - start).total_seconds() / 3600
        except:
            return None
    
    def _calculate_timing_impact(self, offset_minutes: int) -> float:
        """
        Calculate impact of timing on resolution effectiveness.
        Earlier action = better outcome (lower factor)
        Later action = worse outcome (higher factor)
        """
        if offset_minutes == 0:
            return 1.0
        
        # Earlier action: reduce resolution time by up to 40%
        if offset_minutes < 0:
            # Asymptotic improvement
            improvement = min(0.4, abs(offset_minutes) / 60 * 0.2)
            return 1.0 - improvement
        
        # Later action: increase resolution time by up to 60%
        else:
            # Asymptotic degradation
            degradation = min(0.6, offset_minutes / 60 * 0.3)
            return 1.0 + degradation
    
    def _generate_recommendation(self, actual: float, predicted: float, action: str, 
                                 offset: int, confidence: float) -> str:
        """Generate human-readable recommendation"""
        if actual is None:
            return "Incident not yet resolved - cannot compare outcomes"
        
        if predicted < actual:
            time_saved = actual - predicted
            percentage = (time_saved / actual * 100) if actual > 0 else 0
            
            timing_text = ""
            if offset < 0:
                timing_text = f" {abs(offset)} minutes earlier"
            elif offset > 0:
                timing_text = f" {offset} minutes later"
            
            return (
                f"✅ Analysis suggests that '{action}'{timing_text} would have likely "
                f"reduced resolution time by {time_saved:.1f} hours ({percentage:.0f}% improvement). "
                f"Confidence: {confidence*100:.0f}%"
            )
        else:
            return (
                f"⚠️ Analysis suggests '{action}' may not have significantly improved the outcome. "
                f"Confidence: {confidence*100:.0f}%"
            )
    
    def batch_analyze(self, incident: Dict, actions_to_test: List[Dict[str, any]]) -> List[Dict]:
        """
        Test multiple counterfactual scenarios at once.
        
        Args:
            incident: The incident to analyze
            actions_to_test: List of {"action": str, "offset_minutes": int}
        
        Returns:
            List of analysis results, sorted by predicted effectiveness
        """
        results = []
        
        for action_config in actions_to_test:
            action = action_config.get('action', '')
            offset = action_config.get('offset_minutes', 0)
            
            result = self.analyze(incident, action, offset)
            result['action_config'] = action_config
            results.append(result)
        
        # Sort by predicted improvement (if available)
        results.sort(
            key=lambda x: x.get('comparison', {}).get('time_saved_hours', 0) or 0,
            reverse=True
        )
        
        return results
    
    def suggest_alternative_actions(self, incident: Dict) -> List[str]:
        """Suggest alternative actions that could have been taken"""
        similar = self.historical_analyzer.find_similar_incidents(incident, top_n=10)
        
        if not similar:
            return []
        
        # Collect all resolutions used in similar cases
        resolutions = set()
        for sim in similar:
            pattern = sim['pattern']
            if pattern.get('best_resolution') and pattern['best_resolution'] != 'Unknown':
                resolutions.add(pattern['best_resolution'])
        
        # Remove the actual action taken
        actual_action = incident.get('resolution', '')
        resolutions.discard(actual_action)
        
        return list(resolutions)
