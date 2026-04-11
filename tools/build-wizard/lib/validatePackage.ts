import Ajv from 'ajv';
import fs from 'fs';
import path from 'path';
import type { PackageYaml } from './packageTypes';

type Compiled = ReturnType<Ajv['compile']>;

let validateFn: Compiled | null = null;

function getValidator(): Compiled {
  if (validateFn) return validateFn;
  const ajv = new Ajv({ allErrors: true, strict: false, validateSchema: false });
  const schemaPath = path.join(process.cwd(), 'schema', 'package.schema.json');
  const schema = JSON.parse(fs.readFileSync(schemaPath, 'utf8'));
  validateFn = ajv.compile(schema);
  return validateFn;
}

function assertCmakeOptionsShape(pkg: PackageYaml): string | null {
  const ids = new Set(pkg.cmakeOptionDefs.map((d) => d.id));
  for (const id of ids) {
    if (!(id in pkg.cmakeOptions)) {
      return `Missing cmakeOptions entry for declared id: ${id}`;
    }
  }
  for (const key of Object.keys(pkg.cmakeOptions)) {
    if (!ids.has(key)) {
      return `Unknown cmakeOptions key (no def): ${key}`;
    }
    const def = pkg.cmakeOptionDefs.find((d) => d.id === key)!;
    const v = pkg.cmakeOptions[key];
    if (def.type === 'bool') {
      if (typeof v !== 'boolean') {
        return `cmakeOptions.${key} must be boolean`;
      }
    } else if (typeof v !== 'string') {
      return `cmakeOptions.${key} must be string (path/string)`;
    }
  }
  return null;
}

export function validatePackageYaml(data: unknown): { ok: true; value: PackageYaml } | { ok: false; errors: string } {
  const validate = getValidator();
  if (!validate(data)) {
    const msg = (validate.errors ?? [])
      .map((e) => `${e.instancePath || '/'} ${e.message}`)
      .join('; ');
    return { ok: false, errors: msg || 'Validation failed' };
  }
  const pkg = data as PackageYaml;
  const extra = assertCmakeOptionsShape(pkg);
  if (extra) {
    return { ok: false, errors: extra };
  }
  return { ok: true, value: pkg };
}
