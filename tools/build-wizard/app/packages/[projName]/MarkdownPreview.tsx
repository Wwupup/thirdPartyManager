'use client';

import dynamic from 'next/dynamic';
import styles from '../../page.module.css';

const ReactMarkdown = dynamic(() => import('react-markdown'), {
  ssr: false,
  loading: () => <p className={styles.muted}>Loading preview…</p>,
});

type MarkdownPreviewProps = {
  markdown: string;
};

/**
 * Defer react-markdown chunk until needed (smaller initial client bundle).
 */
export function MarkdownPreview({ markdown }: MarkdownPreviewProps) {
  return <ReactMarkdown>{markdown}</ReactMarkdown>;
}
