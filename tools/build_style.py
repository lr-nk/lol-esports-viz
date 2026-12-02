# -*- coding: utf-8 -*-
"""
生成 18_region_style_yearly.csv：赛区真实打法指标（2020–2026）。

指标（全部为「绝对值」，非零和，可跨赛区直接比）：
  kpm    分均击杀      kills / gamelength * 60
  dpm    分均伤害      选手伤害/分钟（队伍合计）
  twr    场均推塔
  drg    场均小龙
  vis    分均视野      vspm
  glen   比赛时长（分钟）

注意：`cspm` 全为 0、`golddiffat10` 在 LPL 2022–2025 整列为 0，均不可用，故不纳入。
"""
import glob
import pandas as pd

MAP = {
    'LPL': 'LPL', 'LCK': 'LCK', 'LEC': 'LEC', 'EU LCS': 'LEC',
    'LCS': 'LCS', 'NA LCS': 'LCS', 'CBLOL': 'CBLOL',
    'VCS': 'VCS', 'LCP': 'LCP', 'PCS': 'LCP', 'WLDs': 'WLDs',
}
CN = {'LPL': 'LPL 中国', 'LCK': 'LCK 韩国', 'LEC': 'LEC 欧洲', 'LCS': 'LCS 北美',
      'CBLOL': 'CBLOL 巴西', 'VCS': 'VCS 越南', 'LCP': 'LCP 亚太', 'WLDs': '世界赛'}
COLS = ['league', 'year', 'gamelength', 'kills', 'dragons', 'towers', 'dpm', 'vspm']


def main():
    df = pd.concat([pd.read_csv(f, usecols=COLS)
                    for f in sorted(glob.glob('raw/teams-*.csv.gz'))], ignore_index=True)
    # PCS 只在「该年没有 LCP」时才并入 LCP（2025/2026 两者并存，混算会污染 LCP）
    has_lcp = set(df.loc[df['league'] == 'LCP', 'year'].astype(int))
    df = df[~((df['league'] == 'PCS') & (df['year'].astype(int).isin(has_lcp)))]
    df['lg'] = df['league'].map(MAP)
    df = df[df['lg'].notna() & df['year'].between(2020, 2026)].copy()
    df['kpm'] = df['kills'] / df['gamelength'] * 60

    g = df.groupby(['year', 'lg']).agg(
        team_rows=('kills', 'size'),
        kpm=('kpm', 'mean'),
        dpm=('dpm', 'mean'),
        twr=('towers', 'mean'),
        drg=('dragons', 'mean'),
        vis=('vspm', 'mean'),
        glen=('gamelength', 'mean'),
    ).reset_index()
    g = g[g['team_rows'] >= 120]
    g['games'] = (g['team_rows'] // 2).astype(int)
    g['glen'] = (g['glen'] / 60).round(2)
    for c, d in [('kpm', 3), ('dpm', 1), ('twr', 2), ('drg', 2), ('vis', 2)]:
        g[c] = g[c].round(d)
    g['league_cn'] = g['lg'].map(CN)
    g = g.rename(columns={'lg': 'league'})
    g[['year', 'league', 'league_cn', 'games', 'team_rows', 'kpm', 'dpm', 'twr', 'drg', 'vis', 'glen']] \
        .to_csv('data/18_region_style_yearly.csv', index=False, encoding='utf-8-sig')
    print('18: %d 行, %d 年' % (len(g), g['year'].nunique()))


if __name__ == '__main__':
    main()
