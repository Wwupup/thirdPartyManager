import Link from 'next/link';
import { loadPackageYamlByProjName } from '@/lib/loadPackageYaml';
import { getPowerShellBuildSnippet } from '@/lib/powershellBuildSnippet';
import { readRepoTextFileAsync } from '@/lib/readRepoMarkdown';
import styles from '../../page.module.css';
import { PackageWorkbench, type DocPanel } from './PackageWorkbench';

export const dynamic = 'force-dynamic';

type PageProps = { params: Promise<{ projName: string }> };

export default async function PackagePage({ params }: PageProps) {
  const { projName: raw } = await params;
  const projName = decodeURIComponent(raw);
  const loaded = loadPackageYamlByProjName(projName);
  if (!loaded.ok) {
    return (
      <main className={styles.main}>
        <p className={styles.inlineNav}>
          <Link href="/">← Packages</Link>
        </p>
        <div className={styles.hero}>
          <p className={styles.err}>{loaded.error}</p>
        </div>
      </main>
    );
  }
  const pkg = loaded.data;
  const psSnippet = getPowerShellBuildSnippet(pkg.projName);

  const extra = pkg.docs.extraReadmes ?? [];
  const docPaths = [pkg.docs.buildGuideMd, ...extra];
  const readResults = await Promise.all(docPaths.map((rel) => readRepoTextFileAsync(rel)));

  const docs: DocPanel[] = [];
  const primary = readResults[0];
  docs.push({
    title: 'Build guide (markdown)',
    relPath: pkg.docs.buildGuideMd,
    content: primary.ok ? primary.content : undefined,
    error: primary.ok ? undefined : primary.error,
  });
  for (let i = 0; i < extra.length; i++) {
    const r = readResults[i + 1];
    const rel = extra[i];
    docs.push({
      title: `Extra: ${rel}`,
      relPath: rel,
      content: r.ok ? r.content : undefined,
      error: r.ok ? undefined : r.error,
    });
  }

  return (
    <main className={styles.main}>
      <p className={styles.inlineNav}>
        <Link href="/">← Packages</Link>
        <span aria-hidden="true">·</span>
        <Link href="/thirdparty-config">thirdparty-config.ps1</Link>
      </p>
      <PackageWorkbench
        projName={pkg.projName}
        displayName={pkg.displayName}
        configPath={loaded.path}
        docs={docs}
        cmakeOptionDefs={pkg.cmakeOptionDefs}
        initialCmakeOptions={pkg.cmakeOptions}
        psRunSnippet={psSnippet.snippet}
        psBuildScriptExists={psSnippet.buildScriptExists}
        psBuildScriptRelPath={psSnippet.buildScriptRelPath}
      />
    </main>
  );
}
