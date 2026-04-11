import fs from 'fs';
import path from 'path';
import YAML from 'yaml';
import type { PackageYaml } from './packageTypes';
import { getConfigDir } from './repoRoot';

export function writePackageYaml(projName: string, data: PackageYaml): void {
  if (data.projName !== projName) {
    throw new Error('projName mismatch');
  }
  const file = path.join(getConfigDir(), `${projName}.yaml`);
  const body = YAML.stringify(data as unknown as Record<string, unknown>, {
    lineWidth: 120,
    defaultStringType: 'QUOTE_DOUBLE',
    defaultKeyType: 'PLAIN',
  });
  fs.writeFileSync(file, body, 'utf8');
}
