# AI Agents Guide for fifa-17-liga-1-orange

Guidelines and project memory for AI agents (Claude Code, Gemini CLI, Antigravity `agy`, Codex...).
`CLAUDE.md` imports this file. It stays short; details live in `docs/` (read the file that matches the task).

## Context
Mod for FIFA 17 that puts the Romanian Liga 1 Orange 2016/17 in place of the Danish league (14 teams, FIFA 17 league 1).
Data comes from **FIFA 16 with the FRLT V2 patch** and is written into **FIFA 17** by Python scripts and three custom C# CLIs.
The game loads the mod with Frosty. Other game versions are not supported.
The user (Gabarsolon on GitHub) writes Romanian. Repo docs stay in English.

## Documentation index

| File | Read it for |
|---|---|
| `docs/database.md` | tables and rebuild, team ids, squads, lineups, team and Career data, loans, Transfermarkt |
| `docs/assets.md` | kits, hotspots, crests, minifaces, 3D league logo, flags, banners, ad boards |
| `docs/tools.md` | CLIs, launching the game, test projects, releases, the launcher, agyp |
| `docs/translation.md` | the Romanian UI |
| `docs/crashes.md` | crashes already solved, their root causes and how to debug the next one |
| `docs/research.md` | not implemented: commentary, 3D heads, European competitions, HDR and DLSS |

## Machine setup (user's PC)
All paths live in the git-ignored `.env` (template `.env.example`). Never hardcode paths in scripts.
`scripts/Load-Env.ps1` loads it for PowerShell; Python uses `python-dotenv`.

| Item | Location |
|---|---|
| FIFA 17 | `C:\Games\FIFA 17` |
| FIFA 16 + FRLT V2 (data source only, never launched) | `C:\Program Files (x86)\by Decepticon\FIFA 16` (patch: `C:\Users\remus\Downloads\FRLT 16 V2.zip`) |
| Creation Master 16 / DB Master (read-only reference) | `C:\Program Files (x86)\Fifa Master\` |
| Custom CLIs (current builds) | `C:\Users\remus\fifa-tools\` |
| Older CLI builds and decompiled sources (do not delete) | `C:\Users\remus\dnSpy-net-win64\` |
| texconv | `C:\Users\remus\tools\texconv\texconv.exe` |
| Python | 3.12, `requirements.txt` |

## Rules
1. **Documentation:** record only durable facts (user decisions and preferences, traps, root causes, results confirmed in game)
   in the matching file: rules here, details in `docs/`. Update or delete outdated text instead of appending. No session logs;
   git keeps the history.
2. Never edit Frostbite binaries (`.ebx`, `.res`, `.chunk`, `.fbproject`) directly. Use FrostyCmd.
3. Edit the TSV dumps in `db/`, not the `.db` files. Rebuild with DbCli.
4. Prefer extending `scripts/import_team.py` and the modules over scattered one-off scripts.
5. **DB + meta pairing (critical):** whenever `fifa_ng_db.db` or `eng_us.db` is regenerated, inject BOTH the `.db` and its
   `-meta.xml`. A mismatch crashes the game at startup.
6. `CT_TeamName_<fifa17_teamid>` in `LanguageStrings.txt` must come from `TeamName_Abbr15_<id>`.
7. UI legacy assets: crests `data/ui/imgAssets/crest{,16x16,32x32,50x50}/{light,dark}/l<teamid>.dds`; minikits
   `data/ui/imgAssets/kits/j{0,1,2}_<teamid>_0.dds`.
8. Pristine FIFA 17 databases are in `db/original_tables/`.
9. Ask clarifying questions before architecture-changing work.
10. **Squad report after every team import (user rule):** show the kept players (FIFA 16 name, OVR, FIFA 17 slot, jersey) and
    the cut players (name, OVR), plus the Transfermarkt data when available (club today or retired, peak and current value,
    matched name and match score), the applied `Team.player_swaps`, the unmatched players and which cut players look relevant
    today. Do not apply Transfermarkt-based swaps silently: propose, let the user confirm, record them in `player_swaps`.
11. **Think in the past (user rule):** everything is the state at the END of the 2015-16 season, just before 2016/17 starts:
    names, stadiums and capacities, managers, squads, kits, loans, titles and cups. Never today's data, nothing that happened
    later. Examples: CSM Politehnica Iasi (renamed back 2016-07-22); Craiova plays at Stadionul Extensiv; title and cup counts
    end with 2015-16. When searching the web for facts, ask "as of the end of the 2015-16 season" and check the dates.
    Players without a FIFA 16 photo get the generic silhouette; no scraped portraits (copyright, and they show today's player).
12. **Launching the game (user rule):** the agent may start FIFA 17 to test (see `docs/tools.md`), only if `FIFA17.exe` is not
    already running and the user has not said they are busy. Check the process first and say if the launch was skipped.
    The agent cannot see or play the game: results stay unverified until the user reports them.

## Team import workflow
`python scripts/import_team.py <key> [--skip-db] [--skip-assets] [--skip-frosty] [--fresh] [--no-ro]`, keys in
`scripts/constants.py` (`liga1orange_teams`).

1. Add the team to `liga1orange_teams` (FIFA 17 id of a Danish team, FIFA 16 id, foundation year, city).
2. The script writes the TSVs (players, names, formation, lineup, team data), exports kits, crests and photos from FIFA 16,
   validates, rebuilds the databases and injects everything into `Liga1Orange.test.fbproject` (cumulative).
3. Use `--skip-db` when the TSVs already contain the team (a second DB run appends duplicate data).
4. Show the squad report (rule 10). The user tests in game (Kick-Off, then Career with a save); only then copy the test
   project over `Liga1Orange.fbproject`.

## Traps (each one cost a debugging session)
- **Never write the `stadiumassignments` table:** with rows in it the game crashes when a Career is saved.
- **Do not add squad members as new players** (ids above 236210, more team links): same crash. Reuse ids (`docs/database.md`).
- A table or column FIFA 17 ships empty or unused is a risk; test a Career save after adding new kinds of data.
- Check the meta ranges (`rangehigh`, `depth`) of every column a script writes: name ids above 29999 give empty names.
- Build databases on top of the project's own databases, not the pristine files (they miss manual edits, e.g. the league row).
- Pass ABSOLUTE project paths to FrostyCmd and run it from its own folder; a relative path silently reads the base game.
- `FrostyCmd ... launch <pack>` runs with zero mods and rebuilds the pack empty. Use `launch-project` or `apply-mods`.
- Frosty cannot add new legacy files: `import-legacy` of an unknown name does nothing but logs "Injected".
- The `db/*.txt` dumps are UTF-16LE without BOM.
- After a `drop`, `reset_index(drop=True)` before `df.loc[len(df)] = row`, or an existing row is overwritten.
- Crop and zoom screenshots before judging text in them.

## Current state
- Releases v0.4.0 to v0.5.2 (maybe earlier ones too) crash when a Career is saved (`stadiumassignments`; fixed in the
  repository, not released yet).
- Full FIFA 16 squads with reused ids are the chosen variant (user, 2026-12-05): a Career save works, and
  `Liga1Orange.fbproject` now holds them. Not released yet.
- Not yet confirmed by the user in game: fan flags, Career data, small league logo, national team duplicates, kit name
  hotspots of Gaz Metan, the 2015-16 standings.

## Repository
The GitHub repo is **public** (user's decision, knowing that it holds EA game data and that older commits carry a personal
email). Use `78847479+Gabarsolon@users.noreply.github.com` as `git config user.email`. `.env` is not tracked. Commit and release only when asked.
