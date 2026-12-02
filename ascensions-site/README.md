# Epic Encounters 本地检索站

直接双击 `dist/index.html` 即可离线浏览飞升、神器和技能。页面默认显示简体中文，右上角可切换到 English。导出 DP 数据后，右上角的「DP 关闭 / DP 开启」可切换普通 EE 与启用 Derpy’s EE2 tweaks V269 的数据。技能按学派分组，可用名称、效果或技能 ID 搜索，也可以按学派筛选。悬浮、键盘聚焦或点按技能图标即可查看效果和消耗。点击说明中的黄色关键词可以查看定义。

DP 开启时，可勾选「对照原 EE」。飞升节点、神器效果、技能说明和关键词定义按英文效果判断差异。有差异时，箭头左侧显示原 EE，右侧显示 DP。相同的效果只显示一次。能对应的中文段落沿用 EE 的语序和措辞，数值按 DP V269 显示。对照设置会随栏目和语言切换保留。

## 从解包文件重新生成数据

在资源管理器双击 [scripts/build-site.cmd](../scripts/build-site.cmd)。脚本需要带有 `py` 启动器的 Windows Python 3.9 或更新版本，只用标准库。完成后打开或刷新 `dist/index.html`。需要检查提取逻辑时，双击 [scripts/test-site.cmd](../scripts/test-site.cmd)。

脚本读取 `unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/` 的英文资源和 [EEChineseLocalization](../modding/EEChineseLocalization/) 的简体中文资源，生成 `dist/data.js` 和 `dist/icons/`。更新汉化资源后，再运行一次生成脚本即可刷新页面译文。静态站目录可以整体复制到其他位置后使用。

节点和神器来自本地 EE Core Systems。节点按上游的五个 Aspect 和三个 Tier 排序，用 Mod 奖励脚本排除未使用的节点说明。神器名称优先取本地 Focused Rune 的显示名，图标从本地 DDS 图集裁切。

技能读取 EE Core 和已解包的 EE Origins 的 `Stats/Generated/Data/Skill_*.txt`，再按本地化键读取名称和说明。同 ID 的技能合并为一条，Origins 的定义优先。列表只显示有名称和效果说明的技能，并过滤敌人专用技能及测试条目。方括号中的参数由游戏计算。

存在 `unpacked/Derpy's EE2 tweaks V269/` 时，生成脚本同时读取该原包和 [DerpyEEChineseLocalization](../modding/DerpyEEChineseLocalization/) 的数据。DP 模式应用飞升、关键词与神器的文字覆盖，合并 DP 的技能定义、Lua 技能说明和图标。首次解包 DP 的命令见 [项目说明](../README.md)。

技能图标优先取 EE 本地图集，其次读取项目内 `skill-icons/` 中按图标键保存的 PNG。这些 PNG 是从 [Pinewood Skill Viewer 的公开图标目录](https://github.com/PinewoodPip/skillviewer/tree/main/src/images/skills) 导入的本地副本。导出和浏览均读取本地文件，网站从 `dist/icons/` 加载图片。虚线边框表示用学派图案或首字母补位。[排列参考](https://www.pinewood.team/skillviewer/)

页面和提取逻辑改编自 [DoS2_EE_AscensionsSearcher](https://github.com/marrollar/DoS2_EE_AscensionsSearcher/tree/0c49cf542804e1b6e1d60cfa1b14d0167ca0892a)，资源读取参考 [Norbyte LSLib v1.20.4](https://github.com/Norbyte/lslib/tree/v1.20.4)。两者的 MIT 声明见 [LICENSE](LICENSE)。
