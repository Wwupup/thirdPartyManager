import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';
import { loadThirdPartyConfigPayload } from '@/lib/thirdPartyConfigPayload';
import { getThirdPartyConfigPath } from '@/lib/repoRoot';

export const runtime = 'nodejs';

export async function GET() {
  const loaded = await loadThirdPartyConfigPayload();
  if (!loaded.ok) {
    return NextResponse.json({ error: loaded.error }, { status: 500 });
  }
  const { data } = loaded;
  return NextResponse.json({
    repoRoot: data.repoRoot,
    pathPs1: data.pathPs1,
    pathExample: data.pathExample,
    exists: data.exists,
    content: data.content,
    exampleContent: data.exampleContent,
  });
}

export async function PUT(req: Request) {
  try {
    let body: unknown;
    try {
      body = await req.json();
    } catch {
      return NextResponse.json({ error: 'Invalid JSON' }, { status: 400 });
    }
    if (!body || typeof body !== 'object' || !('content' in body)) {
      return NextResponse.json({ error: 'Body must be { content: string }' }, { status: 400 });
    }
    const content = (body as { content: unknown }).content;
    if (typeof content !== 'string') {
      return NextResponse.json({ error: 'content must be a string' }, { status: 400 });
    }
    const pathPs1 = getThirdPartyConfigPath();
    fs.mkdirSync(path.dirname(pathPs1), { recursive: true });
    fs.writeFileSync(pathPs1, content, 'utf8');
    return NextResponse.json({ ok: true });
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ error: msg }, { status: 500 });
  }
}
