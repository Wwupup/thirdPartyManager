import fs from 'fs';
import path from 'path';
import { getBuildGuideDir } from './repoRoot';

export type PowerShellBuildSnippet = {
  /** Full text to copy into PowerShell */
  snippet: string;
  /** Whether `source/build-guide/<projName>-build.ps1` exists on disk */
  buildScriptExists: boolean;
  /** Repo-relative path for UI, POSIX slashes */
  buildScriptRelPath: string;
  /** Absolute path to build-guide folder (POSIX) */
  buildGuideDirPosix: string;
};

/** Escape for PowerShell single-quoted strings */
function escapePsSingleQuoted(s: string): string {
  return s.replace(/'/g, "''");
}

/**
 * One-shot commands: cd to build-guide and run conventional `<projName>-build.ps1`.
 */
export function getPowerShellBuildSnippet(projName: string): PowerShellBuildSnippet {
  const guideAbs = path.resolve(getBuildGuideDir());
  const fileName = `${projName}-build.ps1`;
  const scriptAbs = path.join(guideAbs, fileName);
  const exists = fs.existsSync(scriptAbs);
  const guidePosix = guideAbs.replace(/\\/g, '/');
  const guideQuoted = escapePsSingleQuoted(guidePosix);
  const snippet = [
    '# Developer PowerShell for VS 2022 (x64) recommended (see repo Skill thirdparty-windows-build).',
    `Set-Location '${guideQuoted}'`,
    `.\\${fileName}`,
  ].join('\n');

  return {
    snippet,
    buildScriptExists: exists,
    buildScriptRelPath: `source/build-guide/${fileName}`.replace(/\\/g, '/'),
    buildGuideDirPosix: guidePosix,
  };
}
