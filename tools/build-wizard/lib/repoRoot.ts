import fs from 'fs';
import path from 'path';

/**
 * Repository root (parent of tools/). Assumes cwd is tools/build-wizard when running Next.
 */
export function getRepoRoot(): string {
  const env = process.env.THIRD_PARTY_REPO_ROOT;
  if (env && fs.existsSync(env)) {
    return path.resolve(env);
  }
  return path.resolve(process.cwd(), '..', '..');
}

/**
 * Wizard package YAML (`<projName>.yaml`, schema v2) — under scripts/wizard/.
 */
export function getConfigDir(): string {
  return path.join(getRepoRoot(), 'scripts', 'wizard');
}

export function getScriptsDir(): string {
  return path.join(getRepoRoot(), 'scripts');
}

export function getDocsDir(): string {
  return path.join(getRepoRoot(), 'docs');
}

export function getSourceDir(): string {
  return path.join(getRepoRoot(), 'source');
}

export function getThirdPartyConfigPath(): string {
  return path.join(getRepoRoot(), 'thirdParty', 'thirdparty-config.py');
}

export function getThirdPartyConfigExamplePath(): string {
  return path.join(getRepoRoot(), 'thirdParty', 'thirdparty-config.example.py');
}
