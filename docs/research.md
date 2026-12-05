# Research (not implemented)

## Romanian commentary (issues #2, #3)
FIFA 17 PC uses EAOpus (codec 0xC), not layered EALayer3: Opus packets in EA blocks (`vgmstream` `src/meta/ea_eaac.c`).
Commentary lines are `LocalizedWaveAsset` EBX with a data chunk (48 kHz mono; block `0x48` header, `0x44` data), about 5,900
per language; there is no Romanian folder. Needed: transcripts of the English lines, Romanian audio (own recordings or a TTS
voice, no cloning of the commentators), an EA block writer (libopus), and overwriting an existing language such as `pol_pl`.
First step: decode a few chunks with `vgmstream-cli`.

## Custom 3D heads (issue #21)
Only 6 Liga 1 players have an own head in FIFA 16 (Adrian Popa, Pintilii, Enache, Sanmartean, Gnohere, Iorga). FIFA 16:
`data/sceneassets/heads/head_<id>_0.rx3`, face and hair textures. FIFA 17 heads are per-player Frostbite assets
(`content/character/player/...`, mesh with 3157 head and 132 eye vertices). Open: matching vertex order, creating new assets
headless, bundle registration. Suggested spike: Adrian Popa only.

## European competitions
- No UEFA coefficients; qualification is in `dlc/dlc_FootballCompEng/.../compdata/tasks.txt` and
  `compobj/settings/advancement/initteams.txt` (league 1 = node 353, cup = 335). Group pots sort by squad rating.
- Rules of league 1 (unchanged): 1st Champions League groups, 2nd play-off, cup winner Europa League groups, 3rd-5th Europa
  League qualifying.
- Real 2016-17: Astra and Steaua entered CL Q3, Pandurii and Viitorul EL Q3, Poli Iasi EL Q2. The engine cannot reproduce it.
- The season-1 seed in `initteams.txt` (`scripts/euro_qualification.py`) had no effect in a new Career; the user said to
  leave it.
- Fixed real group stage (`scripts/euro_groups.py`, `db/reference/euro_groups_2016_17.json`): only possible every season, not
  just the first; the user rejected it. Experiment, not applied.

## HDR and DLSS for FIFA 17 (asked 2026-12-05, only a first look)
- RenoDX (HDR add-ons on ReShade, 6.8.0+ with full add-on support): no FIFA add-on in the parts of its mod list that were
  read; it has add-ons for other Frostbite D3D11 games (Dragon Age Inquisition, Need for Speed 2016). A new game needs its
  own add-on (`renodx-devkit`, guides in the RenoDX repository).
- DLSS/DLAA: the user's own add-ons (`Gabarsolon/dlss-addons`, including Need for Speed 2015, also Frostbite D3D11) are the
  starting point. They need the game's colour, depth and motion vectors; whether FIFA 17 renders usable motion vectors during
  play has not been checked (a frame capture is the first step).

## Other ideas
- Second division and other Danish leftovers (see `database.md`).
- Screenshot QA: scripted Kick-Off walk-through with a virtual gamepad.
