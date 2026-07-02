import fs from 'fs';
import path from 'path';
import { getScriptsDir } from './repoRoot';

export type BuildSnippet = {
  /** Full text to copy into terminal */
  snippet: string;
  /** Whether `scripts/<projName>-build.py` exists on disk */
  buildScriptExists: boolean;
  /** Repo-relative path for UI, POSIX slashes */
  buildScriptRelPath: string;
  /** Absolute path to scripts folder (POSIX) */
  scriptsDirPosix: string;
};

/**
 * One-shot commands: run `<projName>-build.py` from the repo root.
 */
export function getBuildSnippet(projName: string): BuildSnippet {
  const scriptsAbs = path.resolve(getScriptsDir());
  const fileName = `${projName}-build.py`;
  const scriptAbs = path.join(scriptsAbs, fileName);
  const exists = fs.existsSync(scriptAbs);
  const scriptsPosix = scriptsAbs.replace(/\\/g, '/');
  const snippet = [
    'python scripts/' + fileName,
  ].join('\n');

  return {
    snippet,
    buildScriptExists: exists,
    buildScriptRelPath: `scripts/${fileName}`.replace(/\\/g, '/'),
    scriptsDirPosix: scriptsPosix,
  };
}
