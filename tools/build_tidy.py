# -*- coding: utf-8 -*-
"""把 13 个赛季的 teams 原始文件拼成一张表，并生成数据字典与 manifest。"""
import gzip
import hashlib
import io
import json
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEARS = list(range(2014, 2027))

DESC = {
    'game_id': '单局唯一 ID，同一局的两支队伍共用同一个值',
    'date': '比赛日期，2014–2019 常带时分秒，2024+ 多为 YYYY-MM-DD；统一用 pd.to_datetime 解析',
    'league': '联赛/赛段代码：LPL LCK LEC LCS CBLOL VCS LCP WLDs（世界赛）ALL MSI EWC …',
    'year': '赛季年份',
    'split': '赛段，如 Spring / Summer / Spring Playoffs',
    'playoffs': '是否季后赛（布尔）',
    'patch': '游戏版本号（数值型：14.10 会被读成 14.1，比较版本前请转字符串并补两位小数）',
    'game_number': '本局是该 BO 中的第几局（可直接用来判断 BO5 的 Game 3/4/5）',
    'bo_format': '赛制局数（1 / 3 / 5）',
    'match_in_series': '该局所在系列赛在赛段内的序号（部分赛季为空）',
    'game_in_match': '该局在 BO 内的序号（部分赛季为空）',
    'side': '所属方：Blue 蓝方 / Red 红方',
    'team_name': '队伍名',
    'team_id': '队伍 ID',
    'opponent_team_name': '对手队伍名',
    'result': '本队是否获胜（True=赢）。同一 game_id 下两行必有一真一假',
    'gamelength': '比赛时长，单位秒',
    'first_pick': '是否拥有首抢权（先选英雄的一方）',
    'ban1': '第 1 手禁用英雄（一阶段）', 'ban2': '第 2 手禁用英雄（一阶段）',
    'ban3': '第 3 手禁用英雄（一阶段）', 'ban4': '第 4 手禁用英雄（二阶段）',
    'ban5': '第 5 手禁用英雄（二阶段）',
    'pick1': '第 1 手选用英雄', 'pick2': '第 2 手选用英雄', 'pick3': '第 3 手选用英雄',
    'pick4': '第 4 手选用英雄', 'pick5': '第 5 手选用英雄',
    'kills': '本队击杀数',
    'teamkills': '本队全队击杀合计',
    'teamdeaths': '本队全队死亡合计',
    'firstblood': '是否拿到一血（布尔）',
    'team_kpm': '本队分均击杀（kills/gamelength*60）',
    'ckpm': '双方合计分均击杀（combined kills per minute）',
    'firstdragon': '是否拿到第一条小龙',
    'dragons': '本队击杀的小龙数', 'opp_dragons': '对手击杀的小龙数',
    'elders': '本队远古龙数', 'opp_elders': '对手远古龙数',
    'firstherald': '是否拿到第一个峡谷先锋',
    'heralds': '本队峡谷先锋数', 'opp_heralds': '对手峡谷先锋数',
    'void_grubs': '本队虚空巢虫数', 'opp_void_grubs': '对手虚空巢虫数',
    'firstbaron': '是否拿到第一条纳什男爵（大龙）',
    'barons': '本队大龙数', 'opp_barons': '对手大龙数',
    'firsttower': '是否拿到第一座防御塔',
    'towers': '本队推掉的塔数', 'opp_towers': '对手推掉的塔数',
    'firstmidtower': '是否拿下中路一塔',
    'firsttothreetowers': '是否率先推掉三座塔',
    'turretplates': '本队获得的塔皮数', 'opp_turretplates': '对手获得的塔皮数',
    'inhibitors': '本队摧毁的水晶数', 'opp_inhibitors': '对手摧毁的水晶数',
    'totalgold': '本队总经济', 'earnedgold': '本队获得经济（不含初始金币与部分被动）',
    'earned_gpm': '分均获得经济', 'dpm': '分均英雄伤害',
    'cspm': '分均补刀（**该列在源数据中恒为 0，不可用**）',
    'vspm': '分均视野得分（vision score per minute）',
    'goldat10': '10 分钟时本队总经济', 'killsat10': '10 分钟时本队击杀',
    'deathsat10': '10 分钟时本队死亡', 'golddiffat10': '10 分钟经济差（*LPL 2021–2025 该列为 0，源数据缺失*）',
    'xpdiffat10': '10 分钟经验差', 'csdiffat10': '10 分钟补刀差',
    'goldat15': '15 分钟时本队总经济', 'killsat15': '15 分钟时本队击杀',
    'deathsat15': '15 分钟时本队死亡', 'golddiffat15': '15 分钟经济差',
    'xpdiffat15': '15 分钟经验差', 'csdiffat15': '15 分钟补刀差',
}

def sha256(path, buf=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(buf)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def main():
    frames = []
    for y in YEARS:
        p = os.path.join(ROOT, 'raw', 'teams', 'teams-%d.csv.gz' % y)
        d = pd.read_csv(p, low_memory=False)
        d['source_season'] = y
        frames.append(d)
    all_ = pd.concat(frames, ignore_index=True)
    # 三个在全部赛季都恒为空的列，从便利表里去掉（raw 原样保留）
    all_ = all_.drop(columns=[c for c in ('bo_format', 'match_in_series', 'game_in_match')
                              if c in all_.columns])
    all_ = all_.sort_values(['date', 'game_id', 'team_name']).reset_index(drop=True)

    tidy_dir = os.path.join(ROOT, 'tidy')
    os.makedirs(tidy_dir, exist_ok=True)
    out = os.path.join(tidy_dir, 'teams_all_2014-2026.csv.gz')
    all_.to_csv(out, index=False, encoding='utf-8', compression='gzip')
    print('tidy rows', len(all_), 'cols', len(all_.columns), '->', out)

    # 数据字典
    rows = []
    for c in all_.columns:
        s = all_[c]
        nn = s.notna().sum()
        ex = s.dropna().iloc[0] if nn else ''
        rows.append({
            'column': c,
            'dtype': str(s.dtype),
            'non_null_pct': round(100 * nn / len(all_), 2),
            'n_unique': int(s.nunique(dropna=True)),
            'example': str(ex)[:60],
            'description_cn': DESC.get(c, '（源数据字段，含义见上游 Oracle\'s Elixir schema）'),
        })
    dd = pd.DataFrame(rows)
    dd.to_csv(os.path.join(ROOT, 'docs', 'DATA_DICTIONARY_teams.csv'), index=False, encoding='utf-8-sig')
    print('dictionary cols', len(dd))

if __name__ == '__main__':
    main()
