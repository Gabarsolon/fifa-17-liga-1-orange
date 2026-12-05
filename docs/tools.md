# Tools, testing and releases

## Custom CLIs
Repos: `Gabarsolon/CreationMaster16Cli`, `DbMasterCli`, `FrostyCLI` (public). Local branch `audit-and-bh`, not pushed.
- **CmCli** (`CMCLI_PATH`): `export-kit|export-crests|export-player <db> <xml> <fifa_dir> <id> <out_dir>`, `export-photo`
  (exit code 2 = no photo), `regenerate-bh <fifa_dir_or_big>` (writes `.bh.bak`). It loads every FifaLibrary list except
  tournaments, because the full load crashes on FRLT. Build: `dotnet build -c Debug -p:Platform=AnyCPU` in `CmCli/`.
- **DbCli** (`DBCLI_PATH`): `import-all <db> <xml> <tsv_dir> <out>`, `import-table <db> <xml> <table> <tsv> <out>`,
  `export-table <db> <xml> <table> <tsv>`, `export-all`.
- **FrostyCmd** (`FROSTYCLI_PATH`): `FrostyCmd.exe FIFA17 <command>`: `create-project`, `project-info`,
  `import-legacy|export-legacy <project> <asset> <file>`, `import-team <old> <new> <dir> <project>`, `export-asset`,
  `list-assets`, `build-mod`, `apply-mods <pack> <mod>`, `launch-project <project>`. Needs `FIFA17_DIR`; run from its own
  folder with absolute paths.
- **FrostyMeshCli** (`FROSTYMESHCLI_PATH`, local only because it compiles GPL Frosty sources): `export-mesh`, `import-mesh`,
  `mesh-info`, `dump-ebx`, `export-texture <name> <out.dds> [project]`, `set-vec4`. Build:
  `dotnet build FrostyMeshCli.csproj -c "Developer - Debug" -p:Platform=x64`.

No Frosty Editor or Frosty Mod Manager GUI is installed on this PC.

## Launching the game (rule 12)
```powershell
if (Get-Process FIFA17 -ErrorAction SilentlyContinue) { 'RUNNING'; return }   # say so; nothing was launched
$env:FIFA17_DIR = 'C:\Games\FIFA 17'
Set-Location <folder of FrostyCmd.exe>
.\FrostyCmd.exe FIFA17 launch-project <absolute .fbproject>
```
It builds the mod pack (`ModData\Editor` in the game folder) and starts `FIFA17.exe` after about 10 s. The command returning does not mean the game exited, and
while a game is running a new launch does nothing useful: the user closes it first.
- A vanilla control run: `create-project` an empty project and `launch-project` it.
- No injector is needed: Frosty copies its own `ThirdParty\CryptBase.dll` into the game folder on the first apply.
- When the game asks, offline, whether to continue a Career with the default squads, the answer is yes (they are the mod's).
- Frosty builds `Caches/fifa17.cache` once (about 4 minutes) and reuses it.

## Test projects
- `Liga1Orange.fbproject`: the real mod. Back it up or work on a copy before writing.
- `Liga1Orange.test.fbproject`: cumulative work copy used by `import_team.py` (`--fresh` resets it to the baseline,
  `git show 00ac879:Liga1Orange.fbproject`).
- `*.test.fbproject` is git-ignored. Make one per experiment or bisect step.
- Importing minifaces starts Frosty once per file, so it takes minutes.

## Releases
`FrostyCmd FIFA17 build-mod ... "Liga 1 Orange 16/17" Gabarsolon Gameplay <version>` into the git-ignored `releases/`, then
`pwsh scripts/package_launcher.ps1 -Mod releases\Liga1Orange-v<version>.fbmod` and a GitHub release with both files.
Release only when the user asks. Releases were tested with our executor, not with the stock Frosty Mod Manager or on another PC.

## Launcher (`launcher/`, issue #27)
WPF, .NET Framework 4.8, Romanian UI, requires administrator (Frosty creates a symlink). Plays the mod with `apply-mods`,
checks GitHub Releases for updates. Build: `dotnet build launcher\Liga1OrangeLauncher.csproj -c Release`. `--play` starts the
game after the checks; `-p:RequireAdmin=false` builds a UI-test version; settings and logs are in
`%AppData%\Liga1OrangeLauncher`. Frosty is GPL-3: the zip carries the source links.
Traps already fixed:
- Downloaded zips carry the Mark of the Web and .NET refuses to load the assemblies: `loadFromRemoteSources` in
  `FrostyCmd.exe.config` and the launcher unblocks `tools\` and `mods\`. Test packages from a marked copy.
- Frosty prints tens of thousands of lines on the first run: filter on the worker thread and batch UI updates.
- An incremental build can keep the old manifest: the packaging script deletes `obj`/`bin` and checks `requireAdministrator`.
- Two cache builders must not run at once (single instance, and Play refuses while `FrostyCmd.exe` runs).

## agyp (Antigravity headless)
`agyp <profile> --dangerously-skip-permissions -p "<prompt>"`, profiles `remus` and `gabar`. They share one global login:
a profile refuses to start while `agy` runs with the other one, and both can run out of quota. `opencode run` needs
`stdin=DEVNULL` or it hangs.
