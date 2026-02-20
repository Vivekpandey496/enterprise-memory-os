'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

interface Incident {
  key: string;
  service: string;
  type: string;
  details: string;
  detected_at: string;
  status: string;
  error_messages: string[];
  agent_response?: string;
  analyzed_at?: string;
  severity?: string;
}

export default function LiveMonitorPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [monitoring, setMonitoring] = useState(false);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({ active_incidents: 0, active_outages: 0 });
  const [resolutionNotes, setResolutionNotes] = useState<{[key: string]: string}>({});

  useEffect(() => {
    // Start monitoring on page load
    startMonitoring();
    
    // Poll for incidents every 5 seconds
    const interval = setInterval(() => {
      loadIncidents();
      loadStats();
    }, 5000);
    
    return () => clearInterval(interval);
  }, []);

  const startMonitoring = async () => {
    try {
      const res = await fetch('http://localhost:5001/api/monitor/start', {
        method: 'POST',
      });
      if (res.ok) {
        const data = await res.json();
        setMonitoring(data.monitoring || data.status === 'started' || data.status === 'already_running');
      }
    } catch (err) {
      console.error('Error starting monitor:', err);
    }
  };

  const loadStats = async () => {
    try {
      const res = await fetch('http://localhost:5001/api/monitor/status');
      if (res.ok) {
        const data = await res.json();
        setStats({
          active_incidents: data.active_incidents || 0,
          active_outages: data.active_outages || 0,
        });
      }
    } catch (err) {
      console.error('Error loading stats:', err);
    }
  };

  const loadIncidents = async () => {
    try {
      const res = await fetch('http://localhost:5001/api/monitor/incidents');
      if (res.ok) {
        const data = await res.json();
        setIncidents(data.incidents || []);
      }
    } catch (err) {
      console.error('Error loading incidents:', err);
    } finally {
      setLoading(false);
    }
  };

  const resolveIncident = async (key: string, resolutionNotes?: string) => {
    try {
      await fetch(`http://localhost:5001/api/monitor/resolve/${key}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          resolution_notes: resolutionNotes || ''
        }),
      });
      loadIncidents();
      loadStats();
    } catch (err) {
      console.error('Error resolving incident:', err);
    }
  };

  const askAIForHelp = async (key: string) => {
    try {
      await fetch(`http://localhost:5001/api/monitor/analyze/${key}`, {
        method: 'POST',
      });
      // Immediately reload to show analyzing status
      loadIncidents();
    } catch (err) {
      console.error('Error calling AI agent:', err);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'analyzing': return { bg: '#fff7ed', border: '#f97316', text: '#ea580c' };
      case 'solution_ready': return { bg: '#f0fdf4', border: '#22c55e', text: '#15803d' };
      case 'awaiting_confirmation': return { bg: '#ecfdf5', border: '#10b981', text: '#059669' };
      case 'resolved': return { bg: '#f8fafc', border: '#cbd5e1', text: '#64748b' };
      case 'agent_failed': return { bg: '#fef2f2', border: '#ef4444', text: '#dc2626' };
      default: return { bg: '#fff7ed', border: '#f97316', text: '#ea580c' };
    }
  };

  const getSeverityBadge = (severity?: string) => {
    const sev = severity || 'HIGH';
    switch (sev) {
      case 'CRITICAL':
        return { bg: '#fef2f2', border: '#ef4444', text: '#dc2626', emoji: '🔥' };
      case 'HIGH':
        return { bg: '#fff7ed', border: '#f97316', text: '#ea580c', emoji: '⚠️' };
      case 'MEDIUM':
        return { bg: '#fef9c3', border: '#eab308', text: '#a16207', emoji: '⚡' };
      default:
        return { bg: '#f0f9ff', border: '#3b82f6', text: '#1e40af', emoji: 'ℹ️' };
    }
  };

  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #f5f7fa 0%, #e8eaf6 100%)', padding: '40px' }}>
      <div style={{ maxWidth: '1400px', margin: '0 auto' }}>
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

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '40px', marginTop: '32px' }}>
          <div>
            <h1 style={{
              fontSize: '44px',
              fontWeight: '800',
              marginBottom: '8px',
              background: 'linear-gradient(135deg, #f5576c 0%, #f093fb 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}>
              🚨 Live Incident Monitor
            </h1>
            <p style={{ fontSize: '18px', color: '#64748b', fontWeight: '500' }}>
              Real-time detection with AI-powered auto-response
            </p>
          </div>
          
          <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
            {/* Stats Cards */}
            <div style={{
              padding: '16px 20px',
              backgroundColor: 'white',
              border: '2px solid #e5e7eb',
              borderRadius: '12px',
              textAlign: 'center',
            }}>
              <div style={{ fontSize: '28px', fontWeight: '800', color: stats.active_outages > 0 ? '#ef4444' : '#22c55e' }}>
                {stats.active_outages}
              </div>
              <div style={{ fontSize: '13px', color: '#64748b', fontWeight: '600' }}>Active Outages</div>
            </div>

            <div style={{
              padding: '16px 20px',
              backgroundColor: 'white',
              border: '2px solid #e5e7eb',
              borderRadius: '12px',
              textAlign: 'center',
            }}>
              <div style={{ fontSize: '28px', fontWeight: '800', color: stats.active_incidents > 0 ? '#f97316' : '#64748b' }}>
                {stats.active_incidents}
              </div>
              <div style={{ fontSize: '13px', color: '#64748b', fontWeight: '600' }}>All Incidents</div>
            </div>

            {/* Monitor Status */}
            <div style={{
              padding: '16px 24px',
              backgroundColor: monitoring ? '#f0fdf4' : '#fef2f2',
              border: `2px solid ${monitoring ? '#22c55e' : '#ef4444'}`,
              borderRadius: '12px',
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
            }}>
              <div style={{
                width: '12px',
                height: '12px',
                borderRadius: '50%',
                backgroundColor: monitoring ? '#22c55e' : '#ef4444',
                animation: monitoring ? 'pulse 2s infinite' : 'none',
              }} />
              <span style={{ fontSize: '16px', fontWeight: '700', color: monitoring ? '#15803d' : '#dc2626' }}>
                {monitoring ? 'Monitoring Active' : 'Monitoring Offline'}
              </span>
            </div>
          </div>
        </div>

        {loading ? (
          <div style={{ textAlign: 'center', padding: '60px', color: '#64748b', backgroundColor: 'white', borderRadius: '20px' }}>
            🔄 Loading incidents...
          </div>
        ) : incidents.length === 0 ? (
          <div style={{
            padding: '60px',
            backgroundColor: 'white',
            borderRadius: '20px',
            border: '2px solid #e5e7eb',
            textAlign: 'center',
          }}>
            <div style={{ fontSize: '64px', marginBottom: '16px' }}>✅</div>
            <div style={{ fontSize: '24px', fontWeight: '700', color: '#1e293b', marginBottom: '8px' }}>
              All Systems Operational
            </div>
            <div style={{ fontSize: '16px', color: '#64748b', marginBottom: '24px' }}>
              No active incidents detected. Monitoring in progress...
            </div>
            <div style={{
              padding: '20px',
              backgroundColor: '#f0f9ff',
              borderRadius: '12px',
              border: '1px solid #bfdbfe',
              marginTop: '24px',
            }}>
              <div style={{ fontSize: '15px', fontWeight: '700', color: '#1e40af', marginBottom: '12px' }}>
                🎬 Want to test the system?
              </div>
              <div style={{ fontSize: '14px', color: '#475569', lineHeight: '1.6' }}>
                Run one of the demo scripts to simulate an outage:
                <br />
                <code style={{ 
                  backgroundColor: '#1e293b', 
                  color: '#22c55e', 
                  padding: '4px 8px', 
                  borderRadius: '4px',
                  fontFamily: 'monospace',
                  fontSize: '13px',
                  marginTop: '8px',
                  display: 'inline-block'
                }}>
                  ./scripts/demo/outage_payment_service.sh
                </code>
              </div>
            </div>
          </div>
        ) : (
          <div style={{ display: 'grid', gap: '24px' }}>
            {incidents.map((incident, idx) => {
              const colors = getStatusColor(incident.status);
              const severity = getSeverityBadge(incident.severity);
              
              return (
                <div key={idx} style={{
                  padding: '32px',
                  backgroundColor: 'white',
                  borderRadius: '20px',
                  border: `2px solid ${colors.border}`,
                  boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
                }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '24px' }}>
                    <div style={{ flex: 1 }}>
                      <div style={{ display: 'flex', gap: '12px', alignItems: 'center', marginBottom: '16px' }}>
                        {/* Status Badge */}
                        <div style={{
                          padding: '8px 16px',
                          backgroundColor: colors.bg,
                          borderRadius: '8px',
                          display: 'inline-block',
                        }}>
                          <span style={{ fontSize: '14px', fontWeight: '700', color: colors.text, textTransform: 'uppercase' }}>
                            {incident.status.replace('_', ' ')}
                          </span>
                        </div>

                        {/* Severity Badge */}
                        <div style={{
                          padding: '8px 16px',
                          backgroundColor: severity.bg,
                          border: `1px solid ${severity.border}`,
                          borderRadius: '8px',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '6px',
                        }}>
                          <span style={{ fontSize: '14px' }}>{severity.emoji}</span>
                          <span style={{ fontSize: '14px', fontWeight: '700', color: severity.text }}>
                            {incident.severity || 'HIGH'}
                          </span>
                        </div>
                      </div>
                      
                      <h2 style={{ fontSize: '28px', fontWeight: '700', color: '#1e293b', marginBottom: '8px' }}>
                        {incident.type === 'SERVICE_OUTAGE' && '🔥 '}
                        {incident.type === 'CASCADE_FAILURE' && '⚡ '}
                        {incident.type.replace('_', ' ')}
                      </h2>
                      <div style={{ fontSize: '16px', color: '#64748b', marginBottom: '16px' }}>
                        <strong>Service:</strong> {incident.service} | <strong>Detected:</strong> {new Date(incident.detected_at).toLocaleString()}
                      </div>
                      <div style={{ fontSize: '15px', color: '#475569' }}>
                        {incident.details}
                      </div>
                    </div>
                    
                    {/* Removed direct Mark Resolved button - always ask for resolution notes */}
                  </div>

                  {incident.error_messages && incident.error_messages.length > 0 && (
                    <div style={{
                      padding: '16px',
                      backgroundColor: '#fef2f2',
                      borderRadius: '12px',
                      marginBottom: '20px',
                      border: '1px solid #fca5a5',
                    }}>
                      <div style={{ fontSize: '14px', fontWeight: '700', color: '#dc2626', marginBottom: '8px' }}>
                        Error Messages:
                      </div>
                      <ul style={{ margin: 0, paddingLeft: '20px' }}>
                        {incident.error_messages.slice(0, 5).map((msg, i) => (
                          <li key={i} style={{ fontSize: '14px', color: '#991b1b', marginBottom: '4px' }}>
                            {msg}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {incident.status === 'active' && (
                    <div style={{
                      padding: '20px',
                      backgroundColor: '#f0f9ff',
                      borderRadius: '12px',
                      marginBottom: '20px',
                      border: '2px solid #3b82f6',
                      textAlign: 'center',
                    }}>
                      <div style={{ fontSize: '16px', color: '#1e40af', marginBottom: '16px', fontWeight: '600' }}>
                        Need help analyzing this incident?
                      </div>
                      <button
                        onClick={() => askAIForHelp(incident.key)}
                        style={{
                          padding: '14px 28px',
                          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                          color: 'white',
                          border: 'none',
                          borderRadius: '12px',
                          fontSize: '16px',
                          fontWeight: '700',
                          cursor: 'pointer',
                          boxShadow: '0 4px 12px rgba(102, 126, 234, 0.3)',
                          transition: 'all 0.2s',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '8px',
                        }}
                        onMouseEnter={(e) => {
                          e.currentTarget.style.transform = 'translateY(-2px)';
                          e.currentTarget.style.boxShadow = '0 6px 20px rgba(102, 126, 234, 0.4)';
                        }}
                        onMouseLeave={(e) => {
                          e.currentTarget.style.transform = 'translateY(0)';
                          e.currentTarget.style.boxShadow = '0 4px 12px rgba(102, 126, 234, 0.3)';
                        }}
                      >
                        <span style={{ fontSize: '20px' }}>🤖</span>
                        Ask AI for Analysis
                      </button>
                      <div style={{ fontSize: '13px', color: '#64748b', marginTop: '12px' }}>
                        AI will analyze historical patterns and suggest solutions
                      </div>
                      <div style={{ textAlign: 'center', marginTop: '16px', paddingTop: '16px', borderTop: '1px solid #e5e7eb' }}>
                        <div style={{ fontSize: '14px', color: '#64748b', marginBottom: '12px' }}>
                          Already fixed it manually?
                        </div>
                        <button
                          onClick={() => {
                            // Change status to solution_ready to show resolution form
                            const updatedIncidents = incidents.map(inc => 
                              inc.key === incident.key ? {...inc, status: 'solution_ready'} : inc
                            );
                            setIncidents(updatedIncidents);
                          }}
                          style={{
                            padding: '10px 20px',
                            background: 'white',
                            color: '#059669',
                            border: '2px solid #059669',
                            borderRadius: '8px',
                            fontSize: '14px',
                            fontWeight: '600',
                            cursor: 'pointer',
                            transition: 'all 0.2s',
                          }}
                          onMouseEnter={(e) => {
                            e.currentTarget.style.background = '#f0fdf4';
                          }}
                          onMouseLeave={(e) => {
                            e.currentTarget.style.background = 'white';
                          }}
                        >
                          ✓ I've Fixed It - Mark as Resolved
                        </button>
                      </div>
                    </div>
                  )}

                  {incident.status === 'analyzing' && !incident.agent_response && (
                    <div style={{
                      padding: '24px',
                      backgroundColor: '#fffbeb',
                      borderRadius: '16px',
                      border: '2px solid #fbbf24',
                    }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                        <div style={{
                          width: '24px',
                          height: '24px',
                          border: '3px solid #fbbf24',
                          borderTop: '3px solid transparent',
                          borderRadius: '50%',
                          animation: 'spin 1s linear infinite',
                        }} />
                        <span style={{ fontSize: '16px', fontWeight: '600', color: '#92400e' }}>
                          🤖 AI Agent is analyzing historical patterns and generating recommendations...
                        </span>
                      </div>
                      <div style={{ textAlign: 'center', marginTop: '16px', paddingTop: '16px', borderTop: '1px solid #fbbf24' }}>
                        <div style={{ fontSize: '14px', color: '#92400e', marginBottom: '12px' }}>
                          Fixed it while AI was thinking?
                        </div>
                        <button
                          onClick={() => {
                            const updatedIncidents = incidents.map(inc => 
                              inc.key === incident.key ? {...inc, status: 'solution_ready'} : inc
                            );
                            setIncidents(updatedIncidents);
                          }}
                          style={{
                            padding: '10px 20px',
                            background: 'white',
                            color: '#059669',
                            border: '2px solid #059669',
                            borderRadius: '8px',
                            fontSize: '14px',
                            fontWeight: '600',
                            cursor: 'pointer',
                            transition: 'all 0.2s',
                          }}
                          onMouseEnter={(e) => {
                            e.currentTarget.style.background = '#f0fdf4';
                          }}
                          onMouseLeave={(e) => {
                            e.currentTarget.style.background = 'white';
                          }}
                        >
                          ✓ Skip AI - I've Fixed It
                        </button>
                      </div>
                    </div>
                  )}

                  {incident.agent_response && (
                    <div style={{
                      padding: '24px',
                      backgroundColor: '#f0fdf4',
                      borderRadius: '16px',
                      border: '2px solid #22c55e',
                    }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
                        <span style={{ fontSize: '24px' }}>🤖</span>
                        <span style={{ fontSize: '18px', fontWeight: '700', color: '#15803d' }}>
                          AI Agent Analysis
                        </span>
                        {incident.analyzed_at && (
                          <span style={{ fontSize: '13px', color: '#16a34a', marginLeft: 'auto' }}>
                            Analyzed: {new Date(incident.analyzed_at).toLocaleTimeString()}
                          </span>
                        )}
                      </div>
                      <div style={{
                        fontSize: '15px',
                        lineHeight: '1.8',
                        color: '#166534',
                        whiteSpace: 'pre-wrap',
                      }}>
                        {incident.agent_response}
                      </div>
                    </div>
                  )}

                  {(incident.status === 'awaiting_confirmation' || incident.status === 'solution_ready') && (
                    <div style={{
                      padding: '24px',
                      backgroundColor: '#ecfdf5',
                      borderRadius: '16px',
                      border: '2px solid #10b981',
                      marginTop: '20px',
                    }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
                        <span style={{ fontSize: '24px' }}>
                          {incident.status === 'awaiting_confirmation' ? '✅' : '📝'}
                        </span>
                        <span style={{ fontSize: '18px', fontWeight: '700', color: '#059669' }}>
                          {incident.status === 'awaiting_confirmation' ? 'Recovery Detected!' : 'Mark as Resolved'}
                        </span>
                      </div>
                      <p style={{ fontSize: '15px', color: '#047857', marginBottom: '16px' }}>
                        {incident.status === 'awaiting_confirmation' 
                          ? 'Error rates have returned to normal. Was this issue resolved?' 
                          : 'Ready to mark this incident as resolved?'}
                      </p>
                      
                      <div style={{ marginBottom: '16px' }}>
                        <label style={{ 
                          display: 'block', 
                          fontSize: '14px', 
                          fontWeight: '600', 
                          color: '#065f46', 
                          marginBottom: '8px' 
                        }}>
                          How did you resolve this? (This helps our AI learn!)
                        </label>
                        <textarea
                          value={resolutionNotes[incident.key] || ''}
                          onChange={(e) => setResolutionNotes({
                            ...resolutionNotes,
                            [incident.key]: e.target.value
                          })}
                          placeholder="e.g., Restarted the service, increased memory limits, cleared cache..."
                          style={{
                            width: '100%',
                            minHeight: '100px',
                            padding: '12px',
                            fontSize: '14px',
                            border: '2px solid #10b981',
                            borderRadius: '8px',
                            fontFamily: 'inherit',
                            resize: 'vertical',
                          }}
                        />
                      </div>
                      
                      <div style={{ display: 'flex', gap: '12px' }}>
                        <button
                          onClick={() => {
                            const notes = resolutionNotes[incident.key] || '';
                            if (!notes.trim()) {
                              alert('Please describe how you resolved this issue. This helps train the AI!');
                              return;
                            }
                            resolveIncident(incident.key, notes);
                          }}
                          style={{
                            padding: '12px 24px',
                            background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                            color: 'white',
                            border: 'none',
                            borderRadius: '10px',
                            fontSize: '15px',
                            fontWeight: '700',
                            cursor: 'pointer',
                            boxShadow: '0 4px 12px rgba(16, 185, 129, 0.3)',
                            transition: 'all 0.2s',
                          }}
                          onMouseEnter={(e) => {
                            e.currentTarget.style.transform = 'translateY(-2px)';
                            e.currentTarget.style.boxShadow = '0 6px 20px rgba(16, 185, 129, 0.4)';
                          }}
                          onMouseLeave={(e) => {
                            e.currentTarget.style.transform = 'translateY(0)';
                            e.currentTarget.style.boxShadow = '0 4px 12px rgba(16, 185, 129, 0.3)';
                          }}
                        >
                          ✓ Confirm Resolution & Save Notes
                        </button>
                        
                        <button
                          onClick={() => {
                            const defaultNote = incident.status === 'awaiting_confirmation' 
                              ? 'Auto-resolved by system normalization' 
                              : 'Resolved without providing details';
                            resolveIncident(incident.key, defaultNote);
                          }}
                          style={{
                            padding: '12px 24px',
                            background: '#f3f4f6',
                            color: '#6b7280',
                            border: '2px solid #d1d5db',
                            borderRadius: '10px',
                            fontSize: '15px',
                            fontWeight: '600',
                            cursor: 'pointer',
                            transition: 'all 0.2s',
                          }}
                          onMouseEnter={(e) => {
                            e.currentTarget.style.background = '#e5e7eb';
                          }}
                          onMouseLeave={(e) => {
                            e.currentTarget.style.background = '#f3f4f6';
                          }}
                        >
                          Skip Notes & Mark Resolved
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}

        <style jsx>{`
          @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
          }
          @keyframes spin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
          }
        `}</style>
      </div>
    </div>
  );
}

