# Database

## Tables and rebuild
- `db/*.txt` are TSV dumps (UTF-16LE, no BOM) of the tables the mod changes; `import_team.FIFA_TABLES` lists them. FIFA 16
  copies are in `db/fifa-16/`.
- `import_team.rebuild_dbs` exports `fifa_ng_db.db`, `eng_us.db` and their meta XMLs from the project, imports the TSVs on top
  with DbCli and writes `db/fifa_ng_db.DB` / `db/eng_us.DB`. The project's databases are the base because they hold manual
  edits found in no TSV: the `leagues` row (league 1 = "Romania Liga 1 Orange", `countryid` 39) and one `career_lastnames` row.
- A project built on the original database shows the league under Denmark. That is expected in such a test build.
- DbCli import of a header-only TSV empties the table.
- Meta limits to check before writing: `nameid` <= 29999, `playerid` and `artificialkey` <= 300000, `position` <= 33.

## Teams
Liga 1 is `leagueid` 83 in FIFA 16/FRLT and takes over FIFA 17 league 1 (Danish Superliga).

| Key | Club | FIFA 17 slot | FIFA 16 id |
|---|---|---|---|
| fcsb | FCSB (Steaua) | 269 | 106000 |
| astra | Astra | 270 | 130026 |
| cfr | CFR | 271 | 130023 |
| viitorul | Viitorul | 272 | 130024 |
| craiova | CS U Craiova | 819 | 130021 |
| dinamo | Dinamo | 820 | 130027 |
| poli | ACS Poli Timisoara | 1443 | 130022 |
| botosani | FC Botosani | 1445 (Esbjerg) | 130020 |
| pandurii | Pandurii | 1446 (Horsens) | 130025 |
| poli_iasi | Poli Iasi | 1447 (SonderjyskE) | 130028 |
| voluntari | FC Voluntari | 1516 (Midtjylland) | 130030 |
| chiajna | Concordia Chiajna | 1786 (Randers) | 130031 |
| gazmetan | Gaz Metan | 1788 (Nordsjaelland) | 130039 |
| asa | ASA Targu Mures | 15001 (Lyngby) | 130067 |

`foundation_year` is not in FIFA 16: it was taken from Wikipedia for the club entity that played 2016/17 (user confirmed
Poli Iasi 2010). Short names follow rule 11 (`Poli Iași`, not `CSMS Iași`); FCSB's `CT_TeamName` stays "Steaua".

## Players
- **Selection:** the FIFA 16 squad sorted by overall rating fills the FIFA 17 slots of the replaced team; players are paired
  with FIFA 16 by name, then by identical rating, birth date, height, weight and position (`pairs_by_identity`).
- **User's intent for squad choices:** prefer players who stayed relevant after the season, not only 2016 OVR.
  `Team.player_swaps = [(out_f16_id, in_f16_id)]` hands a slot over (`apply_player_swaps`); the incoming player takes the
  jersey number. Applied: Poli (Mailat for Vasi), Botosani, Gaz Metan.
- **Copied:** names, attributes, jersey numbers (only `jerseynumber` of `teamplayerlinks`, not `artificialkey` or `position`;
  duplicates get the lowest free number).
- **Generic heads:** `headclasscode` 1 and `hashighqualityhead` 0 are forced; FIFA 16 head flags point at assets FIFA 17 lacks.
- **Names:** `insert_name_into_playernames_df` reuses an existing row with the same text and refuses ids above 29999
  (`compact_playernames`; about 950 new names are left).

### Full squads (issue #25)
`add_extra_players` gives every FIFA 16 squad member without a slot a `players` row, a `teamplayerlinks` row (`position` 29
until the lineup port) and the FIFA 16 jersey number. Squads have 25-32 players (62 extras); FIFA 17 itself has clubs with 33.
- `constants.REUSE_IDS_FOR_EXTRA_PLAYERS` (user's choice): the extra takes over the id and row of a donor (a reserve of a
  foreign squad of 30+, only one team link, no national team or Free Agents pool, id <= 236210, with a miniface file), so the
  extra gets a FIFA 16 photo and nobody becomes a Career free agent. The donor leaves their club.
- `constants.ADD_EXTRA_PLAYERS` (new ids from 236211) **crashes the game**, keep it False: tested again on 2026-12-05 with
  `stadiumassignments` empty, same assertion as the Career save crash.
- `scripts/reuse_extra_ids.py [--only keys] [--limit n] [--dry-run] [--dest project]` applies the reuse variant and builds
  `Liga1Orange.reuse.test.fbproject`.
- History of the Career save crash: see `crashes.md`.

## Formations and lineups
- `formationfullnameid` is the id of the string `Formation_FullName_<id>` (3 = 4-2-3-1 Wide, 17 = 4-3-3 Flat, 11 = 4-4-2),
  not a `formationid`. `formations.formationid` is unique (1..739 in FIFA 17): never copy it from FIFA 16.
- `default_teamsheets.playerid0..10` = starting XI in formation order, `position0..10` = role of each slot (0 GK, 3 RB, 4 RCB,
  25 ST, 27 LW), `playerid11..` = bench, `-1` padding up to index 41, 42..51 = 0. `teamplayerlinks.position` of a starter
  equals the role of the slot; reserves are 28/29. One goalkeeper, at position 0.
- `port_lineup_and_roles` copies positions, lineup, captain and set-piece takers, translating FIFA 16 ids; a cut starter is
  replaced by the closest kept player.

## Team data (issue #26, `port_team_extras`)
- Ratings are computed from the imported XI with a linear fit on untouched FIFA 17 teams (FIFA 16 has the default 50 for 12
  of the 14 teams).
- Copied from FIFA 16: `transferbudget`, `latitude`, `longitude`, `utcoffset`, `adboardid`, tactics. Prestige is refitted
  (0-20 in FIFA 16, 0-10 in FIFA 17).
- Rivals come from `teams.rivalteam` (FIFA 16 has no `rivals` rows); one type-0 row per team (`rivaltype, teamid2, teamid1`).
- Manager: first name and surname only.
- Stadium: `teamstadiumlinks` takes the FIFA 16 stadium id when it exists in FIFA 17. **Custom stadium names are not
  written** (`stadiumassignments` must stay empty).
- League row: season columns from FIFA 16 (no matches played); `normalize_league_table` writes the real 2015-16 order
  (`LEAGUE_TABLE_2015_16`: Astra, Steaua, Pandurii, Dinamo, Viitorul, ASA, Poli Iasi, Craiova, CFR, Botosani, Chiajna,
  Voluntari, Poli Timisoara, Gaz Metan in the relegated Petrolul's place). Cup 2015-16: CFR, finalist Dinamo.
- Also copied: `teamcolor*`, `foundationyear`; kit `*color*` columns; number colours (`apply_fifa16_number_colors`,
  palette index to RGB, pipeline teams only).
- Not ported (ids differ between the games, tune by eye): kit font and collar types, name layout and placement codes,
  `hasadvertisingkit`, extra kit rows, `balltype`, `jerseytype`, `trait1`, `personalityid`, body and suit columns.

## Career data
- `port_career_team_columns`: club worth and popularity fitted from ratings, `profitability` 6, `youthdevelopment` 5, and
  real titles, cups and capacities at the end of 2015-16 from `constants.TEAM_FACTS`. Poli Timisoara's 2 cups and the
  Severin capacity 20054 were confirmed by the user.
- `clean_career_leftovers` removes `previousteam` and `player_grudgelove` rows that named our slots.
- Strings: cup trophy "Cupa României", city names, league ball name.
- Loans (issue #20, `port_loans`): `playerloans(teamidloanedfrom, playerid, loandateend)`; only loans whose player is in a
  Liga 1 squad can be ported; stale rows of the Danish league are removed.
- `dedupe_players` (issue #28): players with the same name and birth date as ours are merged: national team rows point at our
  id, the Free Agents row and the copy at a foreign club are removed.
- Seen but unchanged: "Denmark League 2" and its Danish clubs, commentary ids of the Danish club names.

## Transfermarkt (rule 10)
`python scripts/tm_report.py <key> <club_slug> <club_id> [--cut-only] [--sleep 6]`. The site answers 403 after many fast
requests, so keep the sleep. Fallback: ask agyp to search the web.
Swap policy used when the user said not to ask: swap a cut player in only if the peak value is at least 2x and 500k EUR above
the weakest kept players (or a real top-flight career), at most 2 per team.

| Key | Slug | Club id |
|---|---|---|
| poli | ACS Poli Timisoara (2012-2021) | 36590 |
| botosani | `fc-botosani` | 8818 |
| poli_iasi | `acsm-politehnica-iasi` | 33966 |
| voluntari | `fc-voluntari` | 40843 |
| chiajna | `concordia-chiajna` | 15945 |
| gazmetan | `gaz-metan-medias` | 8104 |
| pandurii | `pandurii-targu-jiu` | 8715 |

## Checks
`python scripts/validate.py` (keys, links, formation ids, texture sizes); `python scripts/audit_teams.py` (teams against
FIFA 16 and their assets in a project).
