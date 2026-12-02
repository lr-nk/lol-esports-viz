# -*- coding: utf-8 -*-
"""生成 players 数据字典、复制衍生表、写 manifest.json 与 NOTICE.txt。"""
import glob
import gzip
import hashlib
import json
import os
import shutil

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.dirname(ROOT)  # D:\数据可视化

PLAYER_DESC = {
    'game_id': '单局唯一 ID，与 teams 表对应',
    'date': '比赛日期 YYYY-MM-DD', 'league': '联赛代码', 'year': '赛季年份',
    'split': '赛段', 'playoffs': '是否季后赛', 'patch': '游戏版本',
    'team_name': '选手所属队伍', 'opponent_team_name': '对手队伍',
    'side': 'Blue / Red', 'position': '位置：top / jng / mid / bot / sup',
    'playername': '选手 ID', 'champion': '使用的英雄（英文 ID）',
    'result': '本局是否获胜',
    'gamelength': '时长（秒）', 'kills': '击杀', 'deaths': '死亡', 'assists': '助攻',
    'teamkills': '全队击杀', 'teamdeaths': '全队死亡',
    'firstblood': '本局是否有一血（两队相同值）',
    'firstbloodkill': '本局的一血是否由该选手拿下',
    'damagetochampions': '对英雄造成的总伤害', 'dpm': '分均伤害',
    'damageshare': '伤害占全队比例（0–1）',
    'damagetakenperminute': '分均承受伤害', 'damagemitigatedperminute': '分均减伤',
    'damagetotowers': '对防御塔造成的伤害',
    'totalgold': '总经济', 'earnedgold': '获得经济', 'earned_gpm': '分均获得经济',
    'earnedgoldshare': '经济占全队比例（0–1）',
    'total_cs': '总补刀（小兵+野怪）', 'cspm': '分均补刀',
    'minionkills': '小兵击杀', 'monsterkills': '野怪击杀',
    'wardsplaced': '插眼数', 'wpm': '分均插眼', 'wardskilled': '排眼数',
    'wcpm': '分均排眼', 'controlwardsbought': '购买控制守卫数',
    'visionscore': '视野得分', 'vspm': '分均视野得分',
    'doublekills': '双杀', 'triplekills': '三杀', 'quadrakills': '四杀', 'pentakills': '五杀',
    'goldat10': '10 分钟经济', 'xpat10': '10 分钟经验', 'csat10': '10 分钟补刀',
    'golddiffat10': '10 分钟经济差', 'xpdiffat10': '10 分钟经验差', 'csdiffat10': '10 分钟补刀差',
    'killsat10': '10 分钟击杀', 'deathsat10': '10 分钟死亡', 'assistsat10': '10 分钟助攻',
    'goldat15': '15 分钟经济', 'xpat15': '15 分钟经验', 'csat15': '15 分钟补刀',
    'golddiffat15': '15 分钟经济差', 'xpdiffat15': '15 分钟经验差', 'csdiffat15': '15 分钟补刀差',
    'killsat15': '15 分钟击杀', 'deathsat15': '15 分钟死亡', 'assistsat15': '15 分钟助攻',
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

def count_rows(path):
    with gzip.open(path, 'rt', encoding='utf-8', errors='replace') as f:
        return sum(1 for _ in f) - 1

def main():
    # 1) players 数据字典
    sample = pd.read_csv(os.path.join(ROOT, 'raw', 'players', 'players-2026.csv.gz'),
                         nrows=200000, low_memory=False)
    rows = []
    for c in sample.columns:
        s = sample[c]
        nn = s.notna().sum()
        ex = s.dropna().iloc[0] if nn else ''
        rows.append({'column': c, 'dtype': str(s.dtype),
                     'non_null_pct': round(100 * nn / len(s), 2),
                     'example': str(ex)[:60],
                     'description_cn': PLAYER_DESC.get(c, '（上游字段）')})
    pd.DataFrame(rows).to_csv(os.path.join(ROOT, 'docs', 'DATA_DICTIONARY_players.csv'),
                              index=False, encoding='utf-8-sig')

    # 2) 复制衍生表与文档
    os.makedirs(os.path.join(ROOT, 'derived'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    for f in glob.glob(os.path.join(SRC, 'data', '*.csv')):
        shutil.copy2(f, os.path.join(ROOT, 'derived'))
    shutil.copy2(os.path.join(SRC, 'data', '结论.md'), os.path.join(ROOT, 'derived', '结论.md'))
    shutil.copy2(os.path.join(SRC, '数据速览.pdf'), os.path.join(ROOT, 'docs', '数据速览.pdf'))

    # 3) manifest
    files = []
    for base, _, names in os.walk(ROOT):
        for n in sorted(names):
            p = os.path.join(base, n)
            rel = os.path.relpath(p, ROOT).replace('\\', '/')
            if rel in ('manifest.json',) or rel.endswith('.pyc') or '__pycache__' in rel:
                continue
            item = {'path': rel, 'bytes': os.path.getsize(p), 'sha256': sha256(p)}
            if n.endswith('.csv.gz') and rel.startswith(('raw/', 'tidy/')):
                item['rows'] = count_rows(p)
                item['note'] = 'CSV，UTF-8，gzip 压缩；一行见 README'
            files.append(item)

    manifest = {
        'name': 'LoL pro match data 2014-2026',
        'source': 'ChainCC Open Data (https://chaincc.lol/free/data)',
        'license': 'CC BY 4.0',
        'retrieved': '2026-12-02',
        'seasons': list(range(2014, 2027)),
        'totals': {
            'team_rows': count_rows(os.path.join(ROOT, 'tidy', 'teams_all_2014-2026.csv.gz')),
            'games': count_rows(os.path.join(ROOT, 'tidy', 'teams_all_2014-2026.csv.gz')) // 2,
            'player_rows': sum(count_rows(p) for p in glob.glob(os.path.join(ROOT, 'raw', 'players', '*.csv.gz'))),
        },
        'files': files,
    }
    with open(os.path.join(ROOT, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    # 4) NOTICE
    notice = """LoL 职业比赛数据包 2014-2026
================================

数据来源：ChainCC Open Data — https://chaincc.lol/free/data
原始来源：Oracle's Elixir 风格逐局记录，经 ChainCC 整理发布
许可协议：Creative Commons Attribution 4.0 International (CC BY 4.0)
          https://creativecommons.org/licenses/by/4.0/
抓取日期：2026-12-02

再分发或发表时请保留以下署名：
  Data: ChainCC Open Data (https://chaincc.lol/free/data), CC BY 4.0.

本包中的 derived/ 与 docs/ 为基于上述数据的再加工结果，同样按 CC BY 4.0 提供。
新闻、赔率等第三方引文版权归原发布方所有，仅作事实性引用。
"""
    with open(os.path.join(ROOT, 'NOTICE.txt'), 'w', encoding='utf-8') as f:
        f.write(notice)

    print('files', len(files), 'totals', manifest['totals'])

if __name__ == '__main__':
    main()
