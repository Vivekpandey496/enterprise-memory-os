'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

// Hardcoded agent - user created this manually in Kibana
const ORGANIZATIONAL_MEMORY_AGENT_ID = 'organizational.memory.agent';

interface IncidentScenario {
  id: string;
  service: string;
  severity: string;
  title: string;
  error_message: string;
}

export default function CounterfactualPage() {
  const [loading, setLoading] = useState(false);
  const [agentResponse, setAgentResponse] = useState('');
  const [action, setAction] = useState('Scale up database connections');
  const [timing, setTiming] = useState('5 minutes earlier');
  const [selectedScenario, setSelectedScenario] = useState<IncidentScenario | null>(null);
  const [customQuestion, setCustomQuestion] = useState('');
  const [useCustomQuestion, setUseCustomQuestion] = useState(false);

  const incidentScenarios: IncidentScenario[] = [
    { id: '1', service: 'payment-service', severity: 'CRITICAL', title: 'Database connection pool exhausted', error_message: 'Database connection pool exhausted' },
    { id: '2', service: 'notification-service', severity: 'CRITICAL', title: 'Out of memory: Java heap space', error_message: 'Out of memory: Java heap space' },
    { id: '3', service: 'api-gateway', severity: 'HIGH', title: 'API rate limit exceeded', error_message: 'API rate limit exceeded' },
    { id: '4', service: 'database-service', severity: 'HIGH', title: 'Database query timeout after 30s', error_message: 'Database query timeout after 30s' },
  ];

  const suggestedActions = [
    'Scale up database connections',
    'Roll back recent deployment',
    'Increase memory allocation',
    'Restart service pods',
    'Enable circuit breaker',
    'Scale horizontally',
  ];

  const timingOptions = [
    '5 minutes earlier',
    '10 minutes earlier',
    '30 minutes earlier',
    'immediately when detected',
  ];

  useEffect(() => {
    if (incidentScenarios.length > 0) {
      setSelectedScenario(incidentScenarios[0]);
    }
  }, []);

  const analyzeCounterfactual = async () => {
    let question = '';
    
    if (useCustomQuestion) {
      if (!customQuestion.trim()) {
        alert('Please enter a question');
        return;
      }
      question = customQuestion;
    } else {
      if (!selectedScenario) {
        alert('Please select an incident scenario');
        return;
      }
      question = `Based on historical patterns, what would have happened if we had '${action}' ${timing} when ${selectedScenario.service} experienced '${selectedScenario.title}'?`;
    }

    setLoading(true);
    setAgentResponse('');
    
    try {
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
        const message = data?.response?.message || data?.output?.text || JSON.stringify(data);
        setAgentResponse(message);
      } else {
        setAgentResponse(`Error: Unable to get response from agent (${res.status})`);
      }
    } catch (err) {
      console.error('Error:', err);
      setAgentResponse('Error: ' + (err as Error).message);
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
          background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          letterSpacing: '-1px',
        }}>
          🤔 Counterfactual Analysis
        </h1>
        <p style={{ fontSize: '18px', color: '#64748b', marginBottom: '40px', fontWeight: '500' }}>
          "What if we had done X instead?" - Analyze alternative actions based on historical data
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
            marginBottom: '24px',
            fontWeight: '700',
            color: '#1e293b',
          }}>🔮 Ask the AI: "What If?"</h3>

          {/* Toggle between dropdown and custom question */}
          <div style={{ marginBottom: '28px', display: 'flex', gap: '12px', alignItems: 'center' }}>
            <button
              onClick={() => setUseCustomQuestion(false)}
              style={{
                padding: '10px 20px',
                backgroundColor: !useCustomQuestion ? '#667eea' : 'white',
                color: !useCustomQuestion ? 'white' : '#475569',
                border: `2px solid ${!useCustomQuestion ? '#667eea' : '#e5e7eb'}`,
                borderRadius: '10px',
                fontSize: '14px',
                fontWeight: '600',
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              📋 Scenario Builder
            </button>
            <button
              onClick={() => setUseCustomQuestion(true)}
              style={{
                padding: '10px 20px',
                backgroundColor: useCustomQuestion ? '#667eea' : 'white',
                color: useCustomQuestion ? 'white' : '#475569',
                border: `2px solid ${useCustomQuestion ? '#667eea' : '#e5e7eb'}`,
                borderRadius: '10px',
                fontSize: '14px',
                fontWeight: '600',
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              ✍️ Custom Question
            </button>
          </div>

          {/* Custom Question Input */}
          {useCustomQuestion ? (
            <div style={{ marginBottom: '24px' }}>
              <label style={{
                display: 'block',
                marginBottom: '12px',
                color: '#475569',
                fontWeight: '600',
                fontSize: '15px',
              }}>
                Ask anything about historical incidents, patterns, or resolutions
              </label>
              <textarea
                value={customQuestion}
                onChange={(e) => setCustomQuestion(e.target.value)}
                placeholder="Example: What patterns do you see in payment-service failures? What's the most effective resolution for memory leaks?"
                style={{
                  width: '100%',
                  padding: '14px 16px',
                  backgroundColor: '#f8f9fa',
                  border: '2px solid #e5e7eb',
                  borderRadius: '12px',
                  color: '#1e293b',
                  fontSize: '16px',
                  fontWeight: '500',
                  fontFamily: 'inherit',
                  minHeight: '120px',
                  resize: 'vertical',
                }}
                onFocus={(e) => {
                  e.currentTarget.style.borderColor = '#4facfe';
                  e.currentTarget.style.backgroundColor = 'white';
                }}
                onBlur={(e) => {
                  e.currentTarget.style.borderColor = '#e5e7eb';
                  e.currentTarget.style.backgroundColor = '#f8f9fa';
                }}
              />
            </div>
          ) : (
            <>
          {/* Scenario Selection */}
          <div style={{ marginBottom: '24px' }}>
            <label style={{
              display: 'block',
              marginBottom: '12px',
              color: '#475569',
              fontWeight: '600',
              fontSize: '15px',
            }}>
              Select Incident Scenario
            </label>
            <select
              value={selectedScenario?.id || ''}
              onChange={(e) => {
                const scenario = incidentScenarios.find(s => s.id === e.target.value);
                if (scenario) setSelectedScenario(scenario);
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
              {incidentScenarios.map((s) => (
                <option key={s.id} value={s.id}>{s.service} - {s.title}</option>
              ))}
            </select>
          </div>

          {/* Action Selection */}
          <div style={{ marginBottom: '24px' }}>
            <label style={{
              display: 'block',
              marginBottom: '12px',
              color: '#475569',
              fontWeight: '600',
              fontSize: '15px',
            }}>
              What action would you have taken?
            </label>
            <select
              value={action}
              onChange={(e) => setAction(e.target.value)}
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
              {suggestedActions.map((a, idx) => (
                <option key={idx} value={a}>{a}</option>
              ))}
            </select>
          </div>

          {/* Timing Selection */}
          <div style={{ marginBottom: '28px' }}>
            <label style={{
              display: 'block',
              marginBottom: '12px',
              color: '#475569',
              fontWeight: '600',
              fontSize: '15px',
            }}>
              When would you have done it?
            </label>
            <select
              value={timing}
              onChange={(e) => setTiming(e.target.value)}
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
              {timingOptions.map((t, idx) => (
                <option key={idx} value={t}>{t}</option>
              ))}
            </select>
          </div>
          </>
          )}

          <button
            onClick={analyzeCounterfactual}
            disabled={loading}
            style={{
              padding: '14px 36px',
              background: loading ? '#e5e7eb' : 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
              color: loading ? '#94a3b8' : 'white',
              border: 'none',
              borderRadius: '12px',
              fontSize: '16px',
              fontWeight: '700',
              cursor: loading ? 'not-allowed' : 'pointer',
              boxShadow: loading ? 'none' : '0 4px 12px rgba(79, 172, 254, 0.3)',
              transition: 'all 0.3s',
              opacity: loading ? 0.6 : 1,
            }}
            onMouseEnter={(e) => {
              if (!loading) {
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 6px 20px rgba(79, 172, 254, 0.4)';
              }
            }}
            onMouseLeave={(e) => {
              if (!loading) {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(79, 172, 254, 0.3)';
              }
            }}
          >
            {loading ? '🔄 Asking AI...' : '🤖 Ask the AI Agent'}
          </button>
        </div>

        {agentResponse && (
          <div style={{
            padding: '36px',
            backgroundColor: 'white',
            border: '2px solid #4facfe',
            borderRadius: '20px',
            boxShadow: '0 8px 24px rgba(79, 172, 254, 0.15)',
          }}>
            <h3 style={{
              fontSize: '28px',
              marginBottom: '20px',
              fontWeight: '800',
              background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}>
              🧠 AI Analysis
            </h3>
            <div style={{
              fontSize: '16px',
              lineHeight: '1.8',
              color: '#475569',
              whiteSpace: 'pre-wrap',
            }}>
              {agentResponse}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
