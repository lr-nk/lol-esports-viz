# 数据来源与许可

## 主要数据：ChainCC Open Data

- 站点：<https://chaincc.lol/free/data>
- 许可：**Creative Commons Attribution 4.0 International（CC BY 4.0）**
- 许可全文：<https://creativecommons.org/licenses/by/4.0/legalcode>
- 获取时间：2026-12
- 使用范围：`raw/`、`tidy/`、`derived/` 下全部 CSV，以及 `index.html` 中内嵌的汇总数字

**CC BY 4.0 要求署名。** 使用、修改、再分发本仓库数据时，请保留下面这段：

> 数据来源：ChainCC Open Data (chaincc.lol/free/data), CC BY 4.0.
> 本仓库对其进行了清洗、合并与汇总（`tidy/`、`derived/`）。

上游字段语义整理自 Oracle's Elixir 风格的公开比赛记录格式；`result`、`first*` 等布尔列表示「本方是否……」。

## 赛果、赔率与背景事实

| 内容 | 来源 | 用途 |
|---|---|---|
| BLG 3:1 GEN 夺冠、连斩四支 LCK 队伍 | 新华网（2026-11-16）、中国新闻网（2026-11-15） | 事实核校 |
| 赛前/决赛前赔率 | 直播吧（2026-09-30 / 2026-11-09） | 图 1 曲线端点 |
| 八强前夺冠概率评估 | 外媒公开评估（2026-11-03） | 图 1 中间点，口径与博彩不同 |
| S16 首大龙后胜率、决赛前 13 项指标对比 | 虎扑、腾讯（2026-11-14 / 11-15） | 结论旁证 |

## 英雄名称

英雄、技能名称与中文译名来自 Riot Data Dragon。
英雄联盟（League of Legends）及其全部相关素材版权归 Riot Games 所有；本项目为**非商业课程作业**。

## 未收录的数据

- 第三方赔率样本（Cito 公开样本，8 场 BLG 比赛）：其说明文件写明「公开可访问不等于开放再授权」，许可未确认，因此**不纳入本仓库**，也不随包分发。

## 代码许可

`index.html` 与 `tools/` 下的脚本采用 **MIT**，见 [LICENSE](LICENSE)。
