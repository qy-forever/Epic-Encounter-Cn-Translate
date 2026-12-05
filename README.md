# Epic Encounters 2 / EpipGameplay / Derpy's EE2 tweaks 简体中文汉化

本仓库维护《神界：原罪2 决定版》(DOS2 DE) **Epic Encounters 2 (EE2)** 生态的三套配套简体中文汉化 Add-on（基于上游 [zhangwh754/Epic-Encounter-Cn-Translate](https://github.com/zhangwh754/Epic-Encounter-Cn-Translate) 独立维护与术语统一精校）：

| 模组目录 | 对应上游模组 | 词条规模 | 维护入口 |
| :--- | :--- | :--- | :--- |
| `modding/EEChineseLocalization` | EE2 Core 1.3.5.8 + Origins 1.0.6.6 | 8,128 条 + 30 份 `.lsb` | `EE_DP_权威术语确认清单.md`、`EE 译名校对表.md`、`EE 英中术语表.md`、`scripts/localization/build.py` |
| `modding/EpipGameplayChineseLocalization` | EpipGameplay (`268435457`) | 185 条 + 20 份 `.lsb` | `scripts/localization/epip.json` + `build_epip.py` |
| `modding/DerpyEEChineseLocalization` | Derpy's EE2 tweaks v270 (`268435726`) | 1,295 条 + Lua 运行时补丁 + 22 份 `.lsb` | `scripts/localization/derpy.json` + `build_derpy.py` |

## 推荐加载顺序

1. `Epic Encounters: Core Systems`
2. `Epic Encounters: Origins`
3. `EEChineseLocalization`
4. `Epip` (`EpipEncounters`)
5. `EpipGameplay`
6. `EpipGameplayChineseLocalization`
7. `Derpy's EE2 tweaks`
8. `DerpyEEChineseLocalization`

## 核心文档与构建脚本

- [EE_DP_权威术语确认清单.md](EE_DP_%E6%9D%83%E5%A8%81%E6%9C%AF%E8%AF%AD%E7%A1%AE%E8%AE%A4%E6%B8%85%E5%8D%95.md)：三包统一的简体中文权威术语、20 大飞升关键词、13 润色星座、24 润色神器及排版规范。
- [EE 译名校对表.md](EE%20%E8%AF%91%E5%90%8D%E6%A0%A1%E5%AF%B9%E8%A1%A8.md) / [EE 英中术语表.md](EE%20%E8%8B%B1%E4%B8%AD%E6%9C%AF%E8%AF%AD%E8%A1%A8.md)：EE 核心术语与词条对照基准。
- `scripts/localization/`：`build_epip.py`、`build_derpy.py`、`build.py` 及对应 JSON/TSV 真源（依赖 `scripts/site/resources.py` 与 `skills.py` 解析/生成 `.lsb`）。
