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
 * Wizard package YAML (`<projName>.yaml`, schema v2) — co-located under build-guide with `*-windows.md` / `*-build.ps1`.
 */
export function getConfigDir(): string {
  return path.join(getRepoRoot(), 'source', 'build-guide', 'wizard');
}

export function getBuildGuideDir(): string {
  return path.join(getRepoRoot(), 'source', 'build-guide');
}

export function getSourceDir(): string {
  return path.join(getRepoRoot(), 'source');
}

export function getThirdPartyConfigPath(): string {
  return path.join(getRepoRoot(), 'thirdParty', 'thirdparty-config.ps1');
}

export function getThirdPartyConfigExamplePath(): string {
  return path.join(getRepoRoot(), 'thirdParty', 'thirdparty-config.example.ps1');
}
