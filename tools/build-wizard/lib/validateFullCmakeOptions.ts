import type { PackageYaml } from './packageTypes';

export function validateFullCmakeOptions(
  pkg: PackageYaml,
  opts: Record<string, unknown>,
): { ok: true; value: Record<string, boolean | string> } | { ok: false; error: string } {
  const ids = pkg.cmakeOptionDefs.map((d) => d.id).sort().join(',');
  const keys = Object.keys(opts).sort().join(',');
  if (ids !== keys) {
    return { ok: false, error: 'cmakeOptions keys must match cmakeOptionDefs ids exactly' };
  }
  const out: Record<string, boolean | string> = {};
  for (const def of pkg.cmakeOptionDefs) {
    const raw = opts[def.id];
    if (def.type === 'bool') {
      if (typeof raw !== 'boolean') {
        return { ok: false, error: `Option ${def.id} must be boolean` };
      }
      out[def.id] = raw;
    } else {
      if (typeof raw !== 'string') {
        return { ok: false, error: `Option ${def.id} must be string` };
      }
      out[def.id] = raw;
    }
  }
  return { ok: true, value: out };
}
