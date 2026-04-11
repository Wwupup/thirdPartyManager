import Link from 'next/link';
import styles from '../page.module.css';
import { loadThirdPartyConfigPayload } from '@/lib/thirdPartyConfigPayload';
import { ThirdpartyConfigEditor } from './ThirdpartyConfigEditor';

export const dynamic = 'force-dynamic';

export default async function ThirdPartyConfigPage() {
  const loaded = await loadThirdPartyConfigPayload();

  return (
    <main className={styles.main}>
      <p className={styles.inlineNav}>
        <Link href="/">← Packages</Link>
      </p>
      {loaded.ok ? (
        <ThirdpartyConfigEditor initial={loaded.data} />
      ) : (
        <div className={styles.hero}>
          <p className={styles.err}>Failed to load config paths: {loaded.error}</p>
        </div>
      )}
    </main>
  );
}
