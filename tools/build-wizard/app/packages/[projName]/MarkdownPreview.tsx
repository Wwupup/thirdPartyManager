'use client';

import dynamic from 'next/dynamic';
import styles from '../../page.module.css';

const MarkdownWithGfm = dynamic(
  () =>
    Promise.all([import('react-markdown'), import('remark-gfm')]).then(([{ default: RM }, { default: remarkGfm }]) => {
      function MarkdownInner({ markdown }: { markdown: string }) {
        return <RM remarkPlugins={[remarkGfm]}>{markdown}</RM>;
      }
      return MarkdownInner;
    }),
  {
    ssr: false,
    loading: () => <p className={styles.muted}>Loading preview…</p>,
  },
);

type MarkdownPreviewProps = {
  markdown: string;
};

/**
 * GFM tables/strikethrough/etc. via remark-gfm; chunk loads with react-markdown.
 */
export function MarkdownPreview({ markdown }: MarkdownPreviewProps) {
  return <MarkdownWithGfm markdown={markdown} />;
}
