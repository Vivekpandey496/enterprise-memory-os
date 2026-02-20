'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

interface DetailedIncident {
  incident_id: string;
  title: string;
  timestamp: string;
  resolution: string | null;
  status: string;
  error_message: string;
}

interface ResolutionAttempt {
  total: number;
  successful: number;
}

interface Pattern {
  id: number;
  frequency: number;
  last_occurrence: string;
  services: string[];
  severity: string;
  best_resolution: string;
  resolution_success_rate: number;
  detailed_incidents?: DetailedIncident[];
  resolution_attempts?: Record<string, ResolutionAttempt>;
}

export default function PatternsPage() {
  const [patterns, setPatterns] = useState<Pattern[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [expandedPattern, setExpandedPattern] = useState<number | null>(null);

  useEffect(() => {
    loadPatterns();
  }, []);

  const loadPatterns = async () => {
    try {
      const res = await fetch('http://localhost:5001/api/memory/patterns?limit=20');
      if (res.ok) {
        const data = await res.json();
        setPatterns(data.patterns || []);
      }
    } catch (err) {
      console.error('Error loading patterns:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      // Call refresh endpoint to reload data from Elasticsearch
      const refreshRes = await fetch('http://localhost:5001/api/refresh', {
        method: 'POST',
      });
      
      if (refreshRes.ok) {
        console.log('Data refreshed from Elasticsearch');
        // Reload patterns
        await loadPatterns();
      }
    } catch (err) {
      console.error('Error refreshing data:', err);
    } finally {
      setRefreshing(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #f5f7fa 0%, #e8eaf6 100%)', color: '#1a1a1a', padding: '40px' }}>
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

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '40px' }}>
          <div>
            <h1 style={{
              fontSize: '44px',
              fontWeight: '800',
              marginBottom: '16px',
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              letterSpacing: '-1px',
            }}>
              📚 Historical Incident Patterns
            </h1>
            <p style={{ fontSize: '18px', color: '#64748b', fontWeight: '500' }}>
              Recurring patterns detected from {patterns.length} unique signatures
            </p>
          </div>
          
          {/* Refresh Button */}
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            style={{
              padding: '14px 28px',
              backgroundColor: refreshing ? '#e5e7eb' : 'white',
              background: refreshing ? '#e5e7eb' : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              color: refreshing ? '#94a3b8' : 'white',
              border: 'none',
              borderRadius: '16px',
              fontSize: '16px',
              fontWeight: '700',
              cursor: refreshing ? 'not-allowed' : 'pointer',
              boxShadow: refreshing ? 'none' : '0 4px 12px rgba(102, 126, 234, 0.3)',
              transition: 'all 0.2s',
              whiteSpace: 'nowrap',
            }}
            onMouseEnter={(e) => {
              if (!refreshing) {
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 6px 20px rgba(102, 126, 234, 0.4)';
              }
            }}
            onMouseLeave={(e) => {
              if (!refreshing) {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(102, 126, 234, 0.3)';
              }
            }}
          >
            {refreshing ? '🔄 Refreshing...' : '🔄 Refresh Data'}
          </button>
        </div>

        {loading && (
          <div style={{
            textAlign: 'center',
            padding: '80px',
            backgroundColor: 'white',
            borderRadius: '20px',
            border: '2px solid #e5e7eb',
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
          }}>
            <div style={{ fontSize: '64px', marginBottom: '20px', animation: 'pulse 2s infinite' }}>🔄</div>
            <p style={{ fontSize: '18px', color: '#64748b', fontWeight: '500' }}>
              Analyzing organizational memory...
            </p>
          </div>
        )}

        {!loading && patterns.length === 0 && (
          <div style={{
            textAlign: 'center',
            padding: '80px',
            backgroundColor: 'white',
            borderRadius: '20px',
            border: '2px solid #e5e7eb',
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
          }}>
            <div style={{ fontSize: '64px', marginBottom: '20px' }}>📭</div>
            <p style={{ fontSize: '18px', color: '#64748b', fontWeight: '500' }}>
              No patterns detected yet
            </p>
          </div>
        )}

        <div style={{ display: 'grid', gap: '20px' }}>
          {patterns.map((pattern) => {
            const isExpanded = expandedPattern === pattern.id;
            
            return (
            <div
              key={pattern.id}
              onClick={() => setExpandedPattern(isExpanded ? null : pattern.id)}
              style={{
                padding: '28px',
                backgroundColor: 'white',
                border: `2px solid ${isExpanded ? '#667eea' : '#e5e7eb'}`,
                borderRadius: '20px',
                transition: 'all 0.3s',
                cursor: 'pointer',
                boxShadow: isExpanded ? '0 12px 32px rgba(102, 126, 234, 0.25)' : '0 4px 12px rgba(0, 0, 0, 0.05)',
              }}
              onMouseEnter={(e) => {
                if (!isExpanded) {
                  e.currentTarget.style.borderColor = pattern.severity === 'CRITICAL' ? '#ef4444' : '#667eea';
                  e.currentTarget.style.boxShadow = `0 8px 24px ${pattern.severity === 'CRITICAL' ? 'rgba(239, 68, 68, 0.2)' : 'rgba(102, 126, 234, 0.2)'}`;
                  e.currentTarget.style.transform = 'translateY(-4px)';
                }
              }}
              onMouseLeave={(e) => {
                if (!isExpanded) {
                  e.currentTarget.style.borderColor = '#e5e7eb';
                  e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.05)';
                  e.currentTarget.style.transform = 'translateY(0)';
                }
              }}
            >
              {/* Header Section - Always Visible */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '20px', flexWrap: 'wrap' }}>
                    <div style={{
                      padding: '8px 20px',
                      backgroundColor: '#667eea',
                      borderRadius: '12px',
                      fontSize: '16px',
                      fontWeight: '700',
                      color: 'white',
                    }}>
                      Pattern #{pattern.id}
                    </div>
                    <div style={{
                      padding: '8px 20px',
                      backgroundColor: pattern.severity === 'CRITICAL' ? '#fef2f2' : '#f0fdf4',
                      border: `2px solid ${pattern.severity === 'CRITICAL' ? '#ef4444' : '#22c55e'}`,
                      borderRadius: '12px',
                      fontSize: '14px',
                      fontWeight: '700',
                      color: pattern.severity === 'CRITICAL' ? '#dc2626' : '#15803d',
                    }}>
                      {pattern.severity}
                    </div>
                    <div style={{
                      padding: '8px 20px',
                      backgroundColor: '#f0f9ff',
                      border: '2px solid #0ea5e9',
                      borderRadius: '12px',
                      fontSize: '14px',
                      fontWeight: '700',
                      color: '#0369a1',
                    }}>
                      🔁 {pattern.frequency}× occurrences
                    </div>
                  </div>

                  <div style={{ marginBottom: '16px' }}>
                    <strong style={{ color: '#1e293b', fontSize: '15px' }}>Affected Services:</strong>
                    <div style={{ marginTop: '12px', display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                      {pattern.services.map((service, idx) => (
                        <span
                          key={idx}
                          style={{
                            padding: '6px 14px',
                            backgroundColor: '#f1f5f9',
                            border: '1px solid #cbd5e1',
                            borderRadius: '8px',
                            fontSize: '13px',
                            fontWeight: '600',
                            color: '#475569',
                          }}
                        >
                          {service}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div style={{ fontSize: '14px', color: '#475569', marginBottom: '12px', fontWeight: '500' }}>
                    <strong style={{ color: '#1e293b' }}>Best Resolution:</strong> {pattern.best_resolution}
                  </div>

                  <div style={{ fontSize: '14px', color: '#64748b', fontWeight: '500' }}>
                    📅 Last seen: {new Date(pattern.last_occurrence).toLocaleString()}
                  </div>
                  
                  {/* Click to expand hint */}
                  <div style={{ 
                    marginTop: '16px', 
                    fontSize: '13px', 
                    color: '#667eea', 
                    fontWeight: '600',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px'
                  }}>
                    {isExpanded ? '▼ Click to collapse' : '▶ Click to see all occurrences & resolutions'}
                  </div>
                </div>

                <div style={{
                  width: '110px',
                  height: '110px',
                  borderRadius: '50%',
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexDirection: 'column',
                  marginLeft: '28px',
                  boxShadow: '0 8px 16px rgba(102, 126, 234, 0.3)',
                }}>
                  <div style={{ fontSize: '40px', fontWeight: '800', color: 'white' }}>
                    {pattern.frequency}
                  </div>
                  <div style={{ fontSize: '12px', color: 'rgba(255,255,255,0.8)', fontWeight: '600', marginTop: '4px' }}>times</div>
                </div>
              </div>

              {/* Expanded Details Section */}
              {isExpanded && pattern.detailed_incidents && (
                <div style={{ marginTop: '32px', paddingTop: '32px', borderTop: '2px solid #e5e7eb' }}>
                  {/* Timeline Section */}
                  <div style={{ marginBottom: '32px' }}>
                    <h3 style={{ 
                      fontSize: '20px', 
                      fontWeight: '700', 
                      marginBottom: '20px', 
                      color: '#1e293b',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px'
                    }}>
                      📅 Occurrence Timeline ({pattern.detailed_incidents.length} incidents)
                    </h3>
                    
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                      {pattern.detailed_incidents.map((inc, idx) => (
                        <div key={idx} style={{
                          padding: '16px 20px',
                          backgroundColor: '#f8f9fa',
                          borderRadius: '12px',
                          border: '1px solid #e5e7eb',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                        }}>
                          <div style={{ flex: 1 }}>
                            <div style={{ fontWeight: '600', color: '#1e293b', marginBottom: '6px' }}>
                              {inc.incident_id} - {inc.title}
                            </div>
                            <div style={{ fontSize: '13px', color: '#64748b' }}>
                              🕒 {new Date(inc.timestamp).toLocaleString()}
                            </div>
                            <div style={{ fontSize: '13px', color: '#475569', marginTop: '4px' }}>
                              Error: "{inc.error_message}"
                            </div>
                          </div>
                          <div style={{
                            padding: '6px 16px',
                            backgroundColor: inc.status === 'resolved' ? '#f0fdf4' : '#fff7ed',
                            border: `1px solid ${inc.status === 'resolved' ? '#22c55e' : '#f59e0b'}`,
                            borderRadius: '8px',
                            fontSize: '13px',
                            fontWeight: '600',
                            color: inc.status === 'resolved' ? '#15803d' : '#d97706',
                            minWidth: '120px',
                            textAlign: 'center',
                          }}>
                            {inc.resolution || 'Unresolved'}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Resolution Effectiveness Section */}
                  {pattern.resolution_attempts && Object.keys(pattern.resolution_attempts).length > 0 && (
                    <div style={{ marginBottom: '32px' }}>
                      <h3 style={{ 
                        fontSize: '20px', 
                        fontWeight: '700', 
                        marginBottom: '20px', 
                        color: '#1e293b',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px'
                      }}>
                        🔧 Resolutions Attempted & Success Rate
                      </h3>
                      
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                        {Object.entries(pattern.resolution_attempts)
                          .sort((a, b) => {
                            const rateA = a[1].successful / a[1].total;
                            const rateB = b[1].successful / b[1].total;
                            return rateB - rateA;
                          })
                          .map(([resolution, stats]) => {
                            const successRate = (stats.successful / stats.total) * 100;
                            const isSuccessful = successRate === 100;
                            const isPartial = successRate > 0 && successRate < 100;
                            
                            return (
                              <div key={resolution} style={{
                                padding: '20px',
                                backgroundColor: isSuccessful ? '#f0fdf4' : isPartial ? '#fffbeb' : '#fef2f2',
                                borderRadius: '12px',
                                border: `2px solid ${isSuccessful ? '#22c55e' : isPartial ? '#f59e0b' : '#ef4444'}`,
                              }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                                  <div style={{ fontSize: '16px', fontWeight: '700', color: '#1e293b' }}>
                                    {isSuccessful ? '✅' : isPartial ? '⚠️' : '❌'} {resolution}
                                  </div>
                                  <div style={{
                                    fontSize: '24px',
                                    fontWeight: '800',
                                    color: isSuccessful ? '#15803d' : isPartial ? '#d97706' : '#dc2626'
                                  }}>
                                    {successRate.toFixed(0)}%
                                  </div>
                                </div>
                                
                                <div style={{ fontSize: '14px', color: '#475569', fontWeight: '500' }}>
                                  Used {stats.total} time{stats.total > 1 ? 's' : ''}, succeeded {stats.successful} time{stats.successful !== 1 ? 's' : ''}
                                </div>
                                
                                {/* Success bar */}
                                <div style={{
                                  marginTop: '12px',
                                  height: '8px',
                                  backgroundColor: '#e5e7eb',
                                  borderRadius: '4px',
                                  overflow: 'hidden'
                                }}>
                                  <div style={{
                                    width: `${successRate}%`,
                                    height: '100%',
                                    backgroundColor: isSuccessful ? '#22c55e' : isPartial ? '#f59e0b' : '#ef4444',
                                    transition: 'width 0.3s'
                                  }}></div>
                                </div>
                              </div>
                            );
                          })}
                      </div>
                    </div>
                  )}

                  {/* Learning Insight */}
                  <div style={{
                    padding: '20px 24px',
                    backgroundColor: '#f0f9ff',
                    borderRadius: '12px',
                    border: '2px solid #0ea5e9',
                  }}>
                    <div style={{ fontSize: '16px', fontWeight: '700', color: '#1e293b', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                      💡 Organizational Learning
                    </div>
                    <div style={{ fontSize: '14px', color: '#475569', lineHeight: '1.6' }}>
                      After analyzing {pattern.frequency} occurrences of this pattern, the system has learned that 
                      <strong style={{ color: '#0369a1' }}> "{pattern.best_resolution}"</strong> is the most effective resolution 
                      with a <strong style={{ color: '#0369a1' }}>{(pattern.resolution_success_rate * 100).toFixed(0)}% success rate</strong>.
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
          )}
        </div>
      </div>
    </div>
  );
}

