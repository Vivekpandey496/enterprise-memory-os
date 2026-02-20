'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

const ORGANIZATIONAL_MEMORY_AGENT_ID = 'organizational.memory.agent';

interface Incident {
  'incident.id': string;
  'service.name': string;
  severity: string;
  title: string;
  'error.message': string;
  '@timestamp': string;
  status?: string;
  resolution?: string;
}

export default function PostmortemPage() {
  const [loading, setLoading] = useState(false);
  const [loadingIncidents, setLoadingIncidents] = useState(true);
  const [postmortem, setPostmortem] = useState<string | null>(null);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null);

  useEffect(() => {
    loadIncidents();
  }, []);

  const loadIncidents = async () => {
    setLoadingIncidents(true);
    try {
      const res = await fetch('http://localhost:5001/api/memory/patterns?limit=10');
      if (res.ok) {
        const data = await res.json();
        // Convert patterns to incident format for selection
        if (data.patterns && data.patterns.length > 0) {
          const incidentList = data.patterns.flatMap((pattern: any) => 
            pattern.detailed_incidents?.slice(0, 3).map((inc: any) => ({
              'incident.id': inc.incident_id,
              'service.name': pattern.services?.[0] || 'unknown',
              severity: pattern.severity,
              title: inc.title,
              'error.message': inc.error_message || pattern.error_message,
              '@timestamp': inc.timestamp,
              status: inc.status,
              resolution: inc.resolution,
            })) || []
          );
          setIncidents(incidentList.slice(0, 15));
          if (incidentList.length > 0) {
            setSelectedIncident(incidentList[0]);
          }
        }
      }
    } catch (err) {
      console.error('Error loading incidents:', err);
    } finally {
      setLoadingIncidents(false);
    }
  };

  const generatePostmortem = async () => {
    if (!selectedIncident) {
      alert('Please select an incident');
      return;
    }

    setLoading(true);
    setPostmortem(null);
    
    try {
      const question = `Generate a comprehensive incident postmortem for ${selectedIncident['incident.id']}:
      
**Incident Details:**
- Service: ${selectedIncident['service.name']}
- Severity: ${selectedIncident.severity}
- Title: ${selectedIncident.title}
- Error: ${selectedIncident['error.message']}
- Time: ${new Date(selectedIncident['@timestamp']).toLocaleString()}

Please provide:
1. **Executive Summary** - Brief overview of the incident
2. **Timeline** - When it started and key events
3. **Root Cause Analysis** - What caused this incident based on historical patterns
4. **Impact Assessment** - Services affected and business impact
5. **Similar Historical Incidents** - Find similar past incidents from our history
6. **Resolution Applied** - What fixed it (${selectedIncident.resolution || 'check historical data'})
7. **Why It Worked** - Analysis of resolution effectiveness from patterns
8. **Preventive Measures** - Specific recommendations to prevent recurrence
9. **Monitoring Improvements** - What alerts/monitors should be added
10. **Key Learnings** - What the organization learned

Use all available historical data, patterns, and incident similarity tools to make this comprehensive and data-driven.`;
      
      const res = await fetch('/api/agents/converse', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          agent_id: ORGANIZATIONAL_MEMORY_AGENT_ID,
          input: question,
        }),
      });

      if (res.ok) {
        const data = await res.json();
        const message = data?.response?.message || data?.output?.text || 'No response from agent';
        setPostmortem(message);
      } else {
        setPostmortem(`Error: Unable to generate postmortem (${res.status})`);
      }
    } catch (err) {
      console.error('Error:', err);
      setPostmortem('Error: ' + (err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #f5f7fa 0%, #e8eaf6 100%)', color: '#1a1a1a', padding: '40px' }}>
      <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
        <Link href="/" style={{
          color: '#667eea',
          textDecoration: 'none',
          marginBottom: '32px',
          display: 'inline-flex',
          alignItems: 'center',
          gap: '8px',
          fontWeight: '600',
          fontSize: '16px',
          padding: '10px 20px',
          backgroundColor: 'white',
          borderRadius: '12px',
          border: '2px solid #e5e7eb',
          transition: 'all 0.2s',
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.borderColor = '#667eea';
          e.currentTarget.style.boxShadow = '0 4px 12px rgba(102, 126, 234, 0.15)';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.borderColor = '#e5e7eb';
          e.currentTarget.style.boxShadow = 'none';
        }}>
          ← Back to Dashboard
        </Link>

        <h1 style={{
          fontSize: '44px',
          fontWeight: '800',
          marginBottom: '16px',
          background: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          letterSpacing: '-1px',
        }}>
          📝 AI-Generated Postmortems
        </h1>
        <p style={{ fontSize: '18px', color: '#64748b', marginBottom: '40px', fontWeight: '500' }}>
          AI-powered incident analysis with RCA, patterns, and recommendations from historical data
        </p>

        <div style={{
          padding: '36px',
          backgroundColor: 'white',
          border: '2px solid #e5e7eb',
          borderRadius: '20px',
          marginBottom: '28px',
          boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
        }}>
          <h3 style={{
            fontSize: '24px',
            marginBottom: '28px',
            fontWeight: '700',
            color: '#1e293b',
          }}>Generate Postmortem</h3>

          {loadingIncidents ? (
            <div style={{
              padding: '20px',
              textAlign: 'center',
              color: '#64748b',
              fontSize: '15px',
            }}>
              🔄 Loading recent incidents...
            </div>
          ) : incidents.length === 0 ? (
            <div style={{
              padding: '20px',
              textAlign: 'center',
              color: '#dc2626',
              fontSize: '15px',
              backgroundColor: '#fef2f2',
              borderRadius: '12px',
              border: '2px solid #fca5a5',
            }}>
              ⚠️ No incidents found. Please ensure data is loaded in Elasticsearch.
            </div>
          ) : (
            <>
              <div style={{ marginBottom: '24px' }}>
                <label style={{
                  display: 'block',
                  marginBottom: '12px',
                  color: '#475569',
                  fontWeight: '600',
                  fontSize: '15px',
                }}>
                  Select Incident ({incidents.length} available)
                </label>
                <select
                  value={selectedIncident?.['incident.id'] || ''}
                  onChange={(e) => {
                    const incident = incidents.find(inc => inc['incident.id'] === e.target.value);
                    if (incident) setSelectedIncident(incident);
                  }}
                  style={{
                    width: '100%',
                    padding: '14px 16px',
                    backgroundColor: '#f8f9fa',
                    border: '2px solid #e5e7eb',
                    borderRadius: '12px',
                    color: '#1e293b',
                    fontSize: '16px',
                    fontWeight: '500',
                    cursor: 'pointer',
                  }}
                >
                  {incidents.map((inc, idx) => (
                    <option key={idx} value={inc['incident.id']}>
                      {inc['incident.id']} - {inc['service.name']} - {inc.title}
                    </option>
                  ))}
                </select>
              </div>

              {selectedIncident && (
                <div style={{
                  padding: '20px',
                  backgroundColor: '#f8fafc',
                  borderRadius: '12px',
                  marginBottom: '24px',
                  border: '1px solid #e5e7eb',
                }}>
                  <h4 style={{ fontSize: '16px', fontWeight: '700', color: '#1e293b', marginBottom: '12px' }}>
                    📋 Selected Incident Details
                  </h4>
                  <div style={{ display: 'grid', gap: '8px', fontSize: '14px', color: '#475569' }}>
                    <div><strong>ID:</strong> {selectedIncident['incident.id']}</div>
                    <div><strong>Service:</strong> {selectedIncident['service.name']}</div>
                    <div><strong>Severity:</strong> <span style={{
                      padding: '4px 12px',
                      borderRadius: '6px',
                      backgroundColor: selectedIncident.severity === 'CRITICAL' ? '#fef2f2' : '#fff7ed',
                      color: selectedIncident.severity === 'CRITICAL' ? '#dc2626' : '#ea580c',
                      fontWeight: '600',
                    }}>{selectedIncident.severity}</span></div>
                    <div><strong>Title:</strong> {selectedIncident.title}</div>
                    <div><strong>Error:</strong> {selectedIncident['error.message']}</div>
                    <div><strong>Time:</strong> {new Date(selectedIncident['@timestamp']).toLocaleString()}</div>
                    {selectedIncident.status && <div><strong>Status:</strong> {selectedIncident.status}</div>}
                    {selectedIncident.resolution && <div><strong>Resolution:</strong> {selectedIncident.resolution}</div>}
                  </div>
                </div>
              )}

              <button
                onClick={generatePostmortem}
                disabled={loading || !selectedIncident}
                style={{
                  padding: '14px 36px',
                  background: loading ? '#e5e7eb' : 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
                  color: loading ? '#94a3b8' : 'white',
                  border: 'none',
                  borderRadius: '12px',
                  fontSize: '16px',
                  fontWeight: '700',
                  cursor: loading ? 'not-allowed' : 'pointer',
                  boxShadow: loading ? 'none' : '0 4px 12px rgba(67, 233, 123, 0.3)',
                  transition: 'all 0.3s',
                  opacity: loading ? 0.6 : 1,
                }}
                onMouseEnter={(e) => {
                  if (!loading) {
                    e.currentTarget.style.transform = 'translateY(-2px)';
                    e.currentTarget.style.boxShadow = '0 6px 20px rgba(67, 233, 123, 0.4)';
                  }
                }}
                onMouseLeave={(e) => {
                  if (!loading) {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = '0 4px 12px rgba(67, 233, 123, 0.3)';
                  }
                }}
              >
                {loading ? '🔄 Generating AI Postmortem...' : '✨ Generate AI Postmortem'}
              </button>
            </>
          )}
        </div>

        {postmortem && (
          <div style={{
            padding: '36px',
            backgroundColor: 'white',
            border: '2px solid #43e97b',
            borderRadius: '20px',
            boxShadow: '0 8px 24px rgba(67, 233, 123, 0.15)',
          }}>
            <h3 style={{
              fontSize: '28px',
              marginBottom: '20px',
              fontWeight: '800',
              background: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}>
              📊 Incident Postmortem Report
            </h3>
            <div style={{
              fontSize: '16px',
              lineHeight: '1.8',
              color: '#475569',
              whiteSpace: 'pre-wrap',
              fontFamily: 'system-ui, -apple-system, sans-serif',
            }}>
              {postmortem}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
