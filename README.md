# Epic Encounter Mod 开发工作流

本仓库用于开发《神界：原罪 2 终极版》的 Epic Encounters 插件。`EEHelloWorld` 是最小示例。它依赖 `Epic Encounters: Core Systems`，加载时向 Script Extender 控制台打印 `[EEHelloWorld] Loaded`。

## 目录

| 目录 | 用途 |
| --- | --- |
| `resource/` | 原始 `.pak` 和 LSLib 工具。作为输入保留。 |
| `unpacked/` | 从原始包解出的参考文件。每个包单独一个目录。 |
| `modding/` | 自己开发的模组源码。每个模组单独一个目录。 |
| `result/` | 打包成品。每次打包新建 `模组名_版本号_时间` 目录。 |

Git 跟踪 `modding/` 和根目录的项目文件。其余三个目录通过 `.gitkeep` 保留，目录中的原始包、解包文件和打包成品由 `.gitignore` 忽略。

## 1. 准备

1. 将 Epic Encounters 的原始 `.pak` 放进 `resource/EE Origins Beta/`。
2. 将 LSLib 发行包解压到 `resource/ExportTool-v1.20.4/`，确认其中有 `Packed/Tools/Divine.exe`。Divine 需要 Windows x64 的 .NET 8 运行时。 [LSLib v1.20.4](https://github.com/Norbyte/lslib/releases/tag/v1.20.4) · [.NET 8 下载](https://dotnet.microsoft.com/download/dotnet/8.0)
3. 在游戏中安装 Epic Encounters Core 和 Norbyte Script Extender。这个 Lua 开发流程无需安装 Divinity Engine 2。 [Norbyte Script Extender](https://github.com/Norbyte/ositools)

在仓库根目录打开 PowerShell，先运行下面两行。后续命令在同一个窗口执行。

~~~powershell
$eeProject = (Get-Location).Path
$eeDivine = Join-Path $eeProject 'resource\ExportTool-v1.20.4\Packed\Tools\Divine.exe'
~~~

## 2. 解包参考

首次需要查看 EE 的实现时，用 `dos2de` 模式解包。下面以 Core 为例。解包 Origins 时，将 `$eeOriginalName` 换成对应包的文件名，省略 `.pak` 后缀。已有的解包目录可直接使用。 [解包指南](https://wiki.fireundubh.com/divinity/reversing-mods)

~~~powershell
$eeOriginalName = 'Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0'
$eeOriginal = Join-Path $eeProject "resource\EE Origins Beta\$eeOriginalName.pak"
$eeExtracted = Join-Path $eeProject "unpacked\$eeOriginalName"
if (Test-Path -LiteralPath $eeExtracted) { throw "已有解包目录：$eeExtracted" }

& $eeDivine -g dos2de -a extract-package -s $eeOriginal -d $eeExtracted
if ($LASTEXITCODE -ne 0) { throw '解包失败。' }
~~~

## 3. 修改模组

在 [modding/EEHelloWorld](modding/EEHelloWorld/) 下编辑自己的文件。`Mods/<模组名_UUID>/` 包含三份文件。

- `meta.lsx` 声明模组名、UUID、版本和依赖。示例为 `Add-on`，面向 `Story`，依赖 `Epic Encounters: Core Systems`。
- `OsiToolsConfig.json` 启用 Lua，并指定此模组的 `ModTable`。
- `Story/RawFiles/Lua/BootstrapServer.lua` 是服务端 Lua 入口。示例在这里打印一行加载日志。 [Lua 启动脚本文档](https://github.com/Norbyte/ositools/blob/master/Docs/LuaAPIDocs.md#bootstrap-scripts)

另建插件时生成新的 UUID，让 `meta.lsx` 里的 `Folder` 与 `Mods/` 下的目录名一致，并使用唯一的 `ModTable`。更新同一个插件时沿用它的 UUID。

## 4. 打包

以 `EEHelloWorld` 为例，Divine 的源目录是包含 `Mods/` 的模组根目录。版本来自 `meta.lsx` 的 `ModuleInfo.Version`。当前版本为 `1.0.0.0`，输出目录形如 `result/EEHelloWorld_1.0.0.0_2026-12-02_09-51-15/`。 [打包命令](https://wiki.fireundubh.com/divine#packages) · [版本编码](https://github.com/Norbyte/lslib/blob/v1.20.4/LSLib/LS/Resource.cs)

~~~powershell
$eeSource = Join-Path $eeProject 'modding\EEHelloWorld'
$eeModules = @(Get-ChildItem -LiteralPath (Join-Path $eeSource 'Mods') -Directory)
if ($eeModules.Count -ne 1) { throw '示例打包命令要求 Mods 下有一个模组目录。' }
$eeModule = $eeModules[0]
[xml]$eeMeta = Get-Content -LiteralPath (Join-Path $eeModule.FullName 'meta.lsx') -Raw
$eeInfo = $eeMeta.SelectSingleNode("//node[@id='ModuleInfo']")
$eeName = $eeInfo.SelectSingleNode("attribute[@id='Name']").GetAttribute('value')
$eeVersion32 = [int]$eeInfo.SelectSingleNode("attribute[@id='Version']").GetAttribute('value')
$eeVersion = @(
    ($eeVersion32 -shr 28) -band 0x0f
    ($eeVersion32 -shr 24) -band 0x0f
    ($eeVersion32 -shr 16) -band 0xff
    $eeVersion32 -band 0xffff
) -join '.'

$eeTimestamp = Get-Date -Format 'yyyy-MM-dd_HH-mm-ss'
$eeBuild = Join-Path $eeProject ('result\{0}_{1}_{2}' -f $eeName, $eeVersion, $eeTimestamp)
New-Item -ItemType Directory -Path $eeBuild -ErrorAction Stop | Out-Null
$eePak = Join-Path $eeBuild ($eeModule.Name + '.pak')

& $eeDivine -g dos2de -a create-package -s $eeSource -d $eePak
if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $eePak -PathType Leaf)) { throw '打包失败。' }
& $eeDivine -g dos2de -a list-package -s $eePak
~~~

检查包内路径以 `Mods/<模组名_UUID>/` 开头，并包含元数据、Script Extender 配置和 Lua 入口。

## 5. 进游戏验证

1. 将最新生成的 `.pak` 复制到 `文档\Larian Studios\Divinity Original Sin 2 Definitive Edition\Mods`。更新时用同名包覆盖上一版。
2. 在游戏的模组菜单中启用 `Epic Encounters: Core Systems` 和 `EEHelloWorld`，进入测试存档。
3. 在 Script Extender 控制台查找 `[EEHelloWorld] Loaded`。需要开启控制台时，在游戏 `DefEd/bin/OsirisExtenderSettings.json` 中设置 `"CreateConsole": true`，然后重启游戏。 [控制台设置](https://github.com/Norbyte/ositools#configuration)
