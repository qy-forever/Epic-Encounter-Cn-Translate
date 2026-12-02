# Epic Encounters 功能代码分析

**分析版本**　Epic Encounters: Core Systems 1.3.5.8 · Epic Encounters: Origins 1.0.6.6

Core Systems 提供战斗、技能、Ascension 和神器等通用系统。Origins 把这些系统接进《神界：原罪 2 终极版》的原版战役，处理地图触发器、剧情旗标、NPC 和掉落。阅读某个玩法时，可以先查数值表里的技能或状态 ID，再用 ID 找 Osiris 的事件和规则。遇到伤害采集、物品交互或界面显示时，再查对应的行为脚本或 Lua。 [Core 元数据 · 20][core-meta] · [Origins 依赖声明 · 41][origins-meta]

## 1 模组架构与启动

| 实现类型 | 文件位置 | 功能 |
| --- | --- | --- |
| Osiris 目标脚本 | `Mods/<模块>/Story/RawFiles/Goals/*.txt` | 玩法主要入口。`IF` 接事件，`PROC` 执行或响应过程，`QRY` 匹配条件，`DB_` 事实保存状态、配置或查询输出。`ParentTargetEdge` 声明目标层级，部分目标由过程动态激活。 |
| 引擎行为脚本 | `Public/<模块>/Scripts` 下的 `.charScript`、`.itemScript`、`.gameScript` | 处理角色、物品和全局游戏事件。以承伤为例，行为脚本采集引擎提供的伤害类别，并通过角色变量让 Osiris 读取。 |
| 数值数据 | `Public/<模块>/Stats/Generated` | `Data` 下定义技能、状态、装备和角色等条目。上一级还有装备、技能组、合成、词缀和战利品表。用 `new entry` 找条目，用 `using` 查继承来源。 |
| Script Extender Lua | Core 的 `Story/RawFiles/Lua` | 客户端处理手柄识别和神器提示，服务端接收输入设备识别结果并写入 Osiris 事实。 |
| 配置和资源 | `meta.lsx`、`OsiToolsConfig.json`、`Levels`、`RootTemplates`、`Content`、`Localization` | 声明依赖及扩展能力，提供地图对象与模板、界面素材、特效和显示文本。脚本按 GUID、资源名或文本键引用。 |

Core 的 `EEModWrapper` 先声明 `EE_Core` 模式。在战役开始事件中，它完成自身并设置 `AMER_GameStarted`，供游戏脚本初始化。子目标 `Start_AMER` 在角色创建完成时结束自身，许多玩法目标挂在它下面。另一些目标按技能、神器或节点的名称动态激活。Origins 初始化将模式改为 `Origins`，并启用 Core 中的 NPC 缩放、技能、抗性与难度预设子目标。 [Core 战役入口 · 4][wrapper] · [角色创建入口 · 8][start] · [动态目标入口 · 1035][goals] · [Origins 初始化 · 35][origins-activate]

Origins 的依赖表声明了 Core 的同一 UUID，记录的版本为 1.3.5.7。本地解包的 Core 自身版本为 1.3.5.8。依赖表还列有原版战役、`Shared_DOS`、`Character_Creation_Pack` 与 `ArmorSets`。Core 的 `OsiToolsConfig.json` 声明扩展版本要求 45，启用 `OsirisExtensions`、`Lua` 与 `Preprocessor`。本批解包中五个 Lua 文件均位于 Core，两个 Bootstrap 分别加载各端脚本。 [Core 元数据 · 20][core-meta] · [Origins 依赖声明 · 41][origins-meta] · [扩展配置 · 2][config] · [服务端入口 · 2][server] · [客户端入口 · 2][client]

## 2 战斗与状态

### 受伤如何产生 Battered 或 Harried

1. **采集。** `AMER_MAIN_CharacterExtensions.charScript` 的 `OnDamage` 读取当前生命和双甲。对于回调中的生命伤害比例，它把 Physical、Piercing 和 Corrosive 写入物理缓冲，其余类别写入魔法缓冲。Osiris 的 `AMER_GEN_CharVitals` 读取生命与双甲变化，用最大生命将缓冲换算回伤害量，与对应护甲损失合并，清空缓冲，并发出 `PROC_AMER_CharacterReceivedDamage_PhysMagicDefined`。 [承伤行为脚本 · 192][damage-behavior] · [生命与护甲结算 · 576][vitals]
2. **判定。** B/H 规则读取总伤害占最大生命的比例，以及目标已有的伤害余额。物理伤害严格较高时选 Battered，魔法伤害较高或两者相等时选 Harried。单层阈值以最大生命的 7.5% 为起点，Boss 基础值另加 3 个百分点，设置与其他规则还能修正。未达阈值的伤害留在目标共用的余额中。达到阈值时计算层数和持续时间，用处理后的余额更新记录。 [承伤规则 · 124][bh-damage] · [伤害类别与阈值 · 208][bh-threshold]
3. **应用。** `PROC_AMER_BatteredHarried_AddStacks` 将层数限制在 0–10，按类型拼出 `BATTERED_n` 或 `HARRIED_n`，更新 `DB_AMER_BatteredHarried_CurrentStack` 并调用 `ApplyStatus`。伤害叠层分支的持续时间从 12.0 开始，可受天赋补偿及双方属性修正。三级状态的处理另有门槛，检查所需层数和阻止条件后才扣层并应用，已有同级且持续时间足够的状态也会进入相应的检查。 [持续时间 · 344][bh-duration] · [应用与刷新 · 391][bh-status] · [Battered 数值条目 · 660][battered-data] · [Harried 数值条目 · 495][harried-data] · [三级状态检定 · 427][stack-gate]

### 反应、先攻与难度

- **反应。** `PROC_AMER_Reaction_Request` 是共享入口。反应目标集中处理资格、阻断状态、行动点、免费次数及冷却，再由 `PROC_AMER_Reaction_Fire` 和 `PROC_AMER_Reaction_Completed` 让各个玩法接入实际效果和完成事件。 [请求入口 · 129][reaction] · [反应触发 · 935][reaction-fire]
- **先攻与闪避。** Prepared 在角色本轮首次行动时比较同轮内最近一个符合条件的敌方行动者的先攻。先攻超过对手或超过其两倍会进入不同的行动点奖励分支。战斗中受到未命中的攻击时，目标会触发 Dodge Fatigue，代码把可修正的闪避减值作为临时属性加到目标。 [先攻检查 · 18][initiative] · [闪避疲劳 · 27][dodge]
- **NPC 与难度。** NPC 初始化根据角色等级与 Boss 标记进入缩放子目标，后者读取生命、护甲等设定。切换难度预设通过模组设置事件应用新配置。设置值变更后，已初始化且仍存在的非玩家角色进入重新初始化流程。 [NPC 初始化 · 14][npc] · [生命缩放参数 · 459][npc-stats] · [预设变更 · 38][preset]

## 3 技能与源力

`Skill_*.txt` 给出基础消耗、冷却、伤害、射程和技能属性。Osiris 将施法事件拆成准备、逐目标处理、正式施法和完成，并在准备阶段按技能 ID 寻找对应的 `AMER_GLO_Spells_*` 目标。源力点数和灌注准备分别维护。使用 `Shout_SourceInfusion` 时，角色需持有源力且通过源力禁用检查，才会为待灌注计数加一。`Shout_AMER_Core_GenerateSource` 则在满足允许生成条件时补充一点源力，达到允许上限时提高本场战斗的生成限额。 [施法事件入口 · 409][spell-entry] · [技能目标激活 · 291][spell-precast] · [源力点追踪 · 417][source-points] · [灌注准备 · 30][infuse-stage] · [源力生成技能 · 7][source-gen]

### 火球术如何结算源力灌注

1. **识别技能和档位。** 数值表定义 `Projectile_Fireball`，基础设置为 4 AP、冷却值 4 和火焰伤害。施法分发激活同名后缀的火球脚本。灌注先按技能元素查能力映射，再依据玩家的能力等级判断可用档位，未满足时向下检查。默认表中二档与三档分别要求相关能力 5 和 9。 [火球数值条目 · 2281][fireball-stat] · [施法预处理 · 285][infuse-validate] · [门槛表 · 15][infuse-reqs] · [档位判定 · 465][infuse-tier]
2. **执行对应效果。** 一档在施法准备阶段写入临时 `DAMAGEBOOST`，参数为基础 25 和每点火系能力 4。二档及以上分支用 65 和 12。三档还在正式施法阶段尝试附加效果，玩家通过额外 3 AP 检定后，脚本用 13 米范围的可见存活敌人筛选逐个发射火球。NPC 的能力门槛和额外 AP 查询另有分支。 [火球灌注目标 · 7][fireball-goal] · [追加 AP 检定 · 722][kicker] · [档位判定 · 465][infuse-tier]
3. **记账。** 通用流程在施法处理后发出 `SkillCast_Finished`。读到 `InfusionSuccess` 时，移除该成功事实，清空准备计数、扣除对应源力，再检查是否有待返还的 AP 或源力。灌注脚本分开记录用于计费的档位和用于效果的有效档位，其他技能可以用各自的灌注分支调整行为。 [施法完成事件 · 339][spell-cast] · [灌注消耗 · 413][infuse-cost] · [待返还点数 · 656][infuse-refund]

## 4 角色成长

### 习得源力汲取如何发放 Ascension 点数

1. **Origins 识别剧情进度。** 玩家对象收到 `RC_DW_Meistr_GiveSourceVampirism` 旗标后，Origins 用 `SourceVampirism` 为来源登记一点全局已获得点数，同时对 `DB_IsPlayer` 中的现有玩家角色逐一尝试发放，随后完成该目标。 [战役事件入口 · 10][vampirism]
2. **Core 按来源结算。** `TotalPointsFound_CheckSet_FromSource` 首次登记来源数量，后续只累计超过旧值的差额。`PointsRemaining_TryAdd_FromSource` 将角色在同一来源的累计值限制在全局登记量内，增加角色可用点数并触发显示更新。Core 另有 `PointsRemaining_UpdateToFound` 用于把角色点数对齐到全局已获得总量。 [全局点数登记 · 454][point-glob] · [角色点数发放 · 518][point-char] · [角色点数同步 · 600][point-sync]

同一套来源登记还用于 Bless、Spirit Vision、源力导师进度和首次进入学院。要查某个战役节点是否给点，可以从地图或剧情目标找来源键，再回 Core 核对发放逻辑。 [Bless · 22][ori-bless] · [Spirit Vision · 20][ori-spirit] · [Masters of Source · 17][ori-masters] · [学院触发器 · 9][academy]

### 节点如何改变角色

Ascension 界面将主节点状态改到已分配时，会扣一个可用点，记录节点并更新 Embodiment，再发出 `NodeAllocated`。撤销主节点会返还该点，清除记录并发出 `NodeDeallocated`。子节点在相应事件中单独处理奖励，点数扣还由主节点分支负责。奖励层在分配时尝试激活节点簇目标再应用奖励，撤销时先移除奖励，并在符合条件时关闭节点簇目标。 [节点状态变化 · 966][node] · [节点奖励入口 · 44][node-reward]

奖励可通过 FlexStat 或 ExtendedStat 修改数值，也可给角色注册供专用目标检查的逻辑。例如 Ward 的伤害累积节点用 `DB_AMER_Ascension_SpecialLogic` 判断角色是否拥有该节点，在承伤达到阈值时调用共享的 Ward 过程施加 `AMER_WARD`。基础属性还有自己的更新流程，由角色数值更新事件触发。 [节点奖励入口 · 44][node-reward] · [Ward 承伤节点 · 8][ward-trigger] · [Ward 共享效果 · 7][ward] · [基础属性更新 · 102][attributes]

## 5 装备与掉落

### 装备神器如何注册效果

1. **配置与识别。** `DB_AMER_Artifacts` 将原件模板、符文模板、预期槽位和神器 ID 对应起来。以 Absence 为例，原件和符文共享 `Artifact_Absence`，预期槽位是 `Boots`，`SneakRefund` 扩展属性标为 `Both`。 [神器登记 · 29][artifact-data]
2. **拦截无效组合。** 装备事件解析原件的神器 ID 并检查重复叠加。符文装备事件还检查宿主装备槽位，认可副手武器和第二戒指槽的等价映射。槽位不匹配时，脚本弹出提示并排程移除对应槽位的符文。重复效果默认受限，可按神器单独声明允许的叠层数。 [原件装备事件 · 542][artifact-equip] · [符文与槽位检查 · 564][artifact-rune] · [移除符文回调 · 727][reject-rune] · [叠加规则 · 662][artifact-stack]
3. **开关效果。** 首次装备写入 `DB_AMER_Artifacts_EquippedEffects`，按前缀和神器 ID 尝试激活专用目标，再初始化效果。通用切换过程把 `Base`、`Rune` 或 `Both` 对应的扩展属性应用到角色。卸下最后一份效果时清理该角色的效果，所有角色都没有该效果后才关闭专用目标。Absence 自己监听持有者击杀敌方非召唤物的事件，并给予临时状态 `AMER_ARTIFACT_ABSENCE_SKILL`。 [效果生命周期 · 690][artifact-effects] · [扩展属性应用 · 802][artifact-stat] · [Absence 专用脚本 · 8][artifact-absence]

### Greatforge 与奖励表

Greatforge 的选项表列出提取符文、升级、改造词缀等操作及其消耗参数。界面脚本持有待加工物品，在经费检查成功后按操作分发 `DoCraft`，失败时提示资金不足。以升级为例，脚本拒绝达到角色等级的装备。等级差大于 2 时可升到角色等级减 2，其余通过逐级升级处理。 [选项与消耗 · 35][greatforge-menu] · [经费检查回调 · 824][greatforge-purchase] · [装备升级 · 1145][greatforge-levelup]

掉落由剧情或战斗事件选择战利品表，再交给数据定义生成具体奖励。例如 Origins 的 Mordus 事件调用 Core 的 `MiniBoss_ArtifactAlways`，对应表包含常规装备、金币、符文和神器相关类别。 [Mordus 掉落入口 · 9][mordus] · [战利品表 · 948][boss-loot]

## 6 界面、输入与兼容

- **Meditate 与设置。** `Shout_NexusMeditate` 是技能条目。Core 监听使用事件，检查界面进入条件后申请 Ascension 实例，在已有界面内使用时可走退出分支。关卡资源含通用界面实例模板。设置目标注册难度、敌方数值和战斗开关等选项，并从 `DB_AMER_ModSettings_Value` 和 `DB_AMER_ModSettings_Toggle` 读回值。 [Meditate 数值定义 · 3962][meditate-stat] · [界面进出规则 · 252][meditate] · [界面关卡模板][interface-template] · [选项定义 · 68][settings] · [设置值读回 · 118][settings-values]
- **手柄。** 读档时服务端清空旧用户记录、按用户发请求。客户端按已加载的内置 UI 特征判断是否使用手柄，并只在判定为手柄时回复。服务端记录保留用户 ID，Ascension 教程按该 ID 决定是否显示手柄提示。设备识别实际依赖客户端界面的加载情况。 [客户端判断 · 9][controller-client] · [服务端读档与应答 · 6][controller-server] · [手柄教程 · 15][controller-guide]
- **神器提示与 Epip。** `ArtifactTooltips.lua` 修正装备比较所取的角色与装备槽，并改写神器名、现有稀有度标签及空符文效果提示。源码中给缺失稀有度元素追加字段的调用处于注释状态。客户端在 `SessionLoading` 检测到 Epip 及其功能管理对象时关闭 Epip 的同名提示功能，避免重复处理。 [比较物品钩子 · 23][tooltip-compare] · [提示渲染 · 55][tooltip] · [Epip 兼容 · 7][epip]
- **本地化与存档版本。** Osiris 可按语言和键登记与查找文本，包内还包含简繁中文等本地化资源。版本系统在读档时比较存档与模组的版本事实，按模组标识调度相应补丁目标。Origins 使用 Core 的版本系统维护自己的 `AMER_ORI` 记录。 [文本登记 · 48][translation] · [简中文本][chinese] · [读档版本检查 · 26][versioning] · [Origins 版本入口 · 20][origins-versioning]

## 7 Origins 战役适配

Origins 目标多监听已存在的地图、剧情流程或角色事件，再登记 EE 的状态或调用 Core。资源层也会随战役提供地图对象、角色模板与数值覆盖。以下实例可以顺着剧情事件、Core 过程和数据表逐段核对。

| 适配实例 | 触发与效果 |
| --- | --- |
| 欢乐堡解锁 Meditate | 地图切换到 `FJ_FortJoy_Main` 时注册箱形触发器。玩家进入后开启对话、注销触发器，并在定时器结束后尝试给队伍解锁技能。跳过欢乐堡时，`RC_Main` 还有补发入口。 [授予逻辑 · 7][meditate-grant] · [触发器资源][meditate-trigger] · [补发入口 · 84][meditate-failsafe] |
| Dallis 剧情保护 | Dallis 事件开始时，把 Dallis 与 Alexandar 登记到 `DB_AMER_GEN_IsImmortal`。Core 的脚本死亡封装读取同一事实，决定是否拦截其调用的死亡操作。该引用说明的是 EE 封装的判定范围。 [剧情钩子 · 8][dallis] · [死亡判定 · 2235][immortal] |
| Mordus 与神器掉落 | 初始化时标记骷髅形态为 Boss。巨虫形态即将死亡时，在该位置创建临时容器并按其等级生成 Core 的战利品，掉落结束后移除容器。 [遭遇脚本 · 9][mordus] · [战利品表 · 948][boss-loot] |
| 源力项圈 | 玩家失去 `SOURCE_MUTED` 时，Origins 检查存活状态并排除幻术镜场景，再调用 Core 的源力功能解锁过程。重新获得该状态时，调用对应的锁定过程。 [源力锁定与解锁 · 53][collar] |
| 学院与 Arx | 学院入口把剧情里程碑记为 Ascension 来源。Arx 神墓死亡房对指定傀儡设置 `AMER_CANSOURCEVAMP` 标签，使其满足 Core 数值表中源力汲取技能的一条目标条件。 [学院点数 · 9][academy] · [Arx 傀儡标签 · 8][arx] · [源力汲取目标条件 · 17][arx-skill] |
| 终局同伴对话 | 已登记的终局同伴对话结束、且同伴具有争夺神性旗标时，触发 EE 的清除完成回调，重新施加为该同伴登记的永久状态。 [终局对话钩子 · 8][ending] · [永久状态重施 · 943][restore-permanent] |

## 源码定位与验证范围

- 两个包的 `Story/RawFiles/Goals` 分别有 950 和 86 个 `.txt` 文件。全文检索时可用 `rg --no-ignore`，因为项目忽略了解包内容。在新插件中接入 Core 时，仓库自有的 `EEHelloWorld` 提供了最小服务端启动示例。 [示例入口][modding-example]
- 本文以当前解包中的可读规则和数值为依据。`.BACK` 文件用于辨识历史副本，`AMER_TEST_*` 归入测试目标。`story.div.osi`、`.lsf` 和 `.lsb` 等二进制资源仅按路径和调用引用定位。事件到达顺序、联机输入识别和实际数值表现仍需游戏内验证。 [测试目标示例 · 110][test-goal]

[core-meta]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/meta.lsx#L20
[origins-meta]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/meta.lsx#L41
[config]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/OsiToolsConfig.json#L2
[wrapper]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/EEModWrapper.txt#L4
[start]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/Start_AMER.txt#L8
[goals]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/_AMER_GEN_QrysProcs.txt#L1035
[server]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Lua/BootstrapServer.lua#L2
[client]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Lua/BootstrapClient.lua#L2
[damage-behavior]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Public/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Scripts/AMER_MAIN_CharacterExtensions.charScript#L192
[vitals]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_CharVitals.txt#L576
[bh-damage]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_BatteredAndHarried.txt#L124
[bh-threshold]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_BatteredAndHarried.txt#L208
[bh-status]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_BatteredAndHarried.txt#L391
[battered-data]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Public/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Stats/Generated/Data/Status_CONSUME.txt#L660
[harried-data]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Public/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Stats/Generated/Data/Status_CONSUME.txt#L495
[stack-gate]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Statuses.txt#L427
[reaction]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Reactions.txt#L129
[reaction-fire]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Reactions.txt#L935
[initiative]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Initiative.txt#L18
[dodge]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_DodgeFatigue.txt#L27
[npc]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_NPCScaling.txt#L14
[npc-stats]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_NPCScaling_Internal.txt#L459
[preset]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_NPCScaling_DiffPresets.txt#L38
[origins-activate]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_ORI_OriginsConsiderations.txt#L35
[source-points]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Source.txt#L417
[source-gen]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Spells_Shout_AMER_Core_GenerateSource.txt#L7
[infuse-stage]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Source_Infusions.txt#L30
[spell-precast]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Spells.txt#L291
[spell-entry]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Spells.txt#L409
[spell-cast]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Spells.txt#L339
[fireball-stat]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Public/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Stats/Generated/Data/Skill_Projectile.txt#L2281
[fireball-goal]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Spells_Projectile_Fireball.txt#L7
[infuse-validate]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Source_Infusions.txt#L285
[infuse-tier]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Source_Infusions.txt#L465
[infuse-cost]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Source_Infusions.txt#L413
[infuse-refund]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Source_Infusions.txt#L656
[kicker]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Source_Infusions.txt#L722
[vampirism]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_ORI_AscPoints_SourceVampirism.txt#L10
[point-glob]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Ascension.txt#L454
[point-char]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Ascension.txt#L518
[point-sync]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Ascension.txt#L600
[academy]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/CoS_AMER_AcademyAscPoint.txt#L9
[node]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Ascension_Internal.txt#L966
[node-reward]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Ascension_NodeRewards.txt#L44
[ward]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Stats_Keywords_Ward.txt#L7
[artifact-data]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Artifacts.txt#L29
[artifact-equip]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Artifacts.txt#L542
[artifact-rune]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Artifacts.txt#L564
[artifact-stack]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Artifacts.txt#L662
[artifact-effects]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Artifacts.txt#L690
[artifact-stat]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Artifacts.txt#L802
[artifact-absence]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Artifact_Absence.txt#L8
[greatforge-menu]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Greatforge.txt#L35
[greatforge-purchase]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Greatforge_Internal.txt#L824
[greatforge-levelup]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Greatforge_Internal.txt#L1145
[boss-loot]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Public/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Stats/Generated/TreasureTable.txt#L948
[meditate]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_Ascension.txt#L252
[meditate-stat]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Public/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Stats/Generated/Data/Skill_Shout.txt#L3962
[interface-template]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Levels/AMER_TMPL_UI_GenericInstance/meta.lsb
[settings]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_ModSettings.txt#L68
[settings-values]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_UI_ModSettings_Internal.txt#L118
[controller-client]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Lua/ControllerDetectionClient.lua#L9
[controller-server]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Lua/ControllerDetectionServer.lua#L6
[controller-guide]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_TUT_Ascension_ControllerUse.txt#L15
[tooltip-compare]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Lua/ArtifactTooltips.lua#L23
[tooltip]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Lua/ArtifactTooltips.lua#L55
[epip]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Lua/BootstrapClient.lua#L7
[translation]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_TranslatedStrings.txt#L48
[chinese]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Localization/Chinese/chinese.xml#L1
[versioning]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Versioning.txt#L26
[origins-versioning]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_GLO_Versioning_ORI.txt#L20
[meditate-grant]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_ORI_GrantMeditate.txt#L7
[meditate-trigger]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Levels/FJ_FortJoy_Main/Triggers/36e5ee07-00e6-4840-83df-fa34b77cc687.lsf
[meditate-failsafe]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_ORI_OriginsConsiderations.txt#L84
[dallis]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/FTJ_DallisEvent_InvulHook.txt#L8
[immortal]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/_AMER_GEN_QrysProcs.txt#L2235
[mordus]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/RC_DW_AMER_MordusBoss.txt#L9
[arx]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/ARX_AMER_DivineTomb_DeathRoom_PuppetTag.txt#L8
[ending]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/Endgame_PrisonersDilemma_RemoveHarmfulStatusesHook.txt#L8
[test-goal]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_TEST_Internal.txt#L110
[arx-skill]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Public/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Stats/Generated/Data/Skill_Target.txt#L17
[restore-permanent]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Statuses.txt#L943
[collar]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_ORI_OriginsConsiderations.txt#L53
[reject-rune]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Runes.txt#L727
[bh-duration]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_BatteredAndHarried.txt#L344
[ward-trigger]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Ascension_Ward_ACT_DamageBuffer.txt#L8
[attributes]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GLO_Attributes.txt#L102
[modding-example]: modding/EEHelloWorld/Mods/EEHelloWorld_3aa6e740-fb80-4ffc-a793-c763c71f9257/Story/RawFiles/Lua/BootstrapServer.lua
[infuse-reqs]: unpacked/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Mods/Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0/Story/RawFiles/Goals/AMER_GEN_Source_Infusions.txt#L15
[ori-bless]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_ORI_AscPoints_Bless.txt#L22
[ori-spirit]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_ORI_AscPoints_SpiritVision.txt#L20
[ori-masters]: unpacked/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Mods/Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622/Story/RawFiles/Goals/AMER_ORI_AscPoints_SP.txt#L17
