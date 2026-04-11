import { NextResponse } from 'next/server';
import { loadPackageYamlByProjName } from '@/lib/loadPackageYaml';
import { validateFullCmakeOptions } from '@/lib/validateFullCmakeOptions';
import { writePackageYaml } from '@/lib/writePackageYaml';

export const runtime = 'nodejs';

type Params = { params: Promise<{ projName: string }> };

export async function PATCH(req: Request, ctx: Params) {
  let body: unknown;
  let projName: string;
  try {
    const [params, parsed] = await Promise.all([ctx.params, req.json()]);
    projName = params.projName;
    body = parsed;
  } catch {
    return NextResponse.json({ error: 'Invalid JSON body' }, { status: 400 });
  }
  const loaded = loadPackageYamlByProjName(projName);
  if (!loaded.ok) {
    return NextResponse.json({ error: loaded.error }, { status: 404 });
  }
  if (!body || typeof body !== 'object' || !('cmakeOptions' in body)) {
    return NextResponse.json({ error: 'Body must be { cmakeOptions: { ... } }' }, { status: 400 });
  }
  const incoming = (body as { cmakeOptions: unknown }).cmakeOptions;
  if (!incoming || typeof incoming !== 'object') {
    return NextResponse.json({ error: 'cmakeOptions must be an object' }, { status: 400 });
  }
  const v = validateFullCmakeOptions(loaded.data, incoming as Record<string, unknown>);
  if (!v.ok) {
    return NextResponse.json({ error: v.error }, { status: 400 });
  }
  const nextDoc = { ...loaded.data, cmakeOptions: v.value };
  try {
    writePackageYaml(projName, nextDoc);
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ error: msg }, { status: 500 });
  }
  return NextResponse.json({ ok: true });
}
