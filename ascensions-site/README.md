# Epic Encounters 本地检索站

直接双击 `dist/index.html` 即可离线浏览飞升、神器和技能。页面默认显示简体中文，右上角可切换到 English。模组组合可选「仅 EE」「EE + Epip」和「EE + Epip + Derpy」。技能按学派分组，可用名称、效果或技能 ID 搜索，也可以按学派筛选。悬浮、键盘聚焦或点按技能图标即可查看效果和消耗。点击说明中的黄色关键词可以查看定义。

顶部的「飞升寻路」打开独立的 `dist/ascension-path.html`，也可直接双击该文件。选择目标星座后，点击「开始寻路」即可查看原版 EE 的最低所需点数和横向路线。路线会标出核心和二阶星座的中段奖励。右上角可切换中英文。星座右侧的书本图标会在新标签页打开对应图鉴详情。页头的「资料查询」返回检索站。命令行、验证和基准对照说明见 [飞升寻路](ascension-path/README.md)。

选择「EE + Epip + Derpy」时，可勾选「对照原 EE」。飞升节点、神器效果、技能说明和关键词定义按英文效果判断差异。有差异时，箭头左侧显示仅 EE，右侧显示 EE + Epip + Derpy。相同的效果只显示一次。Derpy 覆盖的技能显示 DP 译文，其余能对应的中文段落沿用 EE 的措辞。对照设置会随栏目和语言切换保留。

## 从解包文件重新生成数据

在资源管理器双击 [scripts/build-site.cmd](../scripts/build-site.cmd)。脚本需要带有 `py` 启动器的 Windows Python 3.9 或更新版本，只用标准库。完成后打开或刷新 `dist/index.html`。需要检查提取逻辑时，双击 [scripts/test-site.cmd](../scripts/test-site.cmd)。

脚本读取 `unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/` 的英文资源和 [EEChineseLocalization](../modding/EEChineseLocalization/) 的简体中文资源，生成 `dist/data.js` 和 `dist/icons/`。更新汉化资源后，再运行一次生成脚本即可刷新页面译文。静态站目录可以整体复制到其他位置后使用。

节点和神器来自本地 EE Core Systems。节点按上游的五个 Aspect 和三个 Tier 排序，用 Mod 奖励脚本排除未使用的节点说明。神器名称优先取本地 Focused Rune 的显示名，图标从本地 DDS 图集裁切。

技能读取 EE Core 和已解包的 EE Origins 的 `Stats/Generated/Data/Skill_*.txt`，再按本地化键读取名称和说明。同 ID 的技能合并为一条，Origins 的定义优先。列表只显示有名称和效果说明的技能，并过滤敌人专用技能及测试条目。方括号中的参数由游戏计算。

准备 EpipGameplay 原包和 [EpipGameplayChineseLocalization](../modding/EpipGameplayChineseLocalization/) 后，生成脚本会加入 Epip 的飞升、神器和技能资料。准备 Derpy V269 原包和 [DerpyEEChineseLocalization](../modding/DerpyEEChineseLocalization/) 后，第三档会在 Epip 的数据上继续应用 Derpy 的覆盖和新增技能。解包命令见 [项目说明](../README.md)。

技能图标优先取 EE 本地图集，其次读取项目内 `skill-icons/` 中按图标键保存的 PNG。这些 PNG 是从 [Pinewood Skill Viewer 的公开图标目录](https://github.com/PinewoodPip/skillviewer/tree/main/src/images/skills) 导入的本地副本。导出和浏览均读取本地文件，网站从 `dist/icons/` 加载图片。虚线边框表示用学派图案或首字母补位。[排列参考](https://www.pinewood.team/skillviewer/)

页面和提取逻辑改编自 [DoS2_EE_AscensionsSearcher](https://github.com/marrollar/DoS2_EE_AscensionsSearcher/tree/0c49cf542804e1b6e1d60cfa1b14d0167ca0892a)，资源读取参考 [Norbyte LSLib v1.20.4](https://github.com/Norbyte/lslib/tree/v1.20.4)。两者的 MIT 声明见 [LICENSE](LICENSE)。
