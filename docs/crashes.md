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
- **Two triggers, same assertion.** First: rows in `stadiumassignments` (14 Romanian custom stadium names written by `port_team_extras`). FIFA 17 ships
  that table empty. Emptying only that table in v0.5.2 let the Career save (one test).
- **Fix:** the pipeline no longer writes the table; `db/stadiumassignments.txt` is header-only.
- **Affected:** releases up to v0.5.2 (v0.4.0 and later for certain).
- **Second trigger:** extra squad members as new players. With the table empty, reused ids save fine; new ids 236211-236272
  crash (one test; user did not say at which screen). The two builds have the same `players` rows, maximum player id and
  maximum `artificialkey`; they differ in linked ids above 236210 (62 against 0) and in the number of team links (19059
  against 18997, original 19008). Which of the two matters is not isolated; one new-id extra would tell (18998 links).
- Without the table fix the game crashed with or without extras, which first looked like the extras were innocent.
- Dump analysis had pointed to `ActionPrepareSave` -> `DataController::WriteTeamPlayersLinks` -> a string list. The strings there
  ("too many player max %d") may relate to the second trigger; unproven.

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
