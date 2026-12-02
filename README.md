# Epic Encounter Mod 开发工作流

本仓库用于开发《神界：原罪 2 终极版》的 Epic Encounters 插件，也可以从解包后的 Mod 文件生成离线查询站。示例插件 `EEHelloWorld` 依赖 `Epic Encounters: Core Systems`，加载时会在 Script Extender 控制台输出 `[EEHelloWorld] Loaded`。

## 双击运行

在资源管理器打开 [scripts](scripts/) 文件夹，双击需要的 `.cmd` 文件。

| 脚本 | 用途 |
| --- | --- |
| [unpack-ee.cmd](scripts/unpack-ee.cmd) | 解包 `resource/EE Origins Beta/` 下的 `.pak` 到 `unpacked/`。已有目录时，按回车复用，输入 `y` 重新解包，并把上一份移到 `unpacked/.backups/`。 |
| [pack-mod.cmd](scripts/pack-mod.cmd) | 打包 `modding/` 下的插件。存在多个插件时按编号选择。脚本列出包内文件，并将成品写入 `result/模组名_版本号_时间/`。 |
| [install-mod.cmd](scripts/install-mod.cmd) | 从 `result/` 选取已打好的包并复制到游戏的 Mods 文件夹。多个成品按时间倒序列出。替换同名包前需确认，旧包会另存为 `.bak`。 |
| [build-site.cmd](scripts/build-site.cmd) | 读取 `unpacked/` 和本地图标文件，更新离线网站。完成后双击 [index.html](ascensions-site/dist/index.html)。 |
| [test-site.cmd](scripts/test-site.cmd) | 运行网站数据提取的回归测试。 |

已有解包文件时，可以直接双击 `build-site.cmd`。更新 EE 的 `.pak` 后，先运行 `unpack-ee.cmd` 并选择重新解包，再生成网站。网站数据和图标目录见 [本地检索站说明](ascensions-site/README.md)。

## 准备

- **解包和打包**需要 LSLib。将 EE 的原始 `.pak` 放进 `resource/EE Origins Beta/`，把工具解压到 `resource/ExportTool-v1.20.4/`，确认其中有 `Packed/Tools/Divine.exe`。该版本的 Divine 需要 Windows x64 .NET 8 运行时。[LSLib v1.20.4](https://github.com/Norbyte/lslib/releases/tag/v1.20.4) · [.NET 8 下载](https://dotnet.microsoft.com/download/dotnet/8.0)
- **生成网站**需要带有 `py` 启动器的 Windows Python 3.9 或更新版本。生成过程只使用 Python 标准库。
- **进游戏测试**需要安装 Epic Encounters Core 和 Norbyte Script Extender。[Norbyte Script Extender](https://github.com/Norbyte/ositools)

## 项目目录

| 目录 | 内容 |
| --- | --- |
| `scripts/` | 双击运行入口、Mod 工作流和网站数据提取脚本。 |
| `resource/` | 原始 `.pak` 和 LSLib 工具。 |
| `unpacked/` | 每个原始包的解包文件和备份。 |
| `modding/` | 自己开发的模组源码，每个模组一个目录。 |
| `result/` | 按版本和时间保存的打包成品。 |
| `ascensions-site/` | 离线查询站和本地技能图标。 |

Git 忽略原始包、解包文件、打包成品以及网站生成的 `dist/data.js` 和 `dist/icons/`。查询站的页面文件和源技能图标放在项目内。

## 修改并验证模组

在 [modding/EEHelloWorld](modding/EEHelloWorld/) 下编辑插件。它的 `Mods/<模组名_UUID>/` 中有三份文件。

- `meta.lsx` 声明名称、UUID、版本和依赖。示例使用 `Add-on` 类型，面向 `Story`。
- `OsiToolsConfig.json` 启用 Lua 并指定插件的 `ModTable`。
- `Story/RawFiles/Lua/BootstrapServer.lua` 是服务端 Lua 入口。[Lua 启动脚本文档](https://github.com/Norbyte/ositools/blob/master/Docs/LuaAPIDocs.md#bootstrap-scripts)

新建插件时生成新 UUID，并让 `meta.lsx` 的 `Folder` 与 `Mods/` 下的目录名一致。每个插件使用独立的 `ModTable`。更新已有插件时沿用其 UUID。

运行打包和安装脚本后，在游戏的模组菜单中启用 `Epic Encounters: Core Systems` 和 `EEHelloWorld`，然后进入测试存档。在 Script Extender 控制台查找 `[EEHelloWorld] Loaded`。如需开启控制台，在游戏的 `DefEd/bin/OsirisExtenderSettings.json` 中设置 `"CreateConsole": true` 后重启游戏。[控制台设置](https://github.com/Norbyte/ositools#configuration)

## EE 简体中文 Add-on

`EEChineseLocalization` 依赖英文 Core Systems 1.3.5.8 和 Origins 1.0.6.6。安装汉化 `.pak` 后，将游戏语言设为简体中文，按 Core Systems、Origins、汉化 Add-on 的顺序启用。

重新生成时，先用 `unpack-ee.cmd` 准备英文包资源，再用 Divine 把 `resource/EE 161 中文版/Epic_Encounters_Core v1358.pak` 解包到 `unpacked/.ee161-core/`。运行 `py -3 scripts/localization/build.py`，随后运行 `pack-mod.cmd` 并选择 `EEChineseLocalization`。项目内若使用便携 .NET 8，在运行 Divine 和打包前将当前 PowerShell 的 `DOTNET_ROOT` 指向该运行时目录。

定稿术语来自 [EE 译名校对表](EE%20译名校对表.md)。单条补译和旧译修正维护在 [additional.tsv](scripts/localization/additional.tsv)。构建时生成 [新增译文清单](EE%20汉化新增译文.md) 和 Add-on 资源。

游戏内可用测试档抽查「源力注能」技能、飞升「天马」星座、「风暴之眼」神器、Origins 的「酸蚀孢子」、游戏日志和四种词条融合失败提示。退出测试档后关闭汉化，再用同一测试档核对原包文本。

## Derpy's EE2 tweaks V269 简体中文 Add-on

`DerpyEEChineseLocalization` 依赖 Derpy 原包和 `EEChineseLocalization`。将游戏语言设为简体中文，先启用 Core Systems、Origins 和 Epip，再启用 Derpy 原包、`EEChineseLocalization` 和本汉化。原包文件名为 V269，其 `meta.lsx` 内部版本为 1.0.0.270。

重新生成时，沿用上面的 EE 解包与构建准备，再在项目目录运行以下 PowerShell 命令。便携 .NET 的设置与 EE 流程相同。

```powershell
$divine = '.\resource\ExportTool-v1.20.4\Packed\Tools\Divine.exe'
$source = "unpacked/Derpy's EE2 tweaks V269"
& $divine -g dos2de -a extract-package -s "resource/Derpy's EE2 tweaks V269.pak" -d $source
& $divine -g dos2de -a convert-resources -s $source -d 'unpacked/.derpy-lsx' -i lsf -o lsx
py -3 scripts/localization/build_derpy.py
```

运行 `pack-mod.cmd` 并选择 `DerpyEEChineseLocalization`。译文维护在 [derpy.json](scripts/localization/derpy.json)，运行 `py -3 scripts/localization/build_derpy.py --catalog` 可在 `unpacked/.derpy-catalog.json` 查看对应的原文与资源键。游戏内可优先核对「闪电术」的秘源注能、飞升节点提示、「堆叠状态、重创与蹂躏」日志和知识药剂对话。

V269 译文参考 `CN_Derpy's EE2 tweaks v256.pak` 的中文面板、技能说明和状态名称，术语沿用 EE 英中术语表，数值、条件与效果以 V269 英文资源为准。
