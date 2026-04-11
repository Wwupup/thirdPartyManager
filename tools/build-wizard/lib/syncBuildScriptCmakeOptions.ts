import fs from 'fs';
import path from 'path';
import type { PackageYaml } from './packageTypes';
import { getBuildGuideDir } from './repoRoot';

export type ScriptSyncResult = {
  scriptRelPath: string;
  scriptUpdated: boolean;
  /** Human-readable lines */
  applied: string[];
  /** Option ids with no matching `-D` / param pattern in script */
  skipped: string[];
  /** Non-fatal issues (e.g. script missing) */
  warnings: string[];
};

function escapeRegex(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function formatPs1Scalar(value: string): string {
  const v = value.trim().replace(/\\/g, '/');
  if (v === '') return "''";
  if (/^[\w./:=+-]+$/.test(v) && !v.includes("'")) return v;
  return `'${v.replace(/'/g, "''")}'`;
}

/**
 * Rewrite `source/build-guide/<projName>-build.ps1` so literal `-DVAR=ON|OFF` (and string/path literals without `$` RHS) match wizard YAML.
 * Conventions: `source/build-guide/WIZARD-CMAKE-SYNC.md`.
 */
export function syncBuildScriptWithCmakeOptions(projName: string, pkg: PackageYaml): ScriptSyncResult {
  const scriptName = `${projName}-build.ps1`;
  const scriptPath = path.join(getBuildGuideDir(), scriptName);
  const scriptRelPath = path.join('source', 'build-guide', scriptName).replace(/\\/g, '/');
  const applied: string[] = [];
  const skipped: string[] = [];
  const warnings: string[] = [];

  if (!fs.existsSync(scriptPath)) {
    warnings.push(`Build script not found: ${scriptRelPath}`);
    return { scriptRelPath, scriptUpdated: false, applied, skipped, warnings };
  }

  const original = fs.readFileSync(scriptPath, 'utf8');
  let text = original;

  for (const def of pkg.cmakeOptionDefs) {
    const raw = pkg.cmakeOptions[def.id];
    if (raw === undefined) continue;

    if (def.type === 'bool') {
      if (typeof raw !== 'boolean') {
        skipped.push(def.id);
        continue;
      }
      const onoff = raw ? 'ON' : 'OFF';
      const re = new RegExp(`-D${escapeRegex(def.id)}=(ON|OFF)`, 'gi');
      const count = (text.match(re) ?? []).length;
      const next = text.replace(re, `-D${def.id}=${onoff}`);
      if (next !== text) {
        applied.push(`${def.id}=${onoff} (${count} occurrence(s))`);
        text = next;
      } else {
        skipped.push(def.id);
      }
    } else if (def.type === 'path' || def.type === 'string') {
      if (typeof raw !== 'string') {
        skipped.push(def.id);
        continue;
      }
      const re = new RegExp(`(-D${escapeRegex(def.id)}=)([^,\\r\\n]+)`, 'g');
      let replaced = 0;
      text = text.replace(re, (full, prefix: string, oldVal: string) => {
        if (oldVal.includes('$')) return full;
        replaced++;
        return `${prefix}${formatPs1Scalar(raw)}`;
      });
      if (replaced > 0) {
        applied.push(`${def.id}=… (${replaced} occurrence(s))`);
      } else {
        skipped.push(def.id);
      }
    }
  }

  const scriptUpdated = text !== original;
  if (scriptUpdated) {
    fs.writeFileSync(scriptPath, text, 'utf8');
  }

  return { scriptRelPath, scriptUpdated, applied, skipped, warnings };
}
