import fs from 'fs';
import path from 'path';
import { SOURCE_SCAN_EXCLUDED } from './constants';
import { listYamlConfigFiles, loadPackageYamlByProjName } from './loadPackageYaml';
import { getSourceDir } from './repoRoot';

export type ScannedPackage = {
  projName: string;
  hasSourceDir: boolean;
  hasConfig: boolean;
  configValid: boolean;
  configError?: string;
  displayName?: string;
  schemaVersion?: number;
};

export function scanPackages(): ScannedPackage[] {
  const sourceDir = getSourceDir();
  const configNames = new Set(listYamlConfigFiles());
  const sourceEntries = fs.existsSync(sourceDir)
    ? fs.readdirSync(sourceDir, { withFileTypes: true }).filter((d) => d.isDirectory() && !SOURCE_SCAN_EXCLUDED.has(d.name))
    : [];

  const byName = new Map<string, ScannedPackage>();

  for (const d of sourceEntries) {
    byName.set(d.name, {
      projName: d.name,
      hasSourceDir: true,
      hasConfig: configNames.has(d.name),
      configValid: false,
    });
  }

  for (const name of configNames) {
    const srcPath = path.join(sourceDir, name);
    const existing = byName.get(name) ?? {
      projName: name,
      hasSourceDir: fs.existsSync(srcPath),
      hasConfig: true,
      configValid: false,
    };
    existing.hasSourceDir = fs.existsSync(srcPath);
    existing.hasConfig = true;
    const loaded = loadPackageYamlByProjName(name);
    if (loaded.ok) {
      existing.configValid = true;
      existing.displayName = loaded.data.displayName;
      existing.schemaVersion = loaded.data.schemaVersion;
      existing.configError = undefined;
    } else {
      existing.configValid = false;
      existing.configError = loaded.error;
    }
    byName.set(name, existing);
  }

  return Array.from(byName.values()).sort((a, b) => a.projName.localeCompare(b.projName));
}
