# Epic Encounters 简体中文汉化与资料站

本仓库维护《神界：原罪 2 终极版》的 Epic Encounters（EE）、Derpy’s EE2 tweaks V269（DP）和 EpipGameplay 简体中文 Add-on，以及可离线使用的中英双语资料站。站点可按模组组合查询飞升、神器和技能，并对照仅 EE 和 EE + Epip + Derpy 的效果。[在线资料站](https://zhangwh754.github.io/Epic-Encounter-Cn-Translate/) · [站点功能与数据来源](ascensions-site/README.md)

## 更新站点

### 本地生成与预览

1. 首次准备或替换 EE 原包时，将英文 Core Systems 和 Origins 的 `.pak` 放进 `resource/EE Origins Beta/`，运行 [unpack-ee.cmd](scripts/unpack-ee.cmd)。如果已有解包目录，按回车复用，输入 `y` 重新解包并备份旧文件。生成扩展组合时，解包 [EpipGameplay](#epipgameplay-汉化) 和 [Derpy V269](#derpy-汉化)。
2. 改了术语或译文时，先运行对应的 [汉化生成命令](#维护汉化)。仓库已有生成后的汉化资源，直接使用这些资源即可构建站点。
3. 双击 [build-site.cmd](scripts/build-site.cmd)，或在仓库根目录运行 `py -3 scripts/site/export.py`。生成成功后，打开 [ascensions-site/dist/index.html](ascensions-site/dist/index.html)，检查中英文、图标以及 DP 对照。修改数据提取逻辑后可运行 [test-site.cmd](scripts/test-site.cmd)。

### 发布到 GitHub Pages

`master` 保存源码，`gh-pages` 根目录保存发布文件。需要配置发布来源时，选择 `Deploy from a branch`，分支选 `gh-pages`，目录选 `/ (root)`。[Pages 设置](https://github.com/zhangwh754/Epic-Encounter-Cn-Translate/settings/pages)

首次发布前，准备解包后的 Core Systems、Origins、EpipGameplay 和 Derpy V269，并确保 Git 有向 `origin` 推送的权限。改过译文时，先重新生成对应的汉化资源。

双击 [publish-site.cmd](scripts/publish-site.cmd)，或在仓库根目录运行下面的命令。脚本在临时工作区生成站点，更新 CSS、脚本和数据的缓存版本号，把改动提交并推送到 `gh-pages`。

```powershell
py -3 -B scripts/site/publish.py
```

复用以前的本地克隆时，可以用 `git remote set-url origin https://github.com/zhangwh754/Epic-Encounter-Cn-Translate.git` 更新旧仓库地址。推送后到 Actions 查看部署状态，再用 Pages 设置页里的 `Visit site` 检查线上版本。[GitHub Actions](https://github.com/zhangwh754/Epic-Encounter-Cn-Translate/actions) · [Pages 设置](https://github.com/zhangwh754/Epic-Encounter-Cn-Translate/settings/pages)

## 本地工具和目录

- 生成站点或汉化需要带 `py` 启动器的 Windows Python 3.9 或更新版本。脚本使用标准库。
- 解包和打包需要 LSLib v1.20.4 和 Windows x64 .NET 8 运行时。将工具解压到 `resource/ExportTool-v1.20.4/`，确认其中有 `Packed/Tools/Divine.exe`。使用本地便携运行时时，可在调用 Divine 或 `.cmd` 脚本的 PowerShell 中运行 `$env:DOTNET_ROOT = (Resolve-Path -LiteralPath 'resource/.dotnet8').Path`。[LSLib v1.20.4](https://github.com/Norbyte/lslib/releases/tag/v1.20.4) · [.NET 8 下载](https://dotnet.microsoft.com/download/dotnet/8.0)
- 使用 DP 汉化或测试示例插件需要安装 Norbyte Script Extender。[Script Extender](https://github.com/Norbyte/ositools)

| 路径 | 内容 |
| --- | --- |
| `scripts/localization/` | 汉化输入和生成脚本。 |
| `modding/` | 汉化 Add-on 的生成资源，以及示例插件 `EEHelloWorld`。 |
| `resource/`、`unpacked/`、`result/` | 本地原包和工具、解包资源、打包成品。 |
| `ascensions-site/dist/`、`ascensions-site/skill-icons/` | 可预览和发布的站点，以及用于导出的备用技能图标。 |

`master` 忽略本地原包、解包资源、打包成品和生成的 `dist/data.js`、`dist/icons/`。这两项站点产物随页面文件提交到 `gh-pages`。

## 维护汉化

### EE 汉化

`EEChineseLocalization` 对应英文 Core Systems 1.3.5.8 和 Origins 1.0.6.6。定稿术语改在 [EE 译名校对表](EE%20译名校对表.md)，补译和旧译修正改在 [additional.tsv](scripts/localization/additional.tsv)。可查阅 [EE 英中术语表](EE%20英中术语表.md)。构建脚本会重写 Add-on 资源和 [新增译文清单](EE%20汉化新增译文.md)。

用 `unpack-ee.cmd` 准备英文资源。首次生成汉化时，将 EE 161 旧汉化 Core 包解到 `unpacked/.ee161-core/`，以后可复用。以下命令从仓库根目录运行。

```powershell
$divine = '.\resource\ExportTool-v1.20.4\Packed\Tools\Divine.exe'
& $divine -g dos2de -a extract-package -s 'resource/EE 161 中文版/Epic_Encounters_Core v1358.pak' -d 'unpacked/.ee161-core'
py -3 scripts/localization/build.py
```

### Derpy 汉化

`DerpyEEChineseLocalization` 对应 Derpy’s EE2 tweaks V269，原包的内部版本为 1.0.0.270。译文改在 [derpy.json](scripts/localization/derpy.json)。可用 `py -3 scripts/localization/build_derpy.py --catalog` 将原文和资源键导出到 `unpacked/.derpy-catalog.json`。V269 译文参考 v256 中文版，沿用 EE 术语，数值、条件和效果以 V269 英文资源为准。

首次准备 DP 资料站时执行解包命令。重新生成 DP 汉化时还需要转换 LSF，并运行生成脚本。已解包和转换的资源可复用。

```powershell
$divine = '.\resource\ExportTool-v1.20.4\Packed\Tools\Divine.exe'
$source = "unpacked/Derpy's EE2 tweaks V269"
& $divine -g dos2de -a extract-package -s "resource/Derpy's EE2 tweaks V269.pak" -d $source
& $divine -g dos2de -a convert-resources -s $source -d 'unpacked/.derpy-lsx' -i lsf -o lsx
py -3 scripts/localization/build_derpy.py
```

### EpipGameplay 汉化

`EpipGameplayChineseLocalization` 对应 EpipGameplay 1.0.0.1，依赖 EpipGameplay 原包和 `EEChineseLocalization`。译文维护在 [epip.json](scripts/localization/epip.json)，参考 EE 术语表和 `EpipEncounters_gameplay汉化（测试）.pak` 的中文译名、教程与提示。技能数值和触发条件按当前原包核对。

```powershell
$divine = '.\resource\ExportTool-v1.20.4\Packed\Tools\Divine.exe'
$gameplay = 'EpipGameplay_6fd5667e-fb05-43ad-b3a9-764b63b21497'
& $divine -g dos2de -a extract-package -s "resource/$gameplay.pak" -d "unpacked/$gameplay"
py -3 -B scripts/localization/build_epip.py
```

运行 `py -3 -B scripts/localization/build_epip.py --catalog` 可在 `unpacked/.epip-catalog.json` 查看原文和资源键。打包时选择 `EpipGameplayChineseLocalization`。在简体中文游戏中按 Core Systems → Origins → EpipGameplay → `EEChineseLocalization` → `EpipGameplayChineseLocalization` 启用。

### 打包、安装与游戏内验证

1. 双击 [pack-mod.cmd](scripts/pack-mod.cmd)，选择要打包的 Add-on。成品位于 `result/模组名_版本号_时间/`。
2. 双击 [install-mod.cmd](scripts/install-mod.cmd)，选择成品并安装到游戏的 Mods 文件夹。替换同名包前会询问并备份旧包。
3. 将游戏语言设为简体中文并启用模组。基础汉化的顺序为 Core Systems → Origins → `EEChineseLocalization`。使用 DP 时按 Core Systems → Origins → Epip → Derpy 原包 → `EEChineseLocalization` → `DerpyEEChineseLocalization` 启用。
4. 进入测试档抽查 EE 的「天马」星座、「风暴之眼」神器和 Origins 的「酸蚀孢子」，以及 DP 的「闪电术」秘源注能、日志和知识药剂对话。

## 示例插件

[EEHelloWorld](modding/EEHelloWorld/) 是依赖 Core Systems 的 `Story` Add-on。打包安装后，启用 Core Systems 和示例插件，在 Norbyte Script Extender 控制台查看 `[EEHelloWorld] Loaded`。如需打开控制台，在游戏的 `DefEd/bin/OsirisExtenderSettings.json` 中设置 `"CreateConsole": true` 并重启游戏。[Script Extender](https://github.com/Norbyte/ositools)

基于示例新建插件时，在 `meta.lsx` 中使用新 UUID，让 `Folder` 与 `Mods/` 下的目录名一致，并在 `OsiToolsConfig.json` 中使用独立的 `ModTable`。更新已有插件时沿用 UUID。服务端 Lua 入口为 `Story/RawFiles/Lua/BootstrapServer.lua`。[Lua 启动脚本文档](https://github.com/Norbyte/ositools/blob/master/Docs/LuaAPIDocs.md#bootstrap-scripts)
