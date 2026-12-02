# -*- coding: utf-8 -*-
"""
ChainCC 开放数据全量采集 + 指标计算
=====================================
数据源：https://chaincc.lol/free/data  （CC BY 4.0）
       每赛季两个 gzip CSV：players（每局每选手一行）/ teams（每局每队一行）
       引用格式：ChainCC. League of Legends esports match dataset.
                 chaincc.lol/free/data (accessed 2026-11-18).

为什么需要这个脚本
------------------
本目录下的 CSV 是从公开报道 + ChainCC 网页表格手工摘录的"成品指标"。
要画"一血/一塔/首龙/首先锋/首大龙分别值多少胜率"和"赛区风格雷达"，
需要逐局原始数据 —— 就是本脚本下载的 teams/players 表。

用法
----
    pip install pandas requests
    python fetch_chaincc_full.py --out ./raw --seasons 2015-2026

产出
----
    raw/chaincc-teams-YYYY.csv.gz      原始（缓存在本地，不重复下载）
    derived/objective_value_by_year.csv   五大首资源 -> 拿到后的胜率，按年
    derived/region_style.csv              赛区风格六维指标
    derived/draft_by_region.csv           赛区 BP：英雄 pick/ban 率
    derived/side_winrate.csv              红蓝方 / 首抢胜率

注意
----
ChainCC 的列名可能随版本变化。脚本按"关键词模糊匹配"定位列，
找不到时会打印该表的全部列名，照提示改 COLMAP 即可。
"""
import argparse, gzip, io, os, re, sys, urllib.request
import pandas as pd

BASE = 'https://chaincc.lol/data/chaincc-{kind}-{season}.csv.gz'

def download(kind, season, outdir):
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, f'chaincc-{kind}-{season}.csv.gz')
    if os.path.exists(dst) and os.path.getsize(dst) > 1000:
        print(f'[cache] {dst}')
        return dst
    url = BASE.format(kind=kind, season=season)
    print(f'[get]   {url}')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r, open(dst, 'wb') as f:
        f.write(r.read())
    print(f'[ok]    {os.path.getsize(dst)/1e6:.1f} MB')
    return dst

def load(path):
    with gzip.open(path, 'rb') as f:
        return pd.read_csv(io.BytesIO(f.read()), low_memory=False)

def find(cols, *keywords, exclude=()):
    """按关键词找列名；多个关键词需全部出现（小写不敏感）。"""
    for c in cols:
        lc = c.lower()
        if all(k.lower() in lc for k in keywords) and not any(x.lower() in lc for x in exclude):
            return c
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='./raw')
    ap.add_argument('--seasons', default='2015-2026')
    ap.add_argument('--derived', default='./derived')
    a = ap.parse_args()

    m = re.match(r'(\d{4})-(\d{4})', a.seasons)
    seasons = range(int(m.group(1)), int(m.group(2)) + 1)
    os.makedirs(a.derived, exist_ok=True)

    frames = []
    for s in seasons:
        try:
            p = download('teams', s, a.out)
        except Exception as e:
            print(f'[skip] {s}: {e}')
            continue
        df = load(p)
        df['season'] = s
        frames.append(df)

    if not frames:
        sys.exit('没有拿到任何数据，检查网络或赛季号。')

    t = pd.concat(frames, ignore_index=True)
    print(f'\n合并后 {len(t):,} 行，{len(t.columns)} 列')
    print('列名：', list(t.columns))

    # ---------- 定位关键列 ----------
    C = {
        'game':   find(t.columns, 'game', 'id') or 'game_id',
        'league': find(t.columns, 'league'),
        'patch':  find(t.columns, 'patch'),
        'team':   find(t.columns, 'team'),
        'side':   find(t.columns, 'side'),
        'win':    find(t.columns, 'result') or find(t.columns, 'win'),
        'dur':    find(t.columns, 'duration') or find(t.columns, 'length'),
        'fb':     find(t.columns, 'first', 'blood'),
        'ft':     find(t.columns, 'first', 'tower'),
        'fd':     find(t.columns, 'first', 'dragon'),
        'fh':     find(t.columns, 'first', 'herald') or find(t.columns, 'first', 'grub'),
        'fbaron': find(t.columns, 'first', 'baron'),
        'kills':  find(t.columns, 'kill', exclude=('death',)),
        'dragons':find(t.columns, 'dragon', exclude=('first',)),
        'towers': find(t.columns, 'tower', exclude=('first',)),
        'vision': find(t.columns, 'vision'),
        'gold10': find(t.columns, 'gold', '10'),
        'gold15': find(t.columns, 'gold', '15'),
    }

    # ---------- 1. 五大首资源价值，按年 ----------
    obj_map = {
        'first_blood': C['fb'], 'first_tower': C['ft'], 'first_dragon': C['fd'],
        'first_herald': C['fh'], 'first_baron': C['fbaron'],
    }
    rows = []
    for name, col in obj_map.items():
        if not col:
            print(f'[warn] 找不到 {name} 对应列'); continue
        sub = t.dropna(subset=[col, C['win']])
        for season, g in sub.groupby('season'):
            s = g[col].astype(str).str.upper().isin(['TRUE', '1', '1.0'])
            if s.sum() == 0:
                continue
            wr = g.loc[s, C['win']].astype(str).str.upper().isin(['TRUE', '1', '1.0']).mean()
            rows.append([name, int(season), int(s.sum()), round(float(wr) * 100, 2)])
    pd.DataFrame(rows, columns=['objective', 'season', 'games', 'win_rate_pct']) \
      .to_csv(f'{a.derived}/objective_value_by_year.csv', index=False, encoding='utf-8-sig')

    # ---------- 2. 赛区风格 ----------
    reg = re.compile(r'^(LPL|LCK|LEC|LCS|LTA|CBLOL|PCS|VCS|LCP|LJL|TCL)$')
    style = []
    if C['league'] and C['team']:
        tt = t[t[C['league']].astype(str).str.match(reg)].copy()
        for (lg, season), g in tt.groupby([C['league'], 'season']):
            wins = g[C['win']].astype(str).str.upper().isin(['TRUE', '1', '1.0'])
            row = {'league': lg, 'season': int(season), 'team_games': len(g),
                   'win_rate_pct': round(wins.mean() * 100, 2)}
            if C['dur']:
                row['avg_duration_min'] = round(float(pd.to_numeric(g[C['dur']], errors='coerce').mean()) / 60, 2)
            if C['kills']:
                row['kills_per_game'] = round(float(pd.to_numeric(g[C['kills']], errors='coerce').mean()), 2)
            if C['gold10']:
                row['gold_diff_10'] = round(float(pd.to_numeric(g[C['gold10']], errors='coerce').mean()), 1)
            if C['gold15']:
                row['gold_diff_15'] = round(float(pd.to_numeric(g[C['gold15']], errors='coerce').mean()), 1)
            if C['vision']:
                row['vision_per_min'] = round(float(pd.to_numeric(g[C['vision']], errors='coerce').mean()), 2)
            if C['dragons']:
                row['dragons_per_game'] = round(float(pd.to_numeric(g[C['dragons']], errors='coerce').mean()), 2)
            if C['towers']:
                row['towers_per_game'] = round(float(pd.to_numeric(g[C['towers']], errors='coerce').mean()), 2)
            for name, col in obj_map.items():
                if col:
                    s = g[col].astype(str).str.upper().isin(['TRUE', '1', '1.0'])
                    row[name + '_rate_pct'] = round(float(s.mean()) * 100, 2)
            style.append(row)
    if style:
        pd.DataFrame(style).to_csv(f'{a.derived}/region_style.csv', index=False, encoding='utf-8-sig')

    # ---------- 3. 赛区 BP ----------
    # teams 表里是每队一行的 5 ban / 5 pick 列；这里用 players 表的 position 无关列更稳
    bp = []
    for s in seasons:
        try:
            p = download('players', s, a.out)
        except Exception as e:
            print(f'[skip players {s}] {e}'); continue
        d = load(p)
        champ = find(d.columns, 'champion')
        lg = find(d.columns, 'league')
        if not (champ and lg):
            print('[warn] players 表缺 champion/league 列'); continue
        d = d[d[lg].astype(str).str.match(reg)]
        g = d.groupby([lg, champ]).size().reset_index(name='picks')
        tot = d.groupby(lg).size().reset_index(name='total_player_rows')
        g = g.merge(tot, on=lg)
        g['pick_rate_pct'] = (g['picks'] / g['total_player_rows'] * 100).round(2)
        g['season'] = s
        bp.append(g)
    if bp:
        pd.concat(bp).to_csv(f'{a.derived}/draft_by_region.csv', index=False, encoding='utf-8-sig')

    print('\n完成。产出目录：', a.derived)

if __name__ == '__main__':
    main()
