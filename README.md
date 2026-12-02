# BLG 夺冠之路：赔率、BP 与赛区球风

> 用 **103,219 局**职业比赛逐局数据（2014–2026，13 个赛季），回答关于 2026 英雄联盟全球总决赛（S16）的六个问题：
> 市场怎么看走眼？各赛区在抢什么英雄？谁的打法更像谁？世界赛三年谁上位、谁消失？哪个先手目标最值钱？一个版本能把英雄抬多高？

<p>
  <img alt="license: MIT" src="https://img.shields.io/badge/code-MIT-2b6cb0">
  <img alt="data: CC BY 4.0" src="https://img.shields.io/badge/data-CC%20BY%204.0-16a34a">
  <img alt="no build" src="https://img.shields.io/badge/build-none%20%C2%B7%20single%20file-9ca3af">
</p>

![页面预览](assets/preview.png)

---

## 这是什么

三样东西，可以分开用：

| 产物 | 说明 |
|---|---|
| **一张单文件交互页面** [`index.html`](index.html) | 7 张图全部手写 SVG，零依赖、双击即开、断网也能看。支持悬停、切换年份、切换赛区、切换全部联赛/世界赛 |
| **一套可直接算的数据包** | [`raw/`](raw) 13 赛季原始 CSV（teams + players）· [`tidy/`](tidy) 合并宽表 · [`derived/`](derived) 21 张结论表 · [`docs/`](docs) 字段字典 |
| **一份 3 页结论** | [`assets/data-report.pdf`](assets/data-report.pdf)（含 4 分钟讲稿），可编辑版 `.docx` |

**在线预览**：<https://lr-nk.github.io/lol-esports-viz/>
（GitHub Pages 直接托管 `index.html`，无需构建。首次生效可能等 1–2 分钟）

---

## 七个图，七个问题

| 图 | 问题 | 最抓人的一条结论 |
|---|---|---|
| 图 1 | 赔率市场怎么一步步看走眼 | BLG 赛前夺冠概率只有 **13.1%**（20 队里第 3），决赛前追到 39.2%，然后 3:1 赢了 |
| 图 2 | 同一个英雄，各赛区抢的程度差多少 | 奥莉安娜在 LPL/LCK/LEC 都是第 1（68–79%），到世界赛只剩 **35.7%**；魔腾反过来 22.6% → **87.8%** |
| 图 3 | 赛区打法指纹 | 2026 年 LPL 与 LCK 的雷达几乎**重合**——「LPL 打架、LCK 运营」讲的是 2020 年 |
| 图 4 | 世界赛三年，谁上位谁消失 | 兰博优先级 42.5 → 28.6 → 25.5，胜率 **55.9% → 47.6% → 23.1%** |
| 图 5 | 先手资源到底值多少胜率 | 首大龙 **85.0%** > 一塔 71.3% > 首先锋 67.4% > 首龙 61.6% > **一血 59.2%**（最不值钱） |
| 图 6 | 六年演变：LPL 的视野怎么追上 LCK | 2020 年视野 6.45 vs 7.93 → 2026 年 **10.19 vs 10.06**（反超） |
| 图 7 | 版本决定一切 | 韦鲁斯一个赛季从 **95.9%** 跌到 **4.9%**，到世界赛 0%；魔腾 1.3% → 87.8% |

---

## 快速开始

### 1. 只看页面

```bash
git clone https://github.com/lr-nk/lol-esports-viz.git
cd lol-esports-viz
start index.html        # Windows；macOS 用 open，Linux 用 xdg-open
```

不需要 npm、不需要联网、不需要起本地服务器。

> 仓库带着 150 MB 原始数据。只想看页面的话用
> `git clone --depth 1 --filter=blob:none --sparse https://github.com/lr-nk/lol-esports-viz.git` 再 `git sparse-checkout set index.html assets derived` 即可只下几 MB。

### 2. 用数据

```python
import pandas as pd

# 合并宽表：206,438 行 × 75 列（一行 = 一支队伍在一局中的表现）
df = pd.read_csv('tidy/teams_all_2014-2026.csv.gz')

# 例：2026 赛季，拿到首条大龙的队伍胜率
x = df[(df.year == 2026) & (df.firstbaron == True)]
print(len(x), round(x.result.mean() * 100, 2))   # 9326 84.97
```

字段含义见 [`docs/DATA_DICTIONARY_teams.csv`](docs/DATA_DICTIONARY_teams.csv)（75 列逐列中文说明）；
踩坑清单见 [`DATASET.md`](DATASET.md)（哪列恒空、哪年覆盖率是 0、两种 BP 口径不能混用）。

### 3. 复现结论表

```bash
pip install pandas numpy
python tools/build_tidy.py      # 合并 13 赛季 → tidy/
python tools/build_derived.py   # 生成 derived/01–17
python tools/build_style.py     # 生成 derived/18 赛区六维
```

---

## 目录结构

```
.
├── index.html                  ← 交互页面（单文件，7 张图）
├── assets/                     ← 页面截图、3 页 PDF/DOCX 报告
├── raw/                        ← 原始数据（上游文件，未改动）
│   ├── teams/teams-YYYY.csv.gz     ← 一行 = 一支队伍在一局中的表现
│   └── players/players-YYYY.csv.gz ← 一行 = 一名选手在一局中的表现
├── tidy/                       ← 13 赛季纵向合并宽表（72 列，去掉 3 个恒空列）
├── derived/                    ← 21 张结论表（08 BP、15–17 资源胜率、18 六维、19 异常局…）
├── docs/                       ← teams / players 字段字典
├── tools/                      ← 可重跑脚本
├── DATASET.md                  ← 数据包说明书（30 秒上手 + 14 条数据陷阱）
├── manifest.json               ← 每个文件的行数/列数/sha256
└── NOTICE.md                   ← 数据来源与许可
```

---

## 数据来源

- **ChainCC Open Data** — <https://chaincc.lol/free/data>，许可 **CC BY 4.0**（可自由使用、修改、再分发，保留署名）
- 赛果与赔率旁证：新华网、中国新闻网、直播吧、虎扑（见 [NOTICE.md](NOTICE.md)）
- 英雄与技能名：Riot Data Dragon（英雄联盟及其相关素材版权归 Riot Games 所有，本项目为非商业用途的课程作业）

> 未收录第三方赔率样本（Cito）——该数据许可未明确，按「不可再分发」处理。

---

## 已知限制（写论文时可以直接抄这一段）

1. `golddiffat10` 在 LPL 2021–2025 整列为 0，是**数据缺失**，因此雷达用「分均伤害」而不是「10 分钟经济差」。
2. 覆盖率并不均匀：LPL 2016–2017 的一血/视野字段覆盖率为 0，2018–2019 视野仅约 50% —— 跨年比较前先查 [`derived/20_coverage_by_year_league.csv`](derived/20_coverage_by_year_league.csv)。
3. 有 42 局双方 `result` 都为 False（无胜者），清单见 [`derived/19_anomaly_games.csv`](derived/19_anomaly_games.csv)。
4. BP「优先级」有两种口径：本仓库 `derived/08` 是**一阶段**（前 3 ban + 前 3 pick），若把二阶段也算进去，2026 LPL 奥莉安娜会从 78.7% 变成 79.9% —— 不要混用。
5. 赛前赔率只有 8 支队；「八强前」为外媒评估概率，与博彩口径不同，图 1 只用来看方向。
6. 红蓝方胜率只有 S15 一个赛季（56 局）的数据。

---

## 一起改

欢迎 Issue 和 PR：加图、补年份、换可视化形式、翻译都算贡献。
请先读 [CONTRIBUTING.md](CONTRIBUTING.md) —— 里面写了三条硬规矩（口径不能混、结论必须可复算、图要能离线打开）。

## License

- 代码（`index.html`、`tools/`）：**MIT**，见 [LICENSE](LICENSE)
- 数据（`raw/`、`tidy/`、`derived/`）：**CC BY 4.0**，来自 ChainCC Open Data，见 [NOTICE.md](NOTICE.md)
