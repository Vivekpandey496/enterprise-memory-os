'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

interface GraphNode {
  id: string;
  label: string;
  impact_score: number;
  is_root_cause: boolean;
  out_degree: number;
  in_degree: number;
}

interface GraphEdge {
  source: string;
  target: string;
  weight: number;
  count: number;
}

interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
  stats: any;
}

export default function CausalGraphPage() {
  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [selectedService, setSelectedService] = useState<string>('');
  const [predictions, setPredictions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadGraph();
  }, []);

  const loadGraph = async () => {
    try {
      const res = await fetch('http://localhost:5001/api/causal/graph');
      if (res.ok) {
        const data = await res.json();
        setGraphData(data);
        
        // Auto-select first root cause
        if (data.stats.root_causes && data.stats.root_causes.length > 0) {
          const firstRootCause = data.stats.root_causes[0];
          setSelectedService(firstRootCause.service || firstRootCause);
        }
      }
    } catch (err) {
      console.error('Error loading graph:', err);
    } finally {
      setLoading(false);
    }
  };

  const predictCascade = async (service: string) => {
    try {
      const res = await fetch('http://localhost:5001/api/causal/predict-cascade', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ service }),
      });
      
      if (res.ok) {
        const data = await res.json();
        setPredictions(data.predictions || []);
      }
    } catch (err) {
      console.error('Error predicting cascade:', err);
    }
  };

  useEffect(() => {
    if (selectedService) {
      predictCascade(selectedService);
    }
  }, [selectedService]);

  if (loading) {
    return (
      <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #f5f7fa 0%, #e8eaf6 100%)', padding: '40px' }}>
        <div style={{
          textAlign: 'center',
          marginTop: '100px',
          padding: '80px',
          backgroundColor: 'white',
          borderRadius: '20px',
          border: '2px solid #e5e7eb',
          boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
        }}>
          <div style={{ fontSize: '64px', marginBottom: '20px', animation: 'pulse 2s infinite' }}>🔄</div>
          <div style={{ fontSize: '20px', color: '#64748b', fontWeight: '600' }}>Building causal graph...</div>
        </div>
      </div>
    );
  }

  const rootCauses = graphData?.stats.root_causes || [];
  const mostImpactful = graphData?.stats.most_impactful || [];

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
          borderRadius: '20px',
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
          background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          letterSpacing: '-1px',
        }}>
          🔗 Causal Relationship Graph
        </h1>
        <p style={{ fontSize: '18px', color: '#64748b', marginBottom: '40px', fontWeight: '500' }}>
          Understanding what causes what in your infrastructure
        </p>

        {/* Stats */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: '16px',
          marginBottom: '32px',
        }}>
          <div style={{
            padding: '20px',
            backgroundColor: 'white',
            border: '2px solid #e5e7eb',
            borderRadius: '20px',
          }}>
            <div style={{ fontSize: '28px', fontWeight: '700', color: '#f093fb', marginBottom: '4px' }}>
              {graphData?.stats.total_services || 0}
            </div>
            <div style={{ fontSize: '14px', color: '#64748b' }}>Services Analyzed</div>
          </div>

          <div style={{
            padding: '20px',
            backgroundColor: 'white',
            border: '2px solid #e5e7eb',
            borderRadius: '20px',
          }}>
            <div style={{ fontSize: '28px', fontWeight: '700', color: '#f093fb', marginBottom: '4px' }}>
              {graphData?.stats.total_relationships || 0}
            </div>
            <div style={{ fontSize: '14px', color: '#64748b' }}>Causal Relationships</div>
          </div>

          <div style={{
            padding: '20px',
            backgroundColor: 'white',
            border: '2px solid #e5e7eb',
            borderRadius: '20px',
          }}>
            <div style={{ fontSize: '28px', fontWeight: '700', color: '#ef4444', marginBottom: '4px' }}>
              {rootCauses.length}
            </div>
            <div style={{ fontSize: '14px', color: '#64748b' }}>Root Cause Services</div>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
          {/* Root Causes */}
          <div style={{
            backgroundColor: 'white',
            border: '2px solid #e5e7eb',
            borderRadius: '20px',
            padding: '24px',
          }}>
            <h2 style={{ fontSize: '20px', fontWeight: '700', marginBottom: '16px' }}>
              🎯 Root Cause Services
            </h2>
            <p style={{ fontSize: '14px', color: '#64748b', marginBottom: '16px' }}>
              Services that often trigger cascade failures
            </p>

            {rootCauses.length === 0 && (
              <div style={{ color: '#64748b', textAlign: 'center', padding: '20px' }}>
                No root causes identified yet
              </div>
            )}

            {rootCauses.map((item: any, idx: number) => {
              const serviceName = item.service || item;
              const incidentCount = item.incident_count || 0;
              const impactScore = item.impact_score || 0;
              
              return (
              <div
                key={idx}
                onClick={() => setSelectedService(serviceName)}
                style={{
                  padding: '12px 16px',
                  backgroundColor: selectedService === serviceName ? '#f0f9ff' : '#f8f9fa',
                  border: `2px solid ${selectedService === serviceName ? '#0ea5e9' : '#e5e7eb'}`,
                  borderRadius: '8px',
                  marginBottom: '8px',
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                }}
                onMouseEnter={(e) => {
                  if (selectedService !== serviceName) {
                    e.currentTarget.style.borderColor = '#0ea5e9';
                  }
                }}
                onMouseLeave={(e) => {
                  if (selectedService !== serviceName) {
                    e.currentTarget.style.borderColor = '#e5e7eb';
                  }
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div style={{ fontWeight: '600', color: '#1e293b' }}>⚠️ {serviceName}</div>
                  <div style={{ fontSize: '12px', color: '#64748b', fontWeight: '600' }}>
                    {incidentCount} incidents ({(impactScore * 100).toFixed(0)}% impact)
                  </div>
                </div>
              </div>
            )}
            )}
          </div>

          {/* Most Impactful */}
          <div style={{
            backgroundColor: 'white',
            border: '2px solid #e5e7eb',
            borderRadius: '20px',
            padding: '24px',
          }}>
            <h2 style={{ fontSize: '20px', fontWeight: '700', marginBottom: '16px' }}>
              💥 Most Impactful Services
            </h2>
            <p style={{ fontSize: '14px', color: '#64748b', marginBottom: '16px' }}>
              Services with highest PageRank score
            </p>

            {mostImpactful.map((item: [string, number], idx: number) => (
              <div
                key={idx}
                style={{
                  padding: '12px 16px',
                  backgroundColor: '#f8f9fa',
                  border: '2px solid #e5e7eb',
                  borderRadius: '8px',
                  marginBottom: '8px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                }}
              >
                <span style={{ fontWeight: '600' }}>{item[0]}</span>
                <span style={{ color: '#f093fb', fontWeight: '700' }}>
                  {(item[1] * 100).toFixed(1)}%
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Cascade Predictions */}
        {selectedService && predictions.length > 0 && (
          <div style={{
            marginTop: '24px',
            backgroundColor: 'white',
            border: '2px solid #f093fb',
            borderRadius: '20px',
            padding: '28px',
            boxShadow: '0 4px 12px rgba(240, 147, 251, 0.15)',
          }}>
            <h2 style={{ fontSize: '24px', fontWeight: '700', marginBottom: '12px', color: '#1e293b' }}>
              🔮 Cascade Prediction: {selectedService}
            </h2>
            <p style={{ fontSize: '15px', color: '#64748b', marginBottom: '24px', fontWeight: '500' }}>
              If {selectedService} fails, these services will likely fail next:
            </p>

            {predictions.map((pred, idx) => (
              <div
                key={idx}
                style={{
                  padding: '20px',
                  backgroundColor: '#faf5ff',
                  border: '2px solid #e9d5ff',
                  borderRadius: '12px',
                  marginBottom: '16px',
                  transition: 'all 0.2s',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.borderColor = '#f093fb';
                  e.currentTarget.style.boxShadow = '0 4px 12px rgba(240, 147, 251, 0.2)';
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.borderColor = '#e9d5ff';
                  e.currentTarget.style.boxShadow = 'none';
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <div style={{ fontSize: '18px', fontWeight: '700', marginBottom: '6px', color: '#1e293b' }}>
                      ⚠️ {pred.service}
                    </div>
                    <div style={{ fontSize: '14px', color: '#64748b', fontWeight: '500' }}>
                      Based on {pred.historical_count} historical occurrences
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '32px', fontWeight: '800', color: '#f093fb' }}>
                      {(pred.confidence * 100).toFixed(0)}%
                    </div>
                    <div style={{ fontSize: '13px', color: '#64748b', fontWeight: '600' }}>
                      ~{pred.estimated_time_minutes} min
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Visual Graph - Service Nodes */}
        <div style={{
          marginTop: '24px',
          backgroundColor: 'white',
          border: '2px solid #e5e7eb',
          borderRadius: '20px',
          padding: '28px',
        }}>
          <h2 style={{ fontSize: '24px', fontWeight: '700', marginBottom: '8px', color: '#1e293b' }}>
            📊 Service Relationship Map
          </h2>
          <p style={{ fontSize: '15px', color: '#64748b', marginBottom: '24px', fontWeight: '500' }}>
            Visual representation of services and their incident frequencies
          </p>
          
          {graphData?.nodes && graphData.nodes.length > 0 ? (
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
              gap: '20px',
              padding: '20px',
              backgroundColor: '#f8f9fa',
              borderRadius: '16px',
            }}>
              {graphData.nodes.map((node, idx) => {
                const incidentCount = node.incidents || 0;
                const isHighImpact = incidentCount >= 5;
                const isMediumImpact = incidentCount >= 3 && incidentCount < 5;
                
                return (
                  <div
                    key={idx}
                    onClick={() => setSelectedService(node.id)}
                    style={{
                      padding: '24px',
                      backgroundColor: selectedService === node.id ? '#f0f9ff' : 'white',
                      border: `3px solid ${selectedService === node.id ? '#0ea5e9' : isHighImpact ? '#ef4444' : isMediumImpact ? '#f59e0b' : '#22c55e'}`,
                      borderRadius: '16px',
                      textAlign: 'center',
                      cursor: 'pointer',
                      transition: 'all 0.3s',
                      boxShadow: selectedService === node.id ? '0 8px 20px rgba(14, 165, 233, 0.2)' : '0 2px 8px rgba(0,0,0,0.05)',
                    }}
                    onMouseEnter={(e) => {
                      if (selectedService !== node.id) {
                        e.currentTarget.style.transform = 'translateY(-4px)';
                        e.currentTarget.style.boxShadow = '0 8px 20px rgba(0,0,0,0.1)';
                      }
                    }}
                    onMouseLeave={(e) => {
                      if (selectedService !== node.id) {
                        e.currentTarget.style.transform = 'translateY(0)';
                        e.currentTarget.style.boxShadow = '0 2px 8px rgba(0,0,0,0.05)';
                      }
                    }}
                  >
                    <div style={{
                      width: '80px',
                      height: '80px',
                      margin: '0 auto 16px',
                      borderRadius: '50%',
                      background: isHighImpact 
                        ? 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)'
                        : isMediumImpact
                        ? 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)'
                        : 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontSize: '32px',
                      fontWeight: '800',
                      color: 'white',
                      boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
                    }}>
                      {incidentCount}
                    </div>
                    <div style={{
                      fontSize: '15px',
                      fontWeight: '700',
                      color: '#1e293b',
                      marginBottom: '8px',
                      wordBreak: 'break-word',
                    }}>
                      {node.label}
                    </div>
                    <div style={{
                      fontSize: '12px',
                      color: '#64748b',
                      fontWeight: '600',
                      textTransform: 'uppercase',
                      letterSpacing: '0.5px',
                    }}>
                      {incidentCount} incident{incidentCount !== 1 ? 's' : ''}
                    </div>
                    <div style={{
                      marginTop: '12px',
                      padding: '6px 12px',
                      backgroundColor: isHighImpact ? '#fef2f2' : isMediumImpact ? '#fffbeb' : '#f0fdf4',
                      borderRadius: '8px',
                      fontSize: '11px',
                      fontWeight: '600',
                      color: isHighImpact ? '#dc2626' : isMediumImpact ? '#d97706' : '#15803d',
                    }}>
                      {isHighImpact ? 'HIGH IMPACT' : isMediumImpact ? 'MEDIUM' : 'STABLE'}
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <div style={{
              padding: '60px',
              textAlign: 'center',
              color: '#64748b',
              backgroundColor: '#f8f9fa',
              borderRadius: '12px',
            }}>
              <div style={{ fontSize: '48px', marginBottom: '16px' }}>📊</div>
              <div style={{ fontSize: '16px', fontWeight: '500' }}>No service data available</div>
            </div>
          )}
          
          <div style={{
            marginTop: '24px',
            padding: '16px 20px',
            backgroundColor: '#f0f9ff',
            borderRadius: '12px',
            border: '1px solid #0ea5e9',
            display: 'flex',
            gap: '24px',
            justifyContent: 'center',
            flexWrap: 'wrap',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <div style={{ width: '16px', height: '16px', borderRadius: '50%', backgroundColor: '#ef4444' }}></div>
              <span style={{ fontSize: '13px', fontWeight: '600', color: '#475569' }}>High Impact (5+ incidents)</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <div style={{ width: '16px', height: '16px', borderRadius: '50%', backgroundColor: '#f59e0b' }}></div>
              <span style={{ fontSize: '13px', fontWeight: '600', color: '#475569' }}>Medium Impact (3-4 incidents)</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <div style={{ width: '16px', height: '16px', borderRadius: '50%', backgroundColor: '#22c55e' }}></div>
              <span style={{ fontSize: '13px', fontWeight: '600', color: '#475569' }}>Stable (1-2 incidents)</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

