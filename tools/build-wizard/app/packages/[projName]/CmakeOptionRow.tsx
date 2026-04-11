'use client';

import { memo, useCallback, type ChangeEvent } from 'react';
import type { CmakeOptionDef } from '@/lib/packageTypes';
import styles from '../../page.module.css';

export type CmakeOptionRowProps = {
  def: CmakeOptionDef;
  value: boolean | string | undefined;
  onBoolChange: (id: string, checked: boolean) => void;
  onTextChange: (id: string, text: string) => void;
};

function CmakeOptionRowInner({ def, value, onBoolChange, onTextChange }: CmakeOptionRowProps) {
  const controlId = `cmake-opt-${def.id.replace(/[^a-zA-Z0-9_-]/g, '_')}`;
  const helpId = def.help ? `${controlId}-help` : undefined;

  const onBool = useCallback(
    (e: ChangeEvent<HTMLInputElement>) => {
      onBoolChange(def.id, e.target.checked);
    },
    [def.id, onBoolChange],
  );

  const onText = useCallback(
    (e: ChangeEvent<HTMLInputElement>) => {
      onTextChange(def.id, e.target.value);
    },
    [def.id, onTextChange],
  );

  return (
    <div className={styles.optionRow}>
      <div className={styles.optionHead}>
        <label className={styles.optionTitle} htmlFor={controlId}>
          {def.label ?? def.id}
        </label>
        <code className={styles.optionId}>{def.id}</code>
      </div>
      {def.help ? (
        <p id={helpId} className={styles.optionHelpBlock}>
          {def.help}
        </p>
      ) : null}
      <div className={styles.optionControl}>
        {def.type === 'bool' ? (
          <div className={styles.boolRow}>
            <input
              id={controlId}
              type="checkbox"
              checked={Boolean(value)}
              aria-describedby={helpId}
              title={def.help}
              onChange={onBool}
            />
            <span className={styles.optionValueTag}>{value ? 'ON' : 'OFF'}</span>
          </div>
        ) : (
          <input
            id={controlId}
            className={styles.textInput}
            type="text"
            aria-describedby={helpId}
            title={def.help}
            value={typeof value === 'string' ? value : ''}
            onChange={onText}
            placeholder={
              def.type === 'path' ? '路径（建议正斜杠，如 E:/ThirdParty/...）' : '文本值（与 CMake -D 一致）'
            }
          />
        )}
      </div>
    </div>
  );
}

export const CmakeOptionRow = memo(CmakeOptionRowInner);
