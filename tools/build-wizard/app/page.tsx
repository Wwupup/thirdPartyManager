import Link from 'next/link';
import { scanPackages } from '@/lib/scanPackages';
import styles from './page.module.css';

export const dynamic = 'force-dynamic';

function yesNoBadge(ok: boolean) {
  return (
    <span className={`${styles.badge} ${ok ? styles.badgeOk : styles.badgeNo}`}>{ok ? 'yes' : 'no'}</span>
  );
}

export default function Home() {
  const packages = scanPackages();

  return (
    <main className={styles.main}>
      <div className={styles.hero}>
        <h1>thirdParty build-wizard</h1>
        <p className={styles.muted}>
          Browse build-guide markdown, edit key CMake-style flags (stored in YAML), and maintain{' '}
          <code>thirdParty/thirdparty-config.ps1</code>.
        </p>
      </div>
      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th>projName</th>
              <th>source/</th>
              <th>config</th>
              <th>valid</th>
              <th>schema</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {packages.map((p) => (
              <tr key={p.projName}>
                <td>
                  <code>{p.projName}</code>
                </td>
                <td>{yesNoBadge(p.hasSourceDir)}</td>
                <td>{yesNoBadge(p.hasConfig)}</td>
                <td>{yesNoBadge(p.configValid)}</td>
                <td>
                  {p.schemaVersion != null ? (
                    <code>{String(p.schemaVersion)}</code>
                  ) : (
                    <span className={styles.muted}>—</span>
                  )}
                </td>
                <td>
                  {p.configValid ? (
                    <Link href={`/packages/${encodeURIComponent(p.projName)}`}>Open</Link>
                  ) : (
                    <span className={styles.err}>{p.configError ?? '—'}</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  );
}
