# 数据包说明书（DATASET）

> 本文件描述的是一套可直接算的数据包；仓库整体介绍见 [README.md](README.md)。

## LoL 职业比赛数据包 · 2014–2026

英雄联盟职业赛事（含 2026 世界赛 S16）的**逐局原始数据**，13 个赛季、**103,219 局 / 206,438 条团队记录**，
覆盖 LPL、LCK、LEC、LCS、CBLOL、VCS、LCP 与各年世界赛，另附玩家级数据（players）。

数据源：**ChainCC Open Data**（<https://chaincc.lol/free/data>），许可 **CC BY 4.0**，可自由使用与再分发，请保留署名。

> 本包既是「原始数据」也是「可直接拿来算的干净表」：`tidy/` 里一张合并表（72 列，去掉了 3 个恒空列），`derived/` 里 20 张现成结论表。

---

## 一、30 秒上手

```python
import pandas as pd

# 全量合并表（206,438 行 × 75 列，含 source_season）
df = pd.read_csv('tidy/teams_all_2014-2026.csv.gz')

# 只要某个赛季的原始文件
s16 = pd.read_csv('raw/teams/teams-2026.csv.gz')

# 每局一行（把两队折叠起来）
g = df[df.side == 'Blue']    # 同一 game_id 必然一蓝一红

# 例：2026 赛季，拿到首条大龙的队伍胜率
x = df[(df.year == 2026) & (df.firstbaron == True)]
print(len(x), round(x.result.mean() * 100, 2))   # 9326 84.97
```

---

## 二、目录

```
.
├── README.md                  ← 仓库总览（页面、结论、怎么用）
├── DATASET.md                 ← 本文件
├── manifest.json              ← 机器可读清单：每个文件的行数/列数/大小/sha256
├── NOTICE.txt                 ← 来源与许可
├── raw/
│   ├── teams/teams-YYYY.csv.gz     ← 13 个赛季，**一行 = 一支队伍在一局中的表现**
│   └── players/players-YYYY.csv.gz ← 13 个赛季，一行 = 一名选手在一局中的表现
├── tidy/
│   └── teams_all_2014-2026.csv.gz  ← 13 赛季纵向合并 + source_season 列
├── derived/                   ← 由本包数据算出的 21 张汇总表（开箱即用）
│   ├── 01_odds_pretournament.csv … 07_side_winrate.csv
│   ├── 08_draft_priority_long.csv … 14_region_fingerprint_radar.csv
│   ├── 15_objective_value_by_year.csv / 16_…_by_league_2026.csv / 17_…_worlds_by_year.csv
│   ├── 18_region_style_yearly.csv
│   ├── 19_anomaly_games.csv / 20_coverage_by_year_league.csv
│   ├── 21_patch_priority_2026.csv
│   └── 结论.md
├── docs/
│   ├── DATA_DICTIONARY_teams.csv   ← 75 列逐列说明（中文）
│   ├── DATA_DICTIONARY_players.csv ← 选手表逐列说明
│   └── 数据速览.pdf                ← 3 页人读版结论
└── tools/
    ├── build_tidy.py            ← 合并 13 赛季 + 生成 teams 字典（可重跑）
    ├── build_derived.py         ← 生成 derived/ 里的 15–18（资源价值 / 赛区雷达）
    ├── build_style.py           ← 生成 18_region_style_yearly.csv（联赛代码映射见 MAP）
    ├── build_manifest.py        ← 重建数据字典 / manifest.json / NOTICE.txt
    └── fetch_chaincc_full.py    ← 从上游重新下载全部原始文件（断点续传前先看依赖）
```

---

## 三、表结构要点（teams）

- **一行 = 一队一局**。同一 `game_id` 恰好两行（Blue / Red），`result` 一真一假。
- 布尔列：`result`、`firstblood`、`firstdragon`、`firstherald`、`firstbaron`、`firsttower`、`firstmidtower`、`firsttothreetowers`、`first_pick`、`playoffs`。
- 目标物类列成对出现：`xxx`（本队）与 `opp_xxx`（对手），互为镜像。
- 时间类：`goldat10 … csdiffat15` 是 10/15 分钟快照。
- 英雄列为英文 ID（`Orianna`、`Jarvan IV`…），中文名对照见 `derived/13_champion_class.csv` 与下游页面。

## 四、口径（自己算之前先看这几条）

| 指标 | 定义 |
|---|---|
| 一血 / 一塔 / 首龙 / 首先锋 / 首大龙 | 该行 `firstX == True` 即「本方拿到第一个」，每局恰有一方为 True（未击杀则两行都 False） |
| 「值多少胜率」 | 在 `firstX == True` 的子集里算 `result` 均值；基线 50%，差值记作 ±pp |
| BP 优先级 priority_pct | （任一队 `ban1..ban3` 或 `pick1..pick3` 含该英雄的行数）÷ **局数**；分母是局数不是行数，用行数算会正好减半 |
| 分均击杀 | `kills / gamelength * 60` |
| 分均视野 | 直接用 `vspm` |

## 五、已知缺口与列陷阱（源数据本身的限制，不是加工失误）

**整列不可用的字段：**

1. `cspm` 整列恒为 0（选手表里的 `cspm` 正常）；
2. `golddiffat10` 在 **LPL 2021–2025** 整列为 0（源数据缺失）；
3. `bo_format` / `match_in_series` / `game_in_match` **在全部赛季都恒为空**——已从 `tidy/` 中删除（`raw/` 保留原样）。需要 BO 局序请用 `game_number`。

**需要先映射或注意口径的：**

4. **2025 赛季没有 LCS 与 CBLOL 的行**；`ALL` 与 `WLDs` 也不是联赛，混用会失真；
5. **2015–2017 的 LCK 在源数据里叫 `OGN`**，要做长周期对比必须先映射；
6. 2025/2026 年 PCS 与 LCP 并存（亚太赛区改名前后的两个代码），跨年比较时要合并；
7. `patch` 是数值型，**14.10 会被读成 14.1**；比较版本请转成字符串并补到两位小数；
8. `date` 早期赛季带时分秒（`2014-01-14 17:52:02`），晚期多为 `YYYY-MM-DD`，统一 `pd.to_datetime`；
9. 少数局（2026 年 9 局，占 0.09%）所有 `firstX` 皆为 False（重开或极短局）；
10. `derived/` 里的 BP 矩阵每个赛区只保留前 15/17 个英雄，**空值表示未入榜，不是 0**。
11. **覆盖率不是均匀的**：`derived/20_coverage_by_year_league.csv` 逐「年份×联赛」列出
    gold10 / 视野 / 一塔 / 一血的可用局数占比。典型坑：LPL 2016–2017 的 `firstblood`/`firsttower`/`vspm` 覆盖率为 0，
    LPL 2018–2019 视野只有约 50%，LPL 2021 视野 57.7%、一塔 47.7%，LPL 2022–2025 的 `golddiffat10` 为 0（2026 恢复到 80.5%）。
    做「LPL vs LCK」跨年比较前先查这张表。
12. **有 42 局原始记录里双方 `result` 都为 False**（无胜者），40 局是 LDL、其余 LCK/ESLOL 各 1 局，
    清单见 `derived/19_anomaly_games.csv`。它们仍留在 `tidy/` 与 `raw/` 里，做胜率类统计时如需严格可先剔除。
13. `derived/15`、`derived/16`、`derived/17` 的 `first*` 胜率表含 `ci95_low`/`ci95_high`（Wilson 区间），
    样本上万时半宽不到 ±1.3pp；BP 的「优先级」有两种口径：本包 `derived/08` 是**一阶段**（前 3 ban + 前 3 pick），
    若把二阶段 ban 也算进去（全部 ban + pick），2026 LPL 奥莉安娜会从 78.7% 变成 79.9%，比较时不要混用。

14. **`derived/21_patch_priority_2026.csv` 是「版本维度」表**：LPL 2026 有 11 个版本（16.01–16.17，共 686 局），
    同一个英雄在一个赛季内可以从 96% 掉到 5%（韦鲁斯 16.08 95.9% → 16.17 4.9% → 世界赛 0.0%），
    按年份聚合会把这种剧变抹平，做版本相关分析一定要看 patch 粒度。

## 六、规模与校验

- 13 个赛季 · 103,219 局 · 206,438 条团队记录 · 72 列（raw 原文件 75 列）
- 选手级 1,032,190 行（每局 10 人）· 65 列
- 校验：`(game_id, team_name)` 无重复；每局队伍数恒为 2、胜者数恒为 1；关键数值列无缺失
- 每个文件的 sha256 与行列数见 `manifest.json`

## 七、许可与引用

数据 © ChainCC（CC BY 4.0）。使用时请注明：
`Data: ChainCC Open Data (https://chaincc.lol/free/data), CC BY 4.0.`
衍生结论中引用的新闻与赔率来源，见 `derived/结论.md` 与 `docs/数据速览.pdf` 页脚。
