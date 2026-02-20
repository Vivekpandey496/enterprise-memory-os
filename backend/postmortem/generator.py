"""
Auto-Postmortem Generator - Generates comprehensive postmortems
with historical context and recommendations
"""

from typing import Dict, List
from datetime import datetime


class PostmortemGenerator:
    """Generates intelligent postmortems with historical context"""
    
    def __init__(self, historical_analyzer, causal_analyzer):
        self.historical_analyzer = historical_analyzer
        self.causal_analyzer = causal_analyzer
    
    def generate(self, incident: Dict, similar_incidents: List[Dict] = None) -> str:
        """Generate a comprehensive postmortem"""
        
        if similar_incidents is None:
            similar_incidents = self.historical_analyzer.find_similar_incidents(incident, top_n=3)
        
        sections = []
        
        # Title
        sections.append(self._generate_title(incident))
        
        # Executive Summary
        sections.append(self._generate_summary(incident, similar_incidents))
        
        # Historical Context
        sections.append(self._generate_historical_context(similar_incidents))
        
        # Timeline
        sections.append(self._generate_timeline(incident))
        
        # Root Cause Analysis
        sections.append(self._generate_root_cause(incident, similar_incidents))
        
        # Impact Assessment
        sections.append(self._generate_impact(incident))
        
        # Resolution Steps
        sections.append(self._generate_resolution(incident, similar_incidents))
        
        # What Worked / What Didn't
        sections.append(self._generate_learnings(similar_incidents))
        
        # Prevention Recommendations
        sections.append(self._generate_recommendations(incident, similar_incidents))
        
        # Related Incidents
        sections.append(self._generate_related_incidents(similar_incidents))
        
        return "\n\n".join(sections)
    
    def _generate_title(self, incident: Dict) -> str:
        incident_id = incident.get('incident.id', 'UNKNOWN')
        service = incident.get('service.name', 'Unknown Service')
        return f"# Incident Postmortem: {incident_id}\n## {service} - {incident.get('title', 'Incident')}"
    
    def _generate_summary(self, incident: Dict, similar_incidents: List[Dict]) -> str:
        lines = ["## Executive Summary\n"]
        
        if similar_incidents and len(similar_incidents) > 0:
            pattern = similar_incidents[0]['pattern']
            lines.append(
                f"**🧠 Organizational Memory Match**: This is occurrence #{pattern['frequency']} of "
                f"Pattern #{pattern['id']} ({pattern['signature']})\n"
            )
            lines.append(
                f"**Similarity Score**: {similar_incidents[0]['similarity_score']*100:.0f}%\n"
            )
        
        lines.append(f"**Service**: {incident.get('service.name', 'Unknown')}")
        lines.append(f"**Severity**: {incident.get('severity', 'Unknown')}")
        lines.append(f"**Status**: {incident.get('status', 'Unknown')}")
        
        return "\n".join(lines)
    
    def _generate_historical_context(self, similar_incidents: List[Dict]) -> str:
        if not similar_incidents or len(similar_incidents) == 0:
            return "## Historical Context\n\nNo similar historical incidents found."
        
        lines = ["## Historical Context\n"]
        
        pattern = similar_incidents[0]['pattern']
        lines.append(
            f"This incident matches **Pattern #{pattern['id']}**, which has occurred "
            f"**{pattern['frequency']} times** over the past "
            f"{(pattern['last_occurrence'] - pattern['first_occurrence']).days if pattern['last_occurrence'] and pattern['first_occurrence'] else 'N/A'} days.\n"
        )
        
        lines.append("**Previous Occurrences**:")
        for sim in similar_incidents[:3]:
            pat = sim['pattern']
            lines.append(
                f"- {pat['last_occurrence'].strftime('%Y-%m-%d') if pat['last_occurrence'] else 'Unknown'}: "
                f"{pat['frequency']} incidents affecting {', '.join(pat['services'])}"
            )
        
        return "\n".join(lines)
    
    def _generate_timeline(self, incident: Dict) -> str:
        lines = ["## Timeline\n"]
        
        start_time = incident.get('@timestamp', 'Unknown')
        lines.append(f"- **{start_time}**: Incident detected")
        lines.append(f"- **Error**: {incident.get('error.message', 'No error message')}")
        
        if incident.get('updated_at'):
            lines.append(f"- **{incident['updated_at']}**: Status updated to {incident.get('status')}")
        
        return "\n".join(lines)
    
    def _generate_root_cause(self, incident: Dict, similar_incidents: List[Dict]) -> str:
        lines = ["## Root Cause Analysis\n"]
        
        lines.append(f"**Immediate Cause**: {incident.get('error.message', 'Unknown')}\n")
        
        if similar_incidents and len(similar_incidents) > 0:
            pattern = similar_incidents[0]['pattern']
            lines.append("**Historical Pattern Analysis**:")
            lines.append(
                f"This error pattern has been seen {pattern['frequency']} times. "
                f"Common root causes from historical data:"
            )
            lines.append(f"- Service: {pattern['services'][0] if pattern['services'] else 'Unknown'}")
            lines.append(f"- Typical resolution: {pattern['best_resolution']}")
        
        # Check causal graph
        service = incident.get('service.name')
        if service and service in self.causal_analyzer.graph:
            lines.append("\n**Causal Graph Analysis**:")
            root_causes = self.causal_analyzer.get_root_causes()
            if service in root_causes:
                lines.append(f"- ⚠️ **{service} is identified as a root cause service** (often triggers cascades)")
            else:
                # Find what might have caused this
                predecessors = list(self.causal_analyzer.graph.predecessors(service))
                if predecessors:
                    lines.append(f"- Potential upstream causes: {', '.join(predecessors)}")
        
        return "\n".join(lines)
    
    def _generate_impact(self, incident: Dict) -> str:
        lines = ["## Impact Assessment\n"]
        
        lines.append(f"**Affected Service**: {incident.get('service.name', 'Unknown')}")
        lines.append(f"**Severity**: {incident.get('severity', 'Unknown')}")
        
        # Check for cascade effects
        service = incident.get('service.name')
        if service and service in self.causal_analyzer.graph:
            predictions = self.causal_analyzer.predict_cascade(service)
            if predictions:
                lines.append("\n**Predicted Cascade Effects** (based on historical patterns):")
                for pred in predictions[:3]:
                    lines.append(
                        f"- {pred['service']}: {pred['confidence']*100:.0f}% probability within "
                        f"{pred['estimated_time_minutes']} minutes"
                    )
        
        return "\n".join(lines)
    
    def _generate_resolution(self, incident: Dict, similar_incidents: List[Dict]) -> str:
        lines = ["## Resolution Steps\n"]
        
        if incident.get('resolution'):
            lines.append(f"**Action Taken**: {incident['resolution']}\n")
        
        if similar_incidents and len(similar_incidents) > 0:
            lines.append("**Historical Effectiveness**:")
            for sim in similar_incidents[:2]:
                pattern = sim['pattern']
                lines.append(
                    f"- **{pattern['best_resolution']}**: Worked in {pattern['resolution_success_rate']*100:.0f}% "
                    f"of {pattern['frequency']} historical cases "
                    f"(avg resolution time: {pattern.get('avg_resolution_time_hours', 0):.1f}h)"
                )
        
        return "\n".join(lines)
    
    def _generate_learnings(self, similar_incidents: List[Dict]) -> str:
        lines = ["## What Worked / What Didn't Work\n"]
        
        if not similar_incidents or len(similar_incidents) == 0:
            return "\n".join(lines + ["No historical data available."])
        
        lines.append("**Based on historical analysis**:\n")
        
        pattern = similar_incidents[0]['pattern']
        
        lines.append("✅ **What Worked**:")
        if pattern['best_resolution'] and pattern['best_resolution'] != 'Unknown':
            lines.append(
                f"- {pattern['best_resolution']} "
                f"(Success rate: {pattern['resolution_success_rate']*100:.0f}%)"
            )
        else:
            lines.append("- No clear successful resolution pattern identified")
        
        lines.append("\n❌ **What Should Be Avoided**:")
        lines.append("- Delaying action (historical avg resolution time: "
                    f"{pattern.get('avg_resolution_time_hours', 0):.1f}h, could be faster)")
        
        return "\n".join(lines)
    
    def _generate_recommendations(self, incident: Dict, similar_incidents: List[Dict]) -> str:
        lines = ["## Prevention Recommendations\n"]
        
        lines.append("**To prevent recurrence**:\n")
        
        if similar_incidents and len(similar_incidents) > 0:
            pattern = similar_incidents[0]['pattern']
            
            lines.append(f"1. **Pattern-Based Alert**: Set up monitoring for Pattern #{pattern['id']}")
            lines.append(f"   - This pattern recurs approximately every "
                        f"{(pattern['last_occurrence'] - pattern['first_occurrence']).days / pattern['frequency'] if pattern['frequency'] > 1 and pattern['last_occurrence'] and pattern['first_occurrence'] else 'N/A':.0f} days")
            
            lines.append(f"2. **Proven Resolution**: Document and automate '{pattern['best_resolution']}'")
            lines.append(f"   - This has worked {pattern['frequency'] * pattern['resolution_success_rate']:.0f} times")
            
            lines.append("3. **Predictive Scaling**: Based on historical patterns, consider:")
            lines.append(f"   - Pre-scaling {incident.get('service.name')} during high-risk periods")
        
        # Causal graph recommendations
        service = incident.get('service.name')
        if service and service in self.causal_analyzer.graph:
            predictions = self.causal_analyzer.predict_cascade(service)
            if predictions:
                lines.append("\n4. **Cascade Prevention**: Monitor downstream services:")
                for pred in predictions[:2]:
                    lines.append(f"   - {pred['service']} (historically affected in {pred['historical_count']} cases)")
        
        return "\n".join(lines)
    
    def _generate_related_incidents(self, similar_incidents: List[Dict]) -> str:
        if not similar_incidents or len(similar_incidents) == 0:
            return "## Related Incidents\n\nNone found."
        
        lines = ["## Related Historical Incidents\n"]
        
        for sim in similar_incidents[:5]:
            pattern = sim['pattern']
            lines.append(
                f"- **Pattern #{pattern['id']}** (Similarity: {sim['similarity_score']*100:.0f}%): "
                f"{pattern['frequency']} occurrences, last on {pattern['last_occurrence'].strftime('%Y-%m-%d') if pattern['last_occurrence'] else 'Unknown'}"
            )
            if pattern['incidents']:
                lines.append(f"  - Incident IDs: {', '.join(pattern['incidents'][:3])}")
        
        return "\n".join(lines)
    
    def generate_html(self, postmortem_text: str) -> str:
        """Convert markdown postmortem to HTML"""
        # Simple markdown to HTML conversion
        html = postmortem_text
        html = html.replace('# ', '<h1>').replace('\n##', '</h1>\n<h2>').replace('\n### ', '</h2>\n<h3>')
        html = html.replace('**', '<strong>').replace('*', '<em>')
        html = html.replace('\n- ', '<li>').replace('\n\n', '</p><p>')
        return f"<div class='postmortem'>{html}</div>"
