# Epic Encounters 本地检索站

直接双击 `dist/index.html` 即可离线浏览 Ascensions 和 Artifacts。输入关键词可搜索簇名、节点效果或神器说明。点击说明中的黄色关键词可以查看定义。

## 从解包文件重新生成数据

在仓库根目录运行以下命令。脚本需要 Python 3.9 或更新版本，只用标准库。

```powershell
py -3 .\ascensions-site\export.py
```

脚本读取 `unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/` 中的 DOS2 DE 资源，生成 `dist/data.js` 和 `dist/icons/`。这两项是本地生成文件。静态站目录可以整体复制到其他位置后使用。

当前数据取自本地 EE Core Systems。节点按上游的五个 Aspect 和三个 Tier 排序，用 Mod 奖励脚本排除未使用的节点说明。神器名称优先取本地 Focused Rune 的显示名，图标从本地 DDS 图集裁切。Derpy’s 和 Epip 的改动需要相应的 Mod 输入。

页面和提取逻辑改编自 [DoS2_EE_AscensionsSearcher](https://github.com/marrollar/DoS2_EE_AscensionsSearcher/tree/0c49cf542804e1b6e1d60cfa1b14d0167ca0892a)，资源读取参考 [Norbyte LSLib v1.20.4](https://github.com/Norbyte/lslib/tree/v1.20.4)。两者的 MIT 声明见 [LICENSE](LICENSE)。
