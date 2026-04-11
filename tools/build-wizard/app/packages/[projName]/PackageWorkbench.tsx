'use client';

import { useCallback, useMemo, useState, useTransition } from 'react';
import type { CmakeOptionDef } from '@/lib/packageTypes';
import styles from '../../page.module.css';
import { CmakeOptionRow } from './CmakeOptionRow';
import { MarkdownPreview } from './MarkdownPreview';

export type DocPanel = {
  title: string;
  relPath: string;
  content?: string;
  error?: string;
};

export type PackageWorkbenchProps = {
  projName: string;
  displayName: string;
  configPath: string;
  docs: DocPanel[];
  cmakeOptionDefs: CmakeOptionDef[];
  initialCmakeOptions: Record<string, boolean | string>;
  /** One-shot PowerShell to `cd` build-guide and run `<projName>-build.ps1` */
  psRunSnippet: string;
  psBuildScriptExists: boolean;
  psBuildScriptRelPath: string;
};

export function PackageWorkbench({
  projName,
  displayName,
  configPath,
  docs,
  cmakeOptionDefs,
  initialCmakeOptions,
  psRunSnippet,
  psBuildScriptExists,
  psBuildScriptRelPath,
}: PackageWorkbenchProps) {
  const [opts, setOpts] = useState<Record<string, boolean | string>>(() => ({ ...initialCmakeOptions }));
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [copyStatus, setCopyStatus] = useState<'idle' | 'ok' | 'err'>('idle');
  const [isPending, startTransition] = useTransition();
  const dirty = useMemo(() => JSON.stringify(opts) !== JSON.stringify(initialCmakeOptions), [opts, initialCmakeOptions]);

  const onBoolChange = useCallback((id: string, checked: boolean) => {
    setOpts((o) => ({ ...o, [id]: checked }));
  }, []);

  const onTextChange = useCallback((id: string, text: string) => {
    setOpts((o) => ({ ...o, [id]: text }));
  }, []);

  async function save() {
    setBusy(true);
    setMsg(null);
    try {
      const res = await fetch(`/api/packages/${encodeURIComponent(projName)}/cmake-options`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cmakeOptions: opts }),
      });
      const data = (await res.json()) as {
        ok?: boolean;
        error?: string;
        scriptSync?: {
          scriptRelPath: string;
          scriptUpdated: boolean;
          applied: string[];
          skipped: string[];
          warnings: string[];
        };
      };
      if (!res.ok) {
        setMsg(data.error ?? `HTTP ${res.status}`);
        return;
      }
      const sc = data.scriptSync;
      const lines: string[] = ['Saved YAML.'];
      if (sc?.scriptUpdated) {
        lines.push(`Updated ${sc.scriptRelPath}.`);
      }
      if (sc?.applied.length) {
        lines.push(`Script -D updates: ${sc.applied.join('; ')}`);
      }
      if (sc?.skipped.length) {
        lines.push(`No matching -D/param in script (left as-is): ${sc.skipped.join(', ')}`);
      }
      if (sc?.warnings?.length) {
        lines.push(sc.warnings.join(' '));
      }
      startTransition(() => {
        setMsg(lines.join('\n'));
      });
    } catch (e) {
      setMsg(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  const saving = busy || isPending;

  async function copyRunCommand() {
    try {
      await navigator.clipboard.writeText(psRunSnippet);
      setCopyStatus('ok');
      window.setTimeout(() => setCopyStatus('idle'), 2000);
    } catch {
      setCopyStatus('err');
      window.setTimeout(() => setCopyStatus('idle'), 3000);
    }
  }

  return (
    <div className={styles.workbench}>
      <header className={styles.workbenchHeader}>
        <h1>{displayName}</h1>
        <p className={styles.muted}>
          Config: <code>{configPath}</code>
        </p>
        <p className={styles.muted}>
          <strong>Save</strong> writes wizard YAML and syncs the same CMake switches into{' '}
          <code>{'source/build-guide/<projName>-build.ps1'}</code> using literal <code>-DVAR=ON|OFF</code> (and
          string/path literals without <code>$</code> on the RHS), per{' '}
          <code>source/build-guide/WIZARD-CMAKE-SYNC.md</code>. Unmatched ids are listed in the save message.
        </p>
      </header>

      <section className={styles.section}>
        <h2>在 PowerShell 中运行构建脚本</h2>
        <p className={styles.muted}>
          复制下方命令，在「适用于 VS 2022 的开发者 PowerShell」（x64）新窗口中粘贴回车即可执行约定脚本{' '}
          <code>{psBuildScriptRelPath}</code>。路径来自向导当前解析的仓库根；若与你本机不符，可设置环境变量{' '}
          <code>THIRD_PARTY_REPO_ROOT</code> 后重启 <code>npm run dev</code>，或粘贴后手动修改第一行路径。
        </p>
        {!psBuildScriptExists ? (
          <p className={styles.warn}>
            当前仓库中未检测到该文件；若脚本名不同，请粘贴后自行改第二行脚本名。
          </p>
        ) : null}
        <textarea
          className={styles.snippetTextarea}
          readOnly
          spellCheck={false}
          value={psRunSnippet}
          aria-label="PowerShell run commands"
          onFocus={(e) => e.currentTarget.select()}
        />
        <div className={styles.snippetActions}>
          <button type="button" className={styles.primaryBtn} onClick={() => void copyRunCommand()}>
            {copyStatus === 'ok' ? '已复制' : copyStatus === 'err' ? '复制失败（请手动全选复制）' : '复制命令'}
          </button>
          {copyStatus === 'err' ? (
            <span className={styles.muted}>可在上方文本框内 Ctrl+A 全选后 Ctrl+C。</span>
          ) : null}
        </div>
      </section>

      <section className={styles.section}>
        <h2>Documentation</h2>
        {docs.map((d) => (
          <article key={d.relPath} className={styles.docCard}>
            <h3>
              {d.title} <span className={styles.muted}>({d.relPath})</span>
            </h3>
            {d.error ? (
              <p className={styles.err}>{d.error}</p>
            ) : d.content ? (
              <div className={styles.markdownBody}>
                <MarkdownPreview markdown={d.content} />
              </div>
            ) : (
              <p className={styles.muted}>No content.</p>
            )}
          </article>
        ))}
      </section>

      <section className={styles.section}>
        <h2>CMake options (intent)</h2>
        <p className={styles.muted}>勾选或填写后保存；每项下方的说明与开关/输入框紧邻，便于对照。</p>
        <div className={styles.optionGrid}>
          {cmakeOptionDefs.map((def) => (
            <CmakeOptionRow
              key={def.id}
              def={def}
              value={opts[def.id]}
              onBoolChange={onBoolChange}
              onTextChange={onTextChange}
            />
          ))}
        </div>
        <div className={styles.saveRow}>
          <button type="button" className={styles.primaryBtn} disabled={saving || !dirty} onClick={() => void save()}>
            {busy ? 'Saving…' : 'Save CMake options'}
          </button>
          {msg ? (
            <span className={`${msg.startsWith('Saved') ? styles.okMsg : styles.err} ${styles.msgBlock}`}>{msg}</span>
          ) : null}
        </div>
      </section>
    </div>
  );
}
