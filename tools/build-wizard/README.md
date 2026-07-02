# build-wizard (Next.js)

Local **management UI** for this third-party repo: read build documentation, maintain **CMake-related intent** as structured toggles/paths in YAML, and edit **`thirdParty/thirdparty-config.py`**.

It does **not** try to own the full `*-build.py` workflow; scripts stay in `scripts/` as today.

## Run

```powershell
Set-Location E:\projects\thirdParty\tools\build-wizard
npm install
npm run dev
```

Open `http://localhost:3000`.

Optional: `THIRD_PARTY_REPO_ROOT` if the process cwd is not `tools/build-wizard` (defaults to `../..` from that folder).

## Features

1. **Documentation** — Each package lists `docs.buildGuideMd` (usually `docs/<proj>-build.md`) rendered as Markdown. Optional `docs.extraReadmes` can list more repo-relative paths.
2. **CMake options** — `cmakeOptionDefs` + `cmakeOptions` in `scripts/wizard/<projName>.yaml`: `bool` → checkbox (ON/OFF), `path` / `string` → text field. Each option may have **`help`** (short text, often Chinese) shown **directly above** the control. **Save** writes the YAML and **patches** `scripts/<projName>-build.py` per **`docs/WIZARD-CMAKE-SYNC.md`** (literal `'-DVAR=ON'` / `'-DVAR=OFF'`; string/path RHS must not use variables). Unmatched ids are reported in the UI.
3. **`thirdparty-config.py`** — Page `/thirdparty-config`: load or create the machine-local file, edit in a textarea, **Save** writes `thirdParty/thirdparty-config.py`. If missing, the editor starts from `thirdparty-config.example.py`.
4. **Copy build command** — On each package page: a **复制命令** button copies `python scripts/<projName>-build.py` for running in the terminal.

## Package registration

`source/<projName>/` plus **`scripts/wizard/<projName>.yaml`** (same `projName` as the source folder). Schema: **`schemaVersion: 2`** — see `schema/package.schema.json`.

## Conventions

- Wizard YAML comments / UI copy for developers: English is fine; build docs stay **Chinese** per Cursor Skill **`thirdparty-windows-build`** (§3).
- After changing YAML flags, align `*-build.py` `-D` values when you want builds to match (or automate that separately).
