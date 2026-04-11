import fs from 'fs';
import path from 'path';
import YAML from 'yaml';
import { getConfigDir } from './repoRoot';
import type { PackageYaml } from './packageTypes';
import { validatePackageYaml } from './validatePackage';

export function loadPackageYamlByProjName(projName: string): { ok: true; path: string; data: PackageYaml } | { ok: false; error: string } {
  const file = path.join(getConfigDir(), `${projName}.yaml`);
  if (!fs.existsSync(file)) {
    return { ok: false, error: `Config not found: ${file}` };
  }
  const raw = fs.readFileSync(file, 'utf8');
  let parsed: unknown;
  try {
    parsed = YAML.parse(raw);
  } catch (e) {
    return { ok: false, error: `YAML parse error: ${e}` };
  }
  const v = validatePackageYaml(parsed);
  if (!v.ok) {
    return { ok: false, error: v.errors };
  }
  if (v.value.projName !== projName) {
    return { ok: false, error: `projName in file (${v.value.projName}) does not match filename (${projName})` };
  }
  return { ok: true, path: file, data: v.value };
}

export function listYamlConfigFiles(): string[] {
  const dir = getConfigDir();
  if (!fs.existsSync(dir)) return [];
  return fs
    .readdirSync(dir)
    .filter((f) => f.endsWith('.yaml') || f.endsWith('.yml'))
    .map((f) => path.basename(f, path.extname(f)));
}
