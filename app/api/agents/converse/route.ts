import { NextResponse } from 'next/server';

export async function POST(request: Request) {
  try {
    const body = await request.json();
    const agent_id = body.agent_id || body.agentId;
    const input = body.input || body.message;

    if (!agent_id || !input) {
      return NextResponse.json(
        { error: 'agent_id and input are required' },
        { status: 400 }
      );
    }

    const kibanaUrl = process.env.KIBANA_URL || 'https://my-observability-project-d22085.kb.asia-southeast1.gcp.elastic.cloud';
    const apiKey = process.env.ELASTICSEARCH_API_KEY;

    if (!apiKey) {
      return NextResponse.json({ error: 'API key not configured' }, { status: 500 });
    }

    console.log('Calling Kibana agent:', agent_id);

    const response = await fetch(`${kibanaUrl}/api/agent_builder/converse`, {
      method: 'POST',
      headers: {
        'Authorization': `ApiKey ${apiKey}`,
        'Content-Type': 'application/json',
        'kbn-xsrf': 'true',
      },
      body: JSON.stringify({
        agent_id: agent_id,
        input: input,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error('Kibana API error:', response.status, errorText);
      return NextResponse.json(
        { error: `Kibana error (${response.status}): ${errorText}` },
        { status: response.status }
      );
    }

    const result = await response.json();
    console.log('Agent response received:', result);
    return NextResponse.json(result);
  } catch (error: any) {
    console.error('Error conversing with agent:', error);
    return NextResponse.json(
      { error: error.message || 'Failed to converse with agent' },
      { status: 500 }
    );
  }
}

