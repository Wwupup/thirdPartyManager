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
};

export function PackageWorkbench({
  projName,
  displayName,
  configPath,
  docs,
  cmakeOptionDefs,
  initialCmakeOptions,
}: PackageWorkbenchProps) {
  const [opts, setOpts] = useState<Record<string, boolean | string>>(() => ({ ...initialCmakeOptions }));
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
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
      const data = (await res.json()) as { ok?: boolean; error?: string };
      if (!res.ok) {
        setMsg(data.error ?? `HTTP ${res.status}`);
        return;
      }
      startTransition(() => {
        setMsg('Saved to YAML.');
      });
    } catch (e) {
      setMsg(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  const saving = busy || isPending;

  return (
    <div className={styles.workbench}>
      <header className={styles.workbenchHeader}>
        <h1>{displayName}</h1>
        <p className={styles.muted}>
          Config: <code>{configPath}</code>
        </p>
        <p className={styles.muted}>
          Values are stored in this YAML only. Align <code>*-build.ps1</code> <code>-D</code> flags in{' '}
          <code>source/build-guide/</code> when you change defaults for real builds.
        </p>
      </header>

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
          {msg ? <span className={msg.startsWith('Saved') ? styles.okMsg : styles.err}>{msg}</span> : null}
        </div>
      </section>
    </div>
  );
}
