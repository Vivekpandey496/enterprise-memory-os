'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

interface Pattern {
  id: number;
  frequency: number;
  last_occurrence: string;
  services: string[];
  severity: string;
  best_resolution: string;
  resolution_success_rate: number;
  avg_resolution_time_hours: number;
}

interface Stats {
  total_incidents: number;
  unique_patterns: number;
  services_affected: number;
  most_frequent_pattern: Pattern | null;
  services?: Array<{
    name: string;
    incident_count: number;
    severity: string;
  }>;
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [patterns, setPatterns] = useState<Pattern[]>([]);
  const [loading, setLoading] = useState(true);
  const [backendStatus, setBackendStatus] = useState<'checking' | 'online' | 'offline'>('checking');
  const [refreshing, setRefreshing] = useState(false);
  const [showServicesModal, setShowServicesModal] = useState(false);

  useEffect(() => {
    checkBackend();
    loadData();
  }, []);

  const checkBackend = async () => {
    try {
      const res = await fetch('http://localhost:5001/api/health');
      if (res.ok) {
        setBackendStatus('online');
      } else {
        setBackendStatus('offline');
      }
    } catch {
      setBackendStatus('offline');
    }
  };

  const loadData = async () => {
    setLoading(true);
    try {
      // Load stats
      const statsRes = await fetch('http://localhost:5001/api/memory/stats');
      if (statsRes.ok) {
        const statsData = await statsRes.json();
        setStats(statsData);
      }

      // Load patterns
      const patternsRes = await fetch('http://localhost:5001/api/memory/patterns?limit=10');
      if (patternsRes.ok) {
        const patternsData = await patternsRes.json();
        setPatterns(patternsData.patterns || []);
      }
    } catch (err) {
      console.error('Error loading data:', err);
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
        // Reload UI data
        await loadData();
      }
    } catch (err) {
      console.error('Error refreshing data:', err);
    } finally {
      setRefreshing(false);
    }
  };

  const serviceDescriptions: { [key: string]: { description: string; responsibilities: string[] } } = {
    'payment-service': {
      description: 'Core payment processing service handling all financial transactions',
      responsibilities: [
        'Process credit card payments',
        'Handle payment gateway integration',
        'Manage transaction records',
        'Handle refunds and chargebacks',
      ],
    },
    'notification-service': {
      description: 'Manages all customer and system notifications across multiple channels',
      responsibilities: [
        'Send email notifications',
        'Push notifications to mobile apps',
        'SMS notifications for critical alerts',
        'Webhook callbacks to external systems',
      ],
    },
    'api-gateway': {
      description: 'Central entry point for all API requests with authentication and routing',
      responsibilities: [
        'Route requests to microservices',
        'API authentication and authorization',
        'Rate limiting and throttling',
        'Request/response transformation',
      ],
    },
    'database-service': {
      description: 'Primary database management service with connection pooling',
      responsibilities: [
        'Manage database connections',
        'Query optimization',
        'Connection pool management',
        'Database health monitoring',
      ],
    },
    'auth-service': {
      description: 'Authentication and authorization service for user management',
      responsibilities: [
        'User authentication (login/logout)',
        'JWT token generation and validation',
        'Session management',
        'Role-based access control (RBAC)',
      ],
    },
    'user-service': {
      description: 'User profile and account management service',
      responsibilities: [
        'User profile management',
        'Account settings',
        'User preferences',
        'Profile updates and validation',
      ],
    },
    'inventory-service': {
      description: 'Inventory and stock management service',
      responsibilities: [
        'Track product inventory',
        'Stock level monitoring',
        'Inventory updates',
        'Low stock alerts',
      ],
    },
    'checkout-service': {
      description: 'Shopping cart and checkout process management',
      responsibilities: [
        'Shopping cart management',
        'Checkout flow orchestration',
        'Order validation',
        'Payment coordination',
      ],
    },
  };

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #f5f7fa 0%, #e8eaf6 100%)',
      color: '#1a1a1a',
    }}>
      {/* Header */}
      <div style={{
        background: 'linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%)',
        borderBottom: '3px solid #667eea',
        padding: '28px 40px',
        boxShadow: '0 4px 24px rgba(102, 126, 234, 0.12)',
      }}>
        <div style={{ maxWidth: '1400px', margin: '0 auto' }}>
          <h1 style={{
            fontSize: '44px',
            fontWeight: '800',
            marginBottom: '12px',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            letterSpacing: '-1px',
          }}>
            🧠 Enterprise Memory OS
          </h1>
          <p style={{ fontSize: '18px', color: '#64748b', fontWeight: '500' }}>
            The Organizational Brain - Learning from every incident
          </p>
          
          {/* Navigation Menu */}
          <div style={{ 
            marginTop: '24px', 
            display: 'flex', 
            gap: '12px', 
            flexWrap: 'wrap',
            paddingBottom: '16px',
            borderBottom: '2px solid #e5e7eb',
          }}>
            <Link href="/live-monitor" style={{ textDecoration: 'none' }}>
              <div style={{
                padding: '8px 16px',
                backgroundColor: 'white',
                border: '2px solid #f5576c',
                borderRadius: '10px',
                fontSize: '14px',
                fontWeight: '600',
                color: '#f5576c',
                cursor: 'pointer',
                transition: 'all 0.2s',
                boxShadow: '0 2px 8px rgba(245, 87, 108, 0.1)',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#f5576c';
                e.currentTarget.style.color = 'white';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(245, 87, 108, 0.2)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = 'white';
                e.currentTarget.style.color = '#f5576c';
                e.currentTarget.style.boxShadow = '0 2px 8px rgba(245, 87, 108, 0.1)';
              }}>
                🚨 Live Monitor
              </div>
            </Link>

            <Link href="/patterns" style={{ textDecoration: 'none' }}>
              <div style={{
                padding: '8px 16px',
                backgroundColor: 'white',
                border: '2px solid #667eea',
                borderRadius: '10px',
                fontSize: '14px',
                fontWeight: '600',
                color: '#667eea',
                cursor: 'pointer',
                transition: 'all 0.2s',
                boxShadow: '0 2px 8px rgba(102, 126, 234, 0.1)',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#667eea';
                e.currentTarget.style.color = 'white';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(102, 126, 234, 0.2)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = 'white';
                e.currentTarget.style.color = '#667eea';
                e.currentTarget.style.boxShadow = '0 2px 8px rgba(102, 126, 234, 0.1)';
              }}>
                🔍 Patterns
              </div>
            </Link>

            <Link href="/causal-graph" style={{ textDecoration: 'none' }}>
              <div style={{
                padding: '8px 16px',
                backgroundColor: 'white',
                border: '2px solid #00f2fe',
                borderRadius: '10px',
                fontSize: '14px',
                fontWeight: '600',
                color: '#0ea5e9',
                cursor: 'pointer',
                transition: 'all 0.2s',
                boxShadow: '0 2px 8px rgba(14, 165, 233, 0.1)',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#0ea5e9';
                e.currentTarget.style.color = 'white';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(14, 165, 233, 0.2)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = 'white';
                e.currentTarget.style.color = '#0ea5e9';
                e.currentTarget.style.boxShadow = '0 2px 8px rgba(14, 165, 233, 0.1)';
              }}>
                📊 Causal Graph
              </div>
            </Link>

            <Link href="/counterfactual" style={{ textDecoration: 'none' }}>
              <div style={{
                padding: '8px 16px',
                backgroundColor: 'white',
                border: '2px solid #4facfe',
                borderRadius: '10px',
                fontSize: '14px',
                fontWeight: '600',
                color: '#4facfe',
                cursor: 'pointer',
                transition: 'all 0.2s',
                boxShadow: '0 2px 8px rgba(79, 172, 254, 0.1)',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#4facfe';
                e.currentTarget.style.color = 'white';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(79, 172, 254, 0.2)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = 'white';
                e.currentTarget.style.color = '#4facfe';
                e.currentTarget.style.boxShadow = '0 2px 8px rgba(79, 172, 254, 0.1)';
              }}>
                🤔 Counterfactual
              </div>
            </Link>

            <Link href="/postmortem" style={{ textDecoration: 'none' }}>
              <div style={{
                padding: '8px 16px',
                backgroundColor: 'white',
                border: '2px solid #43e97b',
                borderRadius: '10px',
                fontSize: '14px',
                fontWeight: '600',
                color: '#15803d',
                cursor: 'pointer',
                transition: 'all 0.2s',
                boxShadow: '0 2px 8px rgba(67, 233, 123, 0.1)',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#43e97b';
                e.currentTarget.style.color = 'white';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(67, 233, 123, 0.2)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = 'white';
                e.currentTarget.style.color = '#15803d';
                e.currentTarget.style.boxShadow = '0 2px 8px rgba(67, 233, 123, 0.1)';
              }}>
                📝 Postmortem
              </div>
            </Link>
          </div>
          
          {/* Backend Status */}
          <div style={{ marginTop: '20px', display: 'flex', gap: '12px', alignItems: 'center' }}>
            <div style={{
              padding: '10px 20px',
              backgroundColor: backendStatus === 'online' ? '#f0fdf4' : '#fef2f2',
              border: `2px solid ${backendStatus === 'online' ? '#22c55e' : '#ef4444'}`,
              borderRadius: '12px',
              fontSize: '14px',
              fontWeight: '600',
              color: backendStatus === 'online' ? '#15803d' : '#dc2626',
              animation: backendStatus === 'checking' ? 'pulse 2s infinite' : 'none',
              boxShadow: backendStatus === 'online' ? '0 2px 8px rgba(34, 197, 94, 0.15)' : '0 2px 8px rgba(239, 68, 68, 0.15)',
            }}>
              {backendStatus === 'checking' && '🔄 Checking backend...'}
              {backendStatus === 'online' && '✅ Backend Online'}
              {backendStatus === 'offline' && '❌ Backend Offline'}
            </div>
            
            {/* Live Monitor Button */}
            {backendStatus === 'online' && (
              <Link href="/live-monitor" style={{ textDecoration: 'none' }}>
                <button
                  style={{
                    padding: '10px 20px',
                    background: 'linear-gradient(135deg, #f5576c 0%, #f093fb 100%)',
                    color: 'white',
                    border: 'none',
                    borderRadius: '12px',
                    fontSize: '14px',
                    fontWeight: '700',
                    cursor: 'pointer',
                    boxShadow: '0 4px 12px rgba(245, 87, 108, 0.3)',
                    transition: 'all 0.2s',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-2px)';
                    e.currentTarget.style.boxShadow = '0 6px 20px rgba(245, 87, 108, 0.4)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = '0 4px 12px rgba(245, 87, 108, 0.3)';
                  }}
                >
                  🚨 Live Monitor
                </button>
              </Link>
            )}
            
            {/* Refresh Button for Live Demo */}
            {backendStatus === 'online' && (
              <button
                onClick={handleRefresh}
                disabled={refreshing}
                style={{
                  padding: '10px 20px',
                  backgroundColor: refreshing ? '#e5e7eb' : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  background: refreshing ? '#e5e7eb' : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  color: refreshing ? '#94a3b8' : 'white',
                  border: 'none',
                  borderRadius: '12px',
                  fontSize: '14px',
                  fontWeight: '700',
                  cursor: refreshing ? 'not-allowed' : 'pointer',
                  boxShadow: refreshing ? 'none' : '0 4px 12px rgba(102, 126, 234, 0.3)',
                  transition: 'all 0.2s',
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
            )}
          </div>
        </div>
      </div>

      <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '32px' }}>
        {/* Navigation */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: '24px',
          marginBottom: '48px',
        }}>
          {[
            { title: '📚 Patterns', desc: 'Historical patterns', href: '/patterns', gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', bg: '#f8f7ff' },
            { title: '🔗 Causal Graph', desc: 'What causes what', href: '/causal-graph', gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)', bg: '#fff7fb' },
            { title: '🤔 Counterfactuals', desc: 'What if analysis', href: '/counterfactual', gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)', bg: '#f0fbff' },
            { title: '📝 Postmortems', desc: 'Auto-generated reports', href: '/postmortem', gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)', bg: '#f0fdf7' },
          ].map((item, idx) => (
            <Link key={idx} href={item.href} style={{ textDecoration: 'none' }}>
              <div style={{
                padding: '28px',
                background: 'white',
                border: '2px solid #e5e7eb',
                borderRadius: '20px',
                cursor: 'pointer',
                transition: 'all 0.3s',
                position: 'relative',
                overflow: 'hidden',
                boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = 'transparent';
                e.currentTarget.style.transform = 'translateY(-8px)';
                e.currentTarget.style.boxShadow = '0 20px 40px rgba(102, 126, 234, 0.2)';
                e.currentTarget.style.background = item.bg;
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = '#e5e7eb';
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.05)';
                e.currentTarget.style.background = 'white';
              }}>
                <div style={{
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  right: 0,
                  height: '5px',
                  background: item.gradient,
                }} />
                <div style={{ fontSize: '40px', marginBottom: '16px', filter: 'drop-shadow(0 2px 8px rgba(0,0,0,0.1))' }}>
                  {item.title.split(' ')[0]}
                </div>
                <div style={{ fontSize: '22px', fontWeight: '700', marginBottom: '8px', color: '#1a1a1a' }}>
                  {item.title.split(' ').slice(1).join(' ')}
                </div>
                <div style={{ fontSize: '14px', color: '#64748b', fontWeight: '500' }}>{item.desc}</div>
              </div>
            </Link>
          ))}
        </div>

        {/* Stats Overview */}
        {stats && (
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(4, 1fr)',
            gap: '24px',
            marginBottom: '48px',
          }}>
            {[
              { label: 'Total Incidents', value: stats.total_incidents, icon: '📊', color: '#667eea', bg: '#f8f7ff', clickable: false },
              { label: 'Unique Patterns', value: stats.unique_patterns, icon: '🔍', color: '#f5576c', bg: '#fff7fb', clickable: false },
              { label: 'Services Monitored', value: stats.services_affected, icon: '🖥️', color: '#00f2fe', bg: '#f0fbff', clickable: true },
              { label: 'Learning Confidence', value: `${Math.min(95, stats.unique_patterns * 5)}%`, icon: '🎯', color: '#43e97b', bg: '#f0fdf7', clickable: false },
            ].map((stat, idx) => (
              <div 
                key={idx} 
                onClick={() => {
                  if (stat.clickable) {
                    setShowServicesModal(true);
                  }
                }}
                style={{
                padding: '32px',
                background: 'white',
                border: '2px solid #e5e7eb',
                borderRadius: '20px',
                transition: 'all 0.3s',
                cursor: stat.clickable ? 'pointer' : 'default',
                boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
                position: 'relative',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = stat.color;
                e.currentTarget.style.transform = stat.clickable ? 'translateY(-6px)' : 'translateY(-2px)';
                e.currentTarget.style.boxShadow = `0 12px 32px ${stat.color}30`;
                e.currentTarget.style.background = stat.bg;
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = '#e5e7eb';
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.05)';
                e.currentTarget.style.background = 'white';
              }}>
                <div style={{ fontSize: '52px', marginBottom: '16px', filter: 'drop-shadow(0 2px 8px rgba(0,0,0,0.1))' }}>
                  {stat.icon}
                </div>
                <div style={{
                  fontSize: '40px',
                  fontWeight: '800',
                  color: stat.color,
                  marginBottom: '12px',
                  letterSpacing: '-1px',
                }}>
                  {stat.value}
                </div>
                <div style={{ fontSize: '14px', color: '#64748b', fontWeight: '600', textTransform: 'uppercase', letterSpacing: '0.5px' }}>{stat.label}</div>
                {stat.clickable && (
                  <div style={{
                    marginTop: '12px',
                    fontSize: '12px',
                    color: stat.color,
                    fontWeight: '600',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                  }}>
                    👆 Click to view all services
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Services Modal */}
        {showServicesModal && (
          <div 
            onClick={() => setShowServicesModal(false)}
            style={{
              position: 'fixed',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              backgroundColor: 'rgba(0, 0, 0, 0.5)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              zIndex: 1000,
              backdropFilter: 'blur(4px)',
            }}
          >
            <div 
              onClick={(e) => e.stopPropagation()}
              style={{
                backgroundColor: 'white',
                borderRadius: '24px',
                padding: '40px',
                maxWidth: '900px',
                width: '90%',
                maxHeight: '85vh',
                overflowY: 'auto',
                boxShadow: '0 20px 60px rgba(0, 0, 0, 0.3)',
              }}
            >
              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '32px',
              }}>
                <h2 style={{
                  fontSize: '32px',
                  fontWeight: '800',
                  background: 'linear-gradient(135deg, #00f2fe 0%, #4facfe 100%)',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                }}>
                  🖥️ All Services
                </h2>
                <button
                  onClick={() => setShowServicesModal(false)}
                  style={{
                    fontSize: '28px',
                    background: 'none',
                    border: 'none',
                    cursor: 'pointer',
                    padding: '8px',
                    borderRadius: '8px',
                    transition: 'background 0.2s',
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.backgroundColor = '#f1f5f9';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.backgroundColor = 'transparent';
                  }}
                >
                  ×
                </button>
              </div>

              <div style={{ display: 'grid', gap: '24px' }}>
                {stats?.services?.map((service, idx) => {
                  const serviceInfo = serviceDescriptions[service.name] || {
                    description: 'Microservice component of the platform',
                    responsibilities: ['Service functionality', 'Data processing', 'API endpoints'],
                  };

                  return (
                    <div
                      key={idx}
                      style={{
                        padding: '28px',
                        backgroundColor: '#f8fafc',
                        borderRadius: '16px',
                        border: '2px solid #e5e7eb',
                        transition: 'all 0.3s',
                      }}
                      onMouseEnter={(e) => {
                        e.currentTarget.style.borderColor = '#00f2fe';
                        e.currentTarget.style.boxShadow = '0 8px 24px rgba(0, 242, 254, 0.15)';
                      }}
                      onMouseLeave={(e) => {
                        e.currentTarget.style.borderColor = '#e5e7eb';
                        e.currentTarget.style.boxShadow = 'none';
                      }}
                    >
                      <div style={{
                        display: 'flex',
                        alignItems: 'flex-start',
                        gap: '16px',
                        marginBottom: '16px',
                      }}>
                        <div style={{
                          width: '56px',
                          height: '56px',
                          borderRadius: '12px',
                          background: 'linear-gradient(135deg, #00f2fe 0%, #4facfe 100%)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          fontSize: '28px',
                          flexShrink: 0,
                          boxShadow: '0 4px 12px rgba(0, 242, 254, 0.3)',
                        }}>
                          🖥️
                        </div>
                        <div style={{ flex: 1 }}>
                          <h3 style={{
                            fontSize: '22px',
                            fontWeight: '700',
                            color: '#1e293b',
                            marginBottom: '8px',
                          }}>
                            {service.name}
                          </h3>
                          <p style={{
                            fontSize: '15px',
                            color: '#475569',
                            lineHeight: '1.6',
                            marginBottom: '16px',
                          }}>
                            {serviceInfo.description}
                          </p>
                        </div>
                      </div>

                      <div style={{
                        backgroundColor: 'white',
                        borderRadius: '12px',
                        padding: '20px',
                        border: '1px solid #e5e7eb',
                      }}>
                        <h4 style={{
                          fontSize: '14px',
                          fontWeight: '700',
                          color: '#64748b',
                          marginBottom: '12px',
                          textTransform: 'uppercase',
                          letterSpacing: '0.5px',
                        }}>
                          Key Responsibilities
                        </h4>
                        <ul style={{
                          listStyle: 'none',
                          padding: 0,
                          margin: 0,
                          display: 'grid',
                          gap: '8px',
                        }}>
                          {serviceInfo.responsibilities.map((resp, i) => (
                            <li
                              key={i}
                              style={{
                                fontSize: '14px',
                                color: '#475569',
                                paddingLeft: '24px',
                                position: 'relative',
                              }}
                            >
                              <span style={{
                                position: 'absolute',
                                left: '0',
                                color: '#00f2fe',
                                fontWeight: '700',
                              }}>
                                ✓
                              </span>
                              {resp}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* Top Patterns */}
        <div style={{
          backgroundColor: 'white',
          border: '2px solid #e5e7eb',
          borderRadius: '20px',
          padding: '32px',
          boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)',
        }}>
          <h2 style={{
            fontSize: '28px',
            fontWeight: '800',
            marginBottom: '24px',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
          }}>
            🔥 Top Recurring Patterns
          </h2>

          {loading && (
            <div style={{ textAlign: 'center', padding: '60px', color: '#64748b' }}>
              <div style={{ fontSize: '48px', marginBottom: '16px' }}>🔄</div>
              Loading organizational memory...
            </div>
          )}

          {!loading && patterns.length === 0 && (
            <div style={{ textAlign: 'center', padding: '60px', color: '#64748b' }}>
              <div style={{ fontSize: '48px', marginBottom: '16px' }}>📭</div>
              No patterns detected yet. Backend may be offline or data not loaded.
            </div>
          )}

          {!loading && patterns.map((pattern, idx) => (
            <div key={pattern.id} style={{
              padding: '24px',
              backgroundColor: '#f8f9fa',
              border: '2px solid #e5e7eb',
              borderRadius: '16px',
              marginBottom: '16px',
              transition: 'all 0.2s',
              cursor: 'pointer',
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.borderColor = pattern.severity === 'CRITICAL' ? '#ef4444' : '#667eea';
              e.currentTarget.style.boxShadow = `0 8px 24px ${pattern.severity === 'CRITICAL' ? 'rgba(239, 68, 68, 0.15)' : 'rgba(102, 126, 234, 0.15)'}`;
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.borderColor = '#e5e7eb';
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px', flexWrap: 'wrap' }}>
                    <div style={{
                      padding: '6px 16px',
                      backgroundColor: '#667eea',
                      borderRadius: '8px',
                      fontSize: '14px',
                      fontWeight: '700',
                      color: 'white',
                    }}>
                      Pattern #{pattern.id}
                    </div>
                    <div style={{
                      padding: '6px 16px',
                      backgroundColor: pattern.severity === 'CRITICAL' ? '#fef2f2' : '#f0fdf4',
                      border: `2px solid ${pattern.severity === 'CRITICAL' ? '#ef4444' : '#22c55e'}`,
                      borderRadius: '8px',
                      fontSize: '13px',
                      fontWeight: '700',
                      color: pattern.severity === 'CRITICAL' ? '#dc2626' : '#15803d',
                    }}>
                      {pattern.severity}
                    </div>
                    <div style={{ fontSize: '14px', color: '#64748b', fontWeight: '600' }}>
                      🔁 {pattern.frequency} occurrences
                    </div>
                  </div>

                  <div style={{ fontSize: '14px', color: '#475569', marginBottom: '10px' }}>
                    <strong style={{ color: '#1e293b' }}>Services:</strong> {pattern.services.join(', ')}
                  </div>

                  <div style={{ fontSize: '14px', color: '#475569', marginBottom: '12px' }}>
                    <strong style={{ color: '#1e293b' }}>Best Resolution:</strong> {pattern.best_resolution}
                  </div>

                  <div style={{ display: 'flex', gap: '24px', fontSize: '13px', color: '#64748b', flexWrap: 'wrap' }}>
                    <div style={{ fontWeight: '500' }}>
                      ✅ Success Rate: {(pattern.resolution_success_rate * 100).toFixed(0)}%
                    </div>
                    <div style={{ fontWeight: '500' }}>
                      ⏱️ Avg Resolution: {pattern.avg_resolution_time_hours?.toFixed(1) || 'N/A'}h
                    </div>
                    <div style={{ fontWeight: '500' }}>
                      📅 Last Seen: {new Date(pattern.last_occurrence).toLocaleDateString()}
                    </div>
                  </div>
                </div>

                <div style={{
                  width: '90px',
                  height: '90px',
                  borderRadius: '50%',
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '36px',
                  fontWeight: '800',
                  color: 'white',
                  marginLeft: '20px',
                  boxShadow: '0 8px 16px rgba(102, 126, 234, 0.3)',
                }}>
                  {pattern.frequency}
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Call to Action */}
        {backendStatus === 'offline' && (
          <div style={{
            marginTop: '32px',
            padding: '24px',
            backgroundColor: '#2a1a1a',
            border: '2px solid #ef4444',
            borderRadius: '12px',
            textAlign: 'center',
          }}>
            <h3 style={{ fontSize: '20px', fontWeight: '700', marginBottom: '12px' }}>
              🚀 Start the Backend
            </h3>
            <p style={{ color: '#cccccc', marginBottom: '16px' }}>
              To see the full power of Enterprise Memory OS, start the Python backend:
            </p>
            <code style={{
              display: 'block',
              padding: '12px',
              backgroundColor: '#1a1a1a',
              borderRadius: '6px',
              fontSize: '14px',
              fontFamily: 'monospace',
            }}>
              cd backend && source venv/bin/activate && python app.py
            </code>
          </div>
        )}
      </div>
    </div>
  );
}
