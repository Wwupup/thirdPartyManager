import { NextResponse } from 'next/server';
import { scanPackages } from '@/lib/scanPackages';

export const runtime = 'nodejs';

export async function GET() {
  try {
    const packages = scanPackages();
    return NextResponse.json({ packages });
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ error: msg }, { status: 500 });
  }
}
