import fs from 'fs';
import fsPromises from 'fs/promises';
import path from 'path';
import { getRepoRoot } from './repoRoot';

function assertSafeRel(relPath: string): string | null {
  if (!relPath || relPath.includes('..')) {
    return 'Relative path must be set and must not contain ".."';
  }
  return null;
}

function resolveRepoAbs(relPath: string): { ok: true; abs: string } | { ok: false; error: string } {
  const bad = assertSafeRel(relPath);
  if (bad) return { ok: false, error: bad };
  const root = path.resolve(getRepoRoot());
  const abs = path.resolve(path.join(root, relPath.split('/').join(path.sep)));
  if (!abs.startsWith(root + path.sep) && abs !== root) {
    return { ok: false, error: 'Resolved path leaves repository root' };
  }
  return { ok: true, abs };
}

export function readRepoTextFile(relPath: string): { ok: true; content: string } | { ok: false; error: string } {
  const resolved = resolveRepoAbs(relPath);
  if (!resolved.ok) return resolved;
  const { abs } = resolved;
  if (!fs.existsSync(abs)) {
    return { ok: false, error: `File not found: ${relPath}` };
  }
  try {
    return { ok: true, content: fs.readFileSync(abs, 'utf8') };
  } catch (e) {
    return { ok: false, error: e instanceof Error ? e.message : String(e) };
  }
}

/** Async read for parallel I/O (e.g. Promise.all on package doc paths). */
export async function readRepoTextFileAsync(
  relPath: string,
): Promise<{ ok: true; content: string } | { ok: false; error: string }> {
  const resolved = resolveRepoAbs(relPath);
  if (!resolved.ok) return resolved;
  const { abs } = resolved;
  try {
    const content = await fsPromises.readFile(abs, 'utf8');
    return { ok: true, content };
  } catch (e) {
    const code = (e as NodeJS.ErrnoException)?.code;
    if (code === 'ENOENT') {
      return { ok: false, error: `File not found: ${relPath}` };
    }
    return { ok: false, error: e instanceof Error ? e.message : String(e) };
  }
}
