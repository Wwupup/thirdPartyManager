'use client';

import { useState } from 'react';
import type { ThirdPartyConfigPayload } from '@/lib/thirdPartyConfigPayload';
import styles from '../page.module.css';

type ThirdpartyConfigEditorProps = {
  initial: ThirdPartyConfigPayload;
};

export function ThirdpartyConfigEditor({ initial }: ThirdpartyConfigEditorProps) {
  const [text, setText] = useState(() => (initial.exists ? initial.content : initial.exampleContent));
  const [example] = useState(initial.exampleContent);
  const [paths] = useState({ ps1: initial.pathPs1, example: initial.pathExample });
  const [exists, setExists] = useState(initial.exists);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  async function save() {
    setBusy(true);
    setMsg(null);
    try {
      const res = await fetch('/api/thirdparty-config', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: text }),
      });
      const data = (await res.json()) as { ok?: boolean; error?: string };
      if (!res.ok) {
        setMsg(data.error ?? `HTTP ${res.status}`);
        return;
      }
      setExists(true);
      setMsg('Saved thirdparty-config.ps1');
    } catch (e) {
      setMsg(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className={styles.workbench}>
      <header className={styles.workbenchHeader}>
        <h1>thirdparty-config.ps1</h1>
        <p className={styles.muted}>
          Machine-local PowerShell variables (<code>$ThirdParty_*</code>). File is usually gitignored; create by copying
          from the example if missing.
        </p>
        <p className={styles.muted}>
          Target: <code>{paths.ps1}</code>
          <br />
          Example: <code>{paths.example}</code>
        </p>
        {!exists ? (
          <p className={styles.warn}>
            Local file not found — editor pre-filled from <code>thirdparty-config.example.ps1</code>. Save to create your
            machine config.
          </p>
        ) : null}
        <p className={styles.muted}>
          Tip: add a new line like <code>$ThirdParty_MyToolRoot = &apos;D:/tools/my-tool&apos;</code> and keep comments in
          English per repo convention.
        </p>
      </header>
      <section className={styles.section}>
        <h2>Editor</h2>
        <textarea className={styles.monoArea} value={text} onChange={(e) => setText(e.target.value)} spellCheck={false} />
        <div className={styles.saveRow}>
          <button type="button" className={styles.primaryBtn} disabled={busy} onClick={() => void save()}>
            {busy ? 'Saving…' : 'Save file'}
          </button>
          {msg ? <span className={msg.includes('Saved') ? styles.okMsg : styles.err}>{msg}</span> : null}
        </div>
      </section>
      <details className={styles.section}>
        <summary className={styles.detailsSummary}>Show example file (read-only reference)</summary>
        <pre className={styles.preBlock}>{example}</pre>
      </details>
    </div>
  );
}
