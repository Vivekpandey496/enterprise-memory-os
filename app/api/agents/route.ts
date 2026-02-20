import { NextResponse } from 'next/server';

export async function GET() {
  try {
    const kibanaUrl = process.env.KIBANA_URL || 'https://my-observability-project-d22085.kb.asia-southeast1.gcp.elastic.cloud';
    const apiKey = process.env.ELASTICSEARCH_API_KEY;

    if (!apiKey) {
      return NextResponse.json({ error: 'API key not configured' }, { status: 500 });
    }

    const response = await fetch(`${kibanaUrl}/api/agent_builder/agents`, {
      headers: {
        'Authorization': `ApiKey ${apiKey}`,
        'Content-Type': 'application/json',
        'kbn-xsrf': 'true',
      },
    });

    if (!response.ok) {
      throw new Error(`Kibana API error: ${response.statusText}`);
    }

    const agents = await response.json();
    return NextResponse.json(agents);
  } catch (error: any) {
    console.error('Error fetching agents:', error);
    return NextResponse.json(
      { error: error.message || 'Failed to fetch agents' },
      { status: 500 }
    );
  }
}
