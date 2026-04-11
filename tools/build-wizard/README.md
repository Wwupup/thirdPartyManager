# build-wizard (Next.js)

Local **management UI** for this third-party repo: read build documentation, maintain **CMake-related intent** as structured toggles/paths in YAML, and edit **`thirdParty/thirdparty-config.ps1`**.

It does **not** try to own the full `*-build.ps1` workflow; scripts stay in `source/build-guide/` as today.

## Run

```powershell
Set-Location E:\projects\thirdParty\tools\build-wizard
npm install
npm run dev
```

Open `http://localhost:3000`.

Optional: `THIRD_PARTY_REPO_ROOT` if the process cwd is not `tools/build-wizard` (defaults to `../..` from that folder).

## Features

1. **Documentation** — Each package lists `docs.buildGuideMd` (usually `source/build-guide/<proj>-windows.md`) rendered as Markdown. Optional `docs.extraReadmes` can list more repo-relative paths.
2. **CMake options** — `cmakeOptionDefs` + `cmakeOptions` in `source/build-guide/wizard/<projName>.yaml`: `bool` → checkbox (ON/OFF), `path` / `string` → text field. Each option may have **`help`** (short text, often Chinese) shown **directly above** the control. **Save** writes the YAML and **patches** `source/build-guide/<projName>-build.ps1` per **`source/build-guide/WIZARD-CMAKE-SYNC.md`** (repo root) (literal `-DVAR=ON|OFF`; string/path RHS must not use `$`). Unmatched ids are reported in the UI.
3. **`thirdparty-config.ps1`** — Page `/thirdparty-config`: load or create the machine-local file, edit in a textarea, **Save** writes `thirdParty/thirdparty-config.ps1`. If missing, the editor starts from `thirdparty-config.example.ps1`.
4. **Copy PowerShell run** — On each package page: a **复制命令** button copies `Set-Location …\\source\\build-guide` + `.\<projName>-build.ps1` (paths from resolved repo root) for pasting into **Developer PowerShell for VS 2022**.

## Package registration

`source/<projName>/` plus **`source/build-guide/wizard/<projName>.yaml`** (same `projName` as the source folder). Schema: **`schemaVersion: 2`** — see `schema/package.schema.json`.

## Conventions

- Wizard YAML comments / UI copy for developers: English is fine; build-guide `*-windows.md` stays **Chinese** per Cursor Skill **`thirdparty-windows-build`** (§3).
- After changing YAML flags, align `*-build.ps1` `-D` values when you want builds to match (or automate that separately).
