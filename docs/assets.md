# Assets

Per team: `assets/teams/<key>/f16_raw` (CmCli export), `final` (FIFA 17 names) and `heads` are generated and git-ignored.
The first six teams (FCSB, Astra, CFR, Viitorul, Craiova, Dinamo) were done by hand; their `.psd` files are in
`assets/teams/fcsb`.

## Kit textures
FIFA 16 layout: `tex_0` 256x256 (minikit), `tex_1` jersey colour 1024x1024, `tex_2` 512x512 data map, `tex_3` 1024x512 colour
atlas (socks on top, shorts below), `tex_4` 512x256 data map.
FIFA 17 wants: jersey 1024x1024, shorts 1024x512, socks 512x256.
- Socks are a crop of the `tex_3` atlas (`scripts/kit_textures.py`, default box 208,12,820,186). The box depends on the kit
  template (CFR fits 244,0,784,150): check the result visually.
- DDS (`scripts/ConvertPNGsToDDS.ps1`): colour textures BC3 sRGB; `*_coeff` and `*_normal` BC1 linear; full mip chains.
- Only `_color` comes from FIFA 16. The Danish `_normal` and `_coeff` maps would emboss the old sponsor prints, so
  `scripts/kit_flat_maps.py` writes flat maps (normal: jersey 127,130,0, shorts 128,128,0, socks 128,127,0; coeff: jersey
  116,52,0, shorts 114,47,0, socks 101,18,0). `scripts/apply_flat_maps.py` applies them to an existing project. Trade-off: the fabric weave is lost.
- Kits live in `content/character/kit/<family>/<club>_<id>/{home_0_0,away_1_0,goalie_home_2_0}`; `import-team <f16id> <f17id>`
  maps the names. A warning about `crest_<id>_3_0_color` is harmless.

## Kit hotspots (number, name, crest positions)
`PlayerHotspotDataAsset` `.../hotspots_<id>_<k>_0` holds UV rectangles. The user tuned them by hand for FCSB, Astra,
Viitorul, Craiova, Dinamo. Pattern: the name box is about 0.182 x 0.033, centred at x 0.5, directly above or below the number,
wherever the shirt art is clean (the sponsor print decides, not `jerseybacknameplacementcode`).
`scripts/fix_hotspots.py <team>` moves the name above the number when the art under the default place is busy (needed only
for Gaz Metan). Number nudges and shorts numbers are not automated.

## Crests, minikits, minifaces
- Paths: rule 7 in `AGENTS.md`. CmCli's 256x256 crest export is `team_<id>_crest_standard.png`.
- Minifaces: `data/ui/imgAssets/heads/p<FIFA17 id>.dds`, 128x128 DXT5, one mip, from FIFA 16 `heads/p<FIFA16 id>.dds`.
- Frosty cannot add legacy files: a player id without an existing file shows the game's fallback. The files that exist are
  listed in `db/reference/legacy_dump.txt`.
- No FIFA 16 photo: the silhouette `assets/generic/notfound_head.png` (automatic). Hand-made faces go in
  `assets/teams/<key>/heads_custom/p<FIFA17 id>.png`.

## 3D league logo (issue #5, confirmed in game)
`python scripts/import_league_logo.py` (needs `FROSTYMESHCLI_PATH` and `requirements-league-logo.txt`).
`league_logo_mesh.py` builds layered geometry from `assets/league/Liga_I_logo_hires.png` (white base, raised colour layers,
UVs into a 64x64 palette texture replacing `leaguelogo_1_color`); a single textured slab looked blurry.
Asset: `content/character/leaguelogo/denmark_1/leaguelogo_1_mesh`.
Frosty's `MeshSet` writer drops 24 bytes per section for FIFA 17 (three missing pointers), which corrupts every imported
mesh; FrostyMeshCli compiles a patched copy.

## Small league logo
`data/ui/imgAssets/leagueLogos_tiny/{dark,light}/l1.dds`, 200x64 DXT5, one mip (Career "Clasamente" tile).

## Fan flags and banners (issue #22)
`scripts/fan_flags.py <team>` (skipped for FCSB, which has hand-made art) draws from the crest palette:
- `content/worlds/flag/textures/flag_<id>/flag_<id>_<k>_color`, k = 0..3, 512x256 BC1.
- `content/worlds/banner/textures/banner_<id>/banner_<id>_color`, 1024x512 atlas, 4x4 tiles of 256x128 (row 0: the 4 flags,
  rows 1-2: eight more designs, row 3: two scarves of 512x128).

## Stadium ad boards (confirmed in game)
One atlas per league: `content/worlds/adboard/textures/denmark_1/adboard_1_color` (1024x2048 BC1, 16 stripes of 128 px).
`scripts/league_adboards.py` takes the Romanian sponsor boards of FRLT
(`data/sceneassets/adboard/specificadboard_0_83_0_0.rx3`: 512x1024 DXT1, mip 0 at `raw[-349544:-349544+262144]`) and scales
them 2x. `--own` draws the older Liga 1 logo version.
- The FRLT stripes are wrapped (x 404-512 holds the start of each board): `unwrap_frlt` rolls them by 108 px and shifts that
  piece 4 px down.
- The per-team FRLT boards of the 14 clubs are identical to the league board. FIFA 17 has per-team atlases only for some
  English clubs and Bayern, and new ones cannot be created.
- The boards show real brand logos.
