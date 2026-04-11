export type CmakeFieldType = 'bool' | 'path' | 'string';

export type CmakeOptionDef = {
  id: string;
  type: CmakeFieldType;
  label?: string;
  /** Short explanation shown next to the control (Chinese OK for this repo UI). */
  help?: string;
};

export type PackageDocs = {
  /** Repo-relative path to the Chinese build guide (markdown). */
  buildGuideMd: string;
  /** Optional extra markdown paths (e.g. upstream README). */
  extraReadmes?: string[];
};

/**
 * schemaVersion 2 — tool focuses on docs + editable CMake-like flags + thirdParty config;
 * YAML files live under source/build-guide/wizard/; build scripts stay under source/build-guide/.
 */
export type PackageYaml = {
  schemaVersion: 2;
  projName: string;
  displayName: string;
  docs: PackageDocs;
  cmakeOptionDefs: CmakeOptionDef[];
  /** Current values: booleans for bool defs; strings for path/string. */
  cmakeOptions: Record<string, boolean | string>;
};
