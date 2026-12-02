# -*- coding: utf-8 -*-
"""
生成 15/16/17 三张「前期资源价值」表（选题第 2 条）。

数据源：raw/teams-YYYY.csv.gz（ChainCC Open Data, CC BY 4.0）
口径：按「本方是否拿到该首个目标」分组，统计该组最终胜率；基线 50%，gain_pp = 胜率 - 50。
      firstblood/firsttower/firstdragon/firstherald/firstbaron 为 bool，每局恰好一队为 True。

用法：python _build_objectives.py
"""
import glob
import pandas as pd

OBJ = [
    ('firstblood', '一血'),
    ('firsttower', '一塔'),
    ('firstdragon', '首龙'),
    ('firstherald', '首先锋'),
    ('firstbaron', '首大龙'),
]
MIN_N = 20  # 样本太小的切片丢弃

LEAGUES = [
    ('LPL', 'LPL 中国'), ('LCK', 'LCK 韩国'), ('LEC', 'LEC 欧洲'), ('LCS', 'LCS 北美'),
    ('CBLOL', 'CBLOL 巴西'), ('VCS', 'VCS 越南'), ('LCP', 'LCP 亚太'), ('WLDs', 'S16 世界赛'),
]
COLS = ['game_id', 'league', 'year', 'result'] + [k for k, _ in OBJ]


def load():
    files = sorted(glob.glob('raw/teams-*.csv.gz'))
    if not files:
        raise SystemExit('raw/ 下没有 teams-*.csv.gz，先下载：\n'
                         '  curl -O https://chaincc.lol/data/chaincc-teams-2026.csv.gz')
    return pd.concat([pd.read_csv(f, usecols=COLS) for f in files], ignore_index=True)


def agg(g):
    out = []
    for k, cn in OBJ:
        s = g[g[k] == True]  # noqa: E712
        if len(s) < MIN_N:
            continue
        w = 100 * s['result'].mean()
        out.append(dict(objective=k, objective_cn=cn, n=int(len(s)),
                        win_rate_pct=round(w, 1), gain_pp=round(w - 50, 1)))
    return out


def main():
    df = load()
    print('团队记录 %d 行 / %d 个赛季' % (len(df), df['year'].nunique()))

    rows = []
    for y, g in df.groupby('year'):
        for r in agg(g):
            r['year'] = int(y)
            rows.append(r)
    d15 = pd.DataFrame(rows)[['year', 'objective', 'objective_cn', 'n', 'win_rate_pct', 'gain_pp']]
    d15.to_csv('data/15_objective_value_by_year.csv', index=False, encoding='utf-8-sig')

    rows = []
    for code, cn in LEAGUES:
        for r in agg(df[(df.year == 2026) & (df.league == code)]):
            r['league'], r['league_cn'] = code, cn
            rows.append(r)
    d16 = pd.DataFrame(rows)[['league', 'league_cn', 'objective', 'objective_cn', 'n', 'win_rate_pct', 'gain_pp']]
    d16.to_csv('data/16_objective_value_by_league_2026.csv', index=False, encoding='utf-8-sig')

    rows = []
    for y, g in df[df.league == 'WLDs'].groupby('year'):
        for r in agg(g):
            r['year'] = int(y)
            rows.append(r)
    d17 = pd.DataFrame(rows)[['year', 'objective', 'objective_cn', 'n', 'win_rate_pct', 'gain_pp']]
    d17.to_csv('data/17_objective_value_worlds_by_year.csv', index=False, encoding='utf-8-sig')

    print('15: %d 行 / 16: %d 行 / 17: %d 行' % (len(d15), len(d16), len(d17)))
    print(d16.pivot(index='objective_cn', columns='league_cn', values='win_rate_pct').to_string())


if __name__ == '__main__':
    main()
