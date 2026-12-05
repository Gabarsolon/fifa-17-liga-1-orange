"""Issue #25, second try: full FIFA 16 squads where the extra players reuse ids of foreign reserves (no id above 236210).

python scripts/reuse_extra_ids.py [--dest <abs .fbproject>] [--dry-run]

Applies `add_extra_players(reuse_ids=True)` + lineup/roles/jersey/dedupe steps to all 14 teams on the current TSVs, checks that
no player becomes a Career free agent, writes the TSVs, rebuilds `fifa_ng_db` on top of the project's own DB and injects it plus the
minifaces of the squad into a COPY of `Liga1Orange.test.fbproject` (default `Liga1Orange.reuse.test.fbproject`, git-ignored).
The donor of an extra player is a reserve of a big foreign squad with only one team link (never a national team player) and a
miniface file (`db_operations.pick_donor_player`). Backup of the TSVs: `db/_before_reuse/` is NOT made, use git.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT, '.env'))
import db_operations as d
import import_team as it
import pandas as pd
from constants import liga1orange_teams


def pristine_links():
    """teamplayerlinks of the pristine FIFA 17 database (DbCli export)."""
    out = os.path.join(tempfile.mkdtemp(), 'tpl.txt')
    subprocess.run([os.environ['DBCLI_PATH'], 'export-table', os.path.join(ROOT, 'db', 'original_tables', 'fifa_ng_db.og.DB'),
                    os.path.join(ROOT, 'db', 'original_tables', 'fifa_ng_db-meta.og.XML'), 'teamplayerlinks', out],
                   check=True, capture_output=True)
    return pd.read_csv(out, sep='\t', encoding='utf-16le')


def free_agent_report(before):
    """Players that would be free agents in a Career: no club link at all (only national team / Free Agents pool / nothing) now
    but a club link in the pristine DB. Returns the list of ids."""
    national = set(pd.read_csv(os.path.join(ROOT, 'db', 'reference', 'teamnationlinks.txt'), sep='\t', encoding='utf-16le').teamid)
    nonclub = national | {d.FREE_AGENTS_TEAMID}

    def club_players(links):
        return set(links[~links.teamid.isin(nonclub)].playerid)

    lost = club_players(before) - club_players(d.teamplayerlinks_df)
    # a lost club player is fine when he was only replaced by another row of the same person (our own club copy): compare by id
    return sorted(int(p) for p in lost)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dest', default=os.path.join(ROOT, 'Liga1Orange.reuse.test.fbproject'))
    ap.add_argument('--dry-run', action='store_true', help='compute and report only, write nothing')
    ap.add_argument('--only', help='comma separated team keys: only these teams get extra players (bisecting the Career save crash)')
    ap.add_argument('--limit', type=int, help='at most N extra players per team (bisecting)')
    a = ap.parse_args()
    only = set(a.only.split(',')) if a.only else None
    teams = {k: t for k, t in liga1orange_teams.items() if only is None or k in only}

    before = pristine_links()
    total = 0
    for key, team in teams.items():
        n_before = int((d.teamplayerlinks_df.teamid == team.teamid_fifa17).sum())
        added = d.add_extra_players(team.teamid_fifa17, team.teamid_fifa16, reuse_ids=True, limit=a.limit)
        d.dedupe_jersey_numbers(team.teamid_fifa17)
        d.port_lineup_and_roles(team.teamid_fifa17, team.teamid_fifa16)
        total += len(added)
        print(f'{key}: squad {n_before} -> {int((d.teamplayerlinks_df.teamid == team.teamid_fifa17).sum())}, reused ids {added}')
    d.dedupe_players()
    print('extra players placed:', total)
    over = int((d.teamplayerlinks_df.playerid > d.ORIGINAL_MAX_PLAYERID).sum())
    print('links with id above 236210:', over)
    lost = free_agent_report(before)
    print('club players of the pristine DB that now have NO club link:', len(lost))
    if lost:
        names = dict(zip(d.playernames_df.nameid, d.playernames_df.name))
        info = d.players_df.set_index('playerid')
        for p in lost[:80]:
            r = info.loc[p]
            print('  ', p, names.get(r.firstnameid, ''), names.get(r.lastnameid, ''), 'OVR', r.overallrating)
    if a.dry_run:
        return
    d.save_tsv()
    shutil.copy2(it.TEST_PROJECT, a.dest)
    it.TEST_PROJECT = a.dest
    with tempfile.TemporaryDirectory() as b:
        base = it.export_base_dbs(b)
        dbs = it.rebuild_dbs(base)
        for t, f in (('data/db/fifa_ng_db.db', dbs[0]), ('data/db/fifa_ng_db-meta.xml', dbs[1])):
            it.frosty_cmd('import-legacy', a.dest, t, f)
    for key, team in teams.items():
        if key == 'fcsb' and not os.path.isdir(os.path.join(ROOT, 'assets', 'teams', key)):
            pass
        heads = it.build_minifaces(key, team)
        for dds in sorted(glob.glob(os.path.join(heads, 'p*.dds'))):
            it.frosty_cmd('import-legacy', a.dest, f'data/ui/imgAssets/heads/{os.path.basename(dds)}', dds)
    print('ready:', a.dest)


if __name__ == '__main__':
    main()
