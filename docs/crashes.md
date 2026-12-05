# Crashes: root causes and debugging

## How to debug the next one
1. **Bisect in game**, one change per project copy. Order that worked: vanilla (empty project), original database in the mod
   project, then one table at a time. One test per step is weak evidence: say so, and repeat a surprising "it works".
2. Crash dumps: `Documents/FIFA 17/Temp/CrashDump_*.dmp` (minidumps). The exception stream gives code and address; comparing
   the address and stack of two dumps tells whether it is the same crash.
3. `FIFA17.exe` is protected by Denuvo: code is encrypted on disk, so static analysis only sees what a dump captured.
4. A crash at startup usually shows within about 5 s of the process appearing.

## Career save crash (solved 2026-12-05)
- **Symptom:** exception `0x80000003` at `FIFA17.exe+0x8170438` right after the `Career...` file is written. Kick-Off works.
- **Root cause:** rows in `stadiumassignments` (14 Romanian custom stadium names written by `port_team_extras`). FIFA 17 ships
  that table empty. Emptying only that table in v0.5.2 let the Career save (one test).
- **Fix:** the pipeline no longer writes the table; `db/stadiumassignments.txt` is header-only.
- **Affected:** releases up to v0.5.2 (v0.4.0 and later for certain).
- **Wrong turn:** the 62 extra players were blamed first and removed in v0.5.1, from a single test. They were innocent: the
  game crashed without them, with new ids and with reused ids. Why one v0.5.1 save worked is unknown.
- Dump analysis had pointed to `ActionPrepareSave` -> `DataController::WriteTeamPlayersLinks` -> a string list; the team-link
  strings there ("too many player max %d") were a red herring.

## Startup crash: broken DbCli writer (solved)
Even an unchanged export/import crashed (0xC0000005). The decompiled `FifaLibrary14` wrote 4 bytes instead of 1 for string
terminators and 8 instead of 3 for padding, so every table grew by 5 bytes. A correct roundtrip keeps the exact file size.
Fixed in `DbMasterCli`, branch `audit-and-bh`.

## Data bugs found while chasing the startup crash (fixed; not proven to crash on their own)
- Duplicate primary key: `formations.formationid` copied from FIFA 16.
- Wrong kit mapping: FIFA 16 `tex_3` is the socks+shorts atlas, not the socks (see `assets.md`).

## Other
- A mismatched `.db` and `-meta.xml` pair crashes silently at startup (rule 5).
- An early exit with code -6 after 4 s was an environment problem on this PC that the user fixed (cause unknown).
