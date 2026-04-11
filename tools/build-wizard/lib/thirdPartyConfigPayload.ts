import fs from 'fs/promises';
import { getRepoRoot, getThirdPartyConfigExamplePath, getThirdPartyConfigPath } from './repoRoot';

export type ThirdPartyConfigPayload = {
  exists: boolean;
  content: string;
  exampleContent: string;
  pathPs1: string;
  pathExample: string;
  repoRoot: string;
};

async function pathExists(filePath: string): Promise<boolean> {
  try {
    await fs.access(filePath);
    return true;
  } catch {
    return false;
  }
}

/**
 * Loads thirdparty-config.ps1 + example in parallel for SSR / API routes.
 */
export async function loadThirdPartyConfigPayload(): Promise<
  { ok: true; data: ThirdPartyConfigPayload } | { ok: false; error: string }
> {
  try {
    const pathPs1 = getThirdPartyConfigPath();
    const pathExample = getThirdPartyConfigExamplePath();
    const repoRoot = getRepoRoot();
    const [existsPs1, existsExample] = await Promise.all([
      pathExists(pathPs1),
      pathExists(pathExample),
    ]);
    const [content, exampleContent] = await Promise.all([
      existsPs1 ? fs.readFile(pathPs1, 'utf8') : Promise.resolve(''),
      existsExample ? fs.readFile(pathExample, 'utf8') : Promise.resolve(''),
    ]);
    return {
      ok: true,
      data: {
        exists: existsPs1,
        content,
        exampleContent,
        pathPs1,
        pathExample,
        repoRoot,
      },
    };
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return { ok: false, error: msg };
  }
}
