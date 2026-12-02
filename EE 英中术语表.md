# Epic Encounters 英中术语表

以 `resource/EE 161 中文版` 的 Core 简体中文资源为底本，对照 `resource/EE Origins Beta` 的英文资源。两份 Core 包的模组版本都是 **1.3.5.8**，包内容不同。两份 Origins **1.0.6.6** 的 SHA-256 相同，共用同一份英文内容。

- **主译**用于新译文。备注列保留旧译异写、英文别名或适用语境。标为「暂译」的条目在旧包中没有找到可直接复用的名称。
- 核对原文时优先查本地化键、技能 ID 或神器 ID。旧译有分歧时使用表中主译。英文同名词按实际机制选词，例如技能 `Shatter` 用「粉碎」，抗性减益 `Shatter` 用「击碎」。
- 翻译完整文本时，以目标版本的数值、条件和效果为准。保留内容 ID、`[1]` 等占位符和原有格式标签。状态等级统一写作「虚弱III」，层数在句中写作「7层重创」。

## 技能和战斗术语

主要出处为 `AMER_Deltamods.lsb`、`AMER_Stats.lsb`、`AMER_Game.lsb`、`AMER_Tutorials.lsb`、`AMER_UI_Ascension.lsb` 和 `Public/.../Localization/Stats/` 下的技能与状态本地化。

| 英文 | 主译 | 备注 |
| --- | --- | --- |
| Source | 秘源 | 机制和资源语境 |
| Source Point / SP | 秘源点数 | 正文可写「1点秘源」。紧凑标签可保留 SP |
| Source Infusion / Source Infusions / SI | 秘源注能 | 统一技能名、注能说明和装备词缀。旧技能标题为「源力注能」 |
| Source Generation | 秘源再生 | 与秘源注能是两套机制 |
| Source Muted | 秘源封禁 | `AMER_Source_InfuseBlocked_SourceMuted` |
| Action Point / AP | 行动点数 | 紧凑标签可写「1 AP」 |
| AP Recovery | 行动点数恢复 | 旧文亦用「AP恢复」 |
| Start AP | 初始行动点数 | 与每回合的行动点数恢复区分 |
| Cooldown | 冷却时间 | `AMER_UI_Ascension_KeywordDesc_Adaptation` 等 |
| Empowered [Skill] | 强化〔技能名〕 | 沿用对应技能主译，例如「强化闪电链」 |
| Basic Attack | 普通攻击 | 旧文也写「普攻」 |
| Weapon Range | 武器范围 | `AMER_Deltamod_Range` |
| Radius | 半径 | 与施法距离 `Range` 区分 |
| Turn | 回合 | 角色的行动周期 |
| Round | 轮 | 战斗轮次。旧文有时也译「回合」 |
| Stack / Stacks | 层 | 例如「每层适应」「施加2层蹂躏」 |
| Tiered Status / Tiered Statuses | 层级状态 | 旧说明也写「堆叠状态」「分层堆叠」 |
| Reaction | 反应动作 | `AMER_Reaction_StatusText_Gen` |
| Ritual Reaction | 仪式反应动作 | `AMER_Reaction_StatusText_RitualReaction` |
| Flanked | 被夹击 | 与飞升「蔑视」的触发条件相关 |
| Dodge Fatigue | 闪避疲劳 | `AMER_Deltamod_DodgeFatigue` |
| Vitality | 生命值 | `AMER_Deltamod_Vitality` |
| Physical Armor | 物理护甲 | `Magic Armor` 统一用「魔法护甲」 |
| Magic Armor | 魔法护甲 | 旧说明也有「魔法护罩」 |
| Power | 能力 | EE 的属性。`Artifact Power` 固定用「神器威能」 |
| Strength | 力量 | 角色属性。飞升 `Force` 用「力」 |
| Finesse | 敏捷 | 角色属性。带 `Finesse` 的专名按机制核对 |
| Constitution | 体质 | |
| Wits | 智慧 | |
| Memory | 记忆 | |
| Initiative | 先攻 | |
| Accuracy | 命中率 | |
| Dodge / Dodge Chance | 闪避 / 闪避率 | 标签用「闪避」，百分比概率可用「闪避率」 |
| Critical Chance | 暴击率 | |
| Critical Damage | 暴击伤害 | |
| Lifesteal | 吸血 | `Paucity` 定义用「吸血」，旧词缀名用「生命偷取」 |
| Movement Speed | 移动速度 | |
| Air Damage / Air Resistance | 雷电伤害 / 雷电抗性 | |
| Earth Damage / Earth Resistance | 大地伤害 / 大地抗性 | |
| Fire Damage / Fire Resistance | 火焰伤害 / 火焰抗性 | |
| Water Damage / Water Resistance | 冰霜伤害 / 冰霜抗性 | `Water Surface` 在地表语境仍用「水」 |
| Poison Damage / Poison Resistance | 毒素伤害 / 毒素抗性 | |
| Physical Damage / Physical Resistance | 物理伤害 / 物理抗性 | |
| Piercing Damage / Piercing Resistance | 穿刺伤害 / 穿刺抗性 | |
| Elemental Damage / Elemental Resistance | 元素伤害 / 元素抗性 | |
| All Resist / All Resistances | 全抗性 | 旧词缀也写「所有抗性」 |
| Aerotheurge | 大气学派 | |
| Geomancer | 地卜学派 | |
| Huntsman | 神射学派 | |
| Hydrosophist | 水占学派 | |
| Necromancer | 死灵学派 | 在学派或数值语境使用 |
| Polymorph | 变形学派 | |
| Pyrokinetic | 烈火学派 | |
| Scoundrel | 刺杀学派 | |
| Summoning | 召唤学派 | |
| Warfare | 战场学派 | 旧技能说明也写「战场技艺」「战争技艺」 |
| Dual Wielding / Dual-Wielding | 双持 | |
| Ranged | 远程 | 武器能力 |
| Single-Handed / One-Handed | 单手 | 武器能力 |
| Two-Handed | 双手 | 武器能力 |
| Leadership | 领袖 | 光环称「领袖光环」 |
| Perseverance | 坚毅 | |
| Retribution | 报复 | |
| Lucky Charm | 幸运 | |
| Loremaster | 博学 | |
| Sneaking | 潜行 | |
| Telekinesis | 念力 | |
| Thievery | 盗窃 | |

## 状态与堆叠

主要出处为 `AMER_Stats.lsb` 和 `Status_*_DisplayName.lsb`。状态显示名优先用于技能、飞升和神器说明中的同一状态。

| 英文 | 主译 | 备注 |
| --- | --- | --- |
| Battered / Batter | 重创 | 物理伤害系堆叠。动词语境用「施加重创」 |
| Harried / Harry | 蹂躏 | 元素伤害系堆叠。动词语境用「施加蹂躏」 |
| Afflicted I–III | 折磨I–III | `Stats_AMER_Afflicted_*` |
| Ataxia | 失调 | |
| Bane | 灾祸 | 玄虚术士反应动作施加的状态 |
| Berserk | 狂暴 | 技能和其状态共用 |
| Blessed | 被祝福 | |
| Blessed Smoke | 祝福烟雾 | 旧状态标题也写「祝福之烟」。技能 `Blessed Smoke Cloud` 为「祝福烟云」 |
| Bleeding | 流血 | |
| Brittle | 易碎 | 元素堆叠 |
| Burning | 燃烧 | |
| Calcifying | 钙化 | 元素堆叠，和石化分开 |
| Charged | 带电 | 元素堆叠 |
| Chilled | 冻僵 | 原版状态语境。EE 的 `Brittle` 用「易碎」 |
| Clear-Minded | 冷静 | |
| Corroding | 腐蚀 | 独立状态 |
| Crippled I–III | 致残I–III | |
| Dazzled | 目眩 | |
| Decaying | 腐烂 | `AMER_DECAYING_STORY_DisplayName`，另见 `Vulnerable` |
| Deadened | 麻木 | |
| Disintegrating | 瓦解 | 状态名可写「瓦解：穿刺」等 |
| Electrocuted I–III | 带电I–III | 旧层级状态标题沿用「带电」，用级别和键与 `Charged` 消歧 |
| Entangled | 缠绕 | |
| Enwebbed I–III | 网缚I–III | |
| Exhausted I–III | 疲惫I–III | |
| Fortified | 魔盔甲 | 与技能 `Fortify` 同译 |
| Frostbitten | 冻伤 | `Stats_AMER_Frostbitten_Dragon`。另一显示名旧译「冰川覆盖」 |
| Frozen | 冻结 | |
| Glaciate | 冰川覆盖 | 统一到同名技能的旧标题。旧状态显示名另有「冻结」 |
| Hasted | 加速 | 技能 `Haste` 同译 |
| Hemorrhage | 大出血 | |
| Hypothermic I–III | 低温I–III | |
| Invisible | 隐身 | |
| Knocked Down | 击倒 | |
| Magic Shell | 冰霜护甲 | 取飞升说明的旧译。技能说明里的旧译「魔法护罩」容易和 `Magic Armor` 混用 |
| Maimed | 残废 | |
| Mangled I–III | 残破I–III | |
| Petrifying I–III | 石化I–III | |
| Plague | 瘟疫 | 状态语境，神器 `Pestilence` 的旧名同为「瘟疫」 |
| Poisoned | 中毒 | |
| Prepared | 预备状态 | 如 `Prepared +1` →「预备状态+1」 |
| Ruptured Tendons | 断筋 | 状态。技能 `Rupture Tendons` 为「撕裂肌腱」 |
| Scorched | 烧焦 | 元素堆叠 |
| Shatter | 击碎 | 抗性减益。技能 `Shout_IceBreaker` 为「粉碎」 |
| Slowed | 减速 | 旧技能说明偶尔用「缓慢」 |
| Squelched | 缄默 | |
| Stunned | 眩晕 | 原版状态。神器 `Vertigo` 的旧名也为「眩晕」 |
| Subjugated | 制伏 | 旧战斗反馈另用「制服」 |
| Suffocating | 窒息 | |
| Swarmed | 蜂拥 | |
| Taunted | 嘲讽 | 技能 `Provoke`「挑衅」施加的状态 |
| Terrified | 恐惧 | 层级状态。神器 `Dread` 的旧名同为「恐惧」 |
| Throttled | 扼喉 | |
| Transmogrified | 变形 | |
| Vulnerable | 脆弱 | 旧 XML 注释中可见原版 `Crippled`，EE 实际显示用「脆弱」 |
| Weakened | 虚弱 | |
| Wet | 潮湿 | |
| Acid | 酸蚀 | 状态。地表与元素注能语境中的 `Acid` 可用旧译「酸腐」 |

## 飞升术语

出处为 `AMER_UI_Ascension.lsb`、`AMER_KeywordStats.lsb` 和相关技能、状态本地化。

| 英文 | 主译 | 备注 |
| --- | --- | --- |
| Ascension | 飞升 | |
| Ascension Point / Ascension Points | 飞升点数 | |
| Aspect | 形态 | 飞升专用词。法术专名 `Aspect of the Bull` 等按技能表 |
| Embodiment / Embodiments | 具象 | 动词 `Embody` 可译「具象化」 |
| Node | 节点 | |
| The Core | 核心 | |
| Force | 力 | |
| Entropy | 熵 | |
| Form | 形 | |
| Inertia | 惯 | |
| Life | 命 | 飞升名称。`Vitality` 用「生命值」 |
| Basic Activation | 基础激活条件 | |
| Mercy | 怜悯 | 触发「仁慈」的技能。旧飞升定义用「怜悯」，旧技能标题用「仁慈」 |
| Fortress Abeyance | 搁置堡垒 | |
| Fortress Stockpile | 储备堡垒 | |

### 飞升关键词

全部 20 个关键词按 `AMER_UI_Ascension_KeywordDesc_*` 对照。括号和备注中的别名用于定位同一机制。

| 英文 | 主译 | 本地化键后缀 / 备注 |
| --- | --- | --- |
| Abeyance | 搁置 | `Abeyance` |
| Adaptation | 适应 | `Adaptation`，技能、层数和状态共用 |
| Benevolence | 仁慈 | `Benevolence`，由「怜悯」技能触发 |
| Celestial | 天文 | `Celestial`，反应动作 |
| Centurion | 百夫长 | `Centurion`，反应动作。飞升星簇 `The Centurion` 沿用同名 |
| Defiance | 蔑视 | `Defiance`。旧状态标题「挑衅」统一为「蔑视」。技能 `Provoke` 保留「挑衅」 |
| Disintegrate / Disintegrating | 瓦解 | `Disintegrate`，状态前缀同译 |
| Elementalist | 元素主义者 | `Elementalist`，反应动作 |
| Occultist | 玄虚术士 | `Occultist`，反应动作 |
| Paucity | 匮乏 | `Paucity` |
| Predator | 掠夺者 | `Predator`，反应动作 |
| Presence | 在场 | `Presence` |
| Prosperity | 繁荣 | `Prosperity` |
| Purity | 纯洁 | `Purity` |
| Violent Strike / Violent Strikes | 爆裂攻击 | `ViolentStrikes`，单复数共用 |
| Vitality Void | 生命虚空 | `VitalityVoid` |
| Volatile Armor | 挥发护甲 | `VolatileArmor`，与技能 `Reactive Armor`「活化护甲」区分 |
| Voracity | 贪婪 | `Voracity` |
| Ward | 守望 | `Ward` |
| Wither / Withered | 枯萎 | `Wither`，技能 `Horrid Wilting` 为「枯萎术」 |

### 飞升星簇

收录 60 个可选星簇。出处为 `AMER_UI_Ascension.lsb`，键由 `AMER_UI_Ascension_`、星簇 ID 和 `_Title` 拼成。中文标题沿用旧版斜杠前的名称。

| 分支 · 阶层 | 英文 | 主译 | 星簇 ID | 备注 |
| --- | --- | --- | --- | --- |
| 力 · 1 | The Hatchet | 斧头 | `Force_TheHatchet` |  |
| 力 · 1 | The Hornet | 大黄蜂 | `Force_TheHornet` |  |
| 力 · 1 | The Serpent | 蛇 | `Force_TheSerpent` |  |
| 力 · 1 | The Falcon | 隼 | `Force_TheFalcon` |  |
| 力 · 2 | The Scorpion | 蝎子 | `Force_TheScorpion` |  |
| 力 · 2 | The Manticore | 曼提柯尔 | `Force_TheManticore` |  |
| 力 · 2 | The Arcanist | 阿堪尼斯特 | `Force_TheArcanist` |  |
| 力 · 2 | The Tiger | 老虎 | `Force_TheTiger` |  |
| 力 · 2 | The Archer | 弓箭手 | `Force_TheArcher` |  |
| 力 · 3 | The Conqueror | 征服者 | `Force_TheConqueror` |  |
| 力 · 3 | The Kraken | 海怪 | `Force_TheKraken` |  |
| 力 · 3 | Wrath | 愤怒 | `Force_Wrath` |  |
| 熵 · 1 | The Fly | 苍蝇 | `Entropy_TheFly` |  |
| 熵 · 1 | The Wolf | 狼 | `Entropy_TheWolf` |  |
| 熵 · 1 | The Vulture | 秃鹫 | `Entropy_TheVulture` |  |
| 熵 · 1 | The Crow | 乌鸦 | `Entropy_TheCrow` |  |
| 熵 · 2 | The Supplicant | 乞讨者 | `Entropy_TheSupplicant` |  |
| 熵 · 2 | The Imp | 小恶魔 | `Entropy_TheImp` |  |
| 熵 · 2 | The Hyena | 鬣狗 | `Entropy_TheHyena` |  |
| 熵 · 2 | Extinction | 灭绝 | `Entropy_Extinction` |  |
| 熵 · 2 | Blood Ape | 血猿 | `Entropy_BloodApe` |  |
| 熵 · 3 | Death | 死亡 | `Entropy_Death` |  |
| 熵 · 3 | Decay | 腐烂 | `Entropy_Decay` |  |
| 熵 · 3 | Demilich | 半巫妖 | `Entropy_Demilich` |  |
| 形 · 1 | The Key | 钥匙 | `Form_TheKey` |  |
| 形 · 1 | The Nautilus | 鹦鹉螺 | `Form_TheNautilus` |  |
| 形 · 1 | The Silkworm | 蚕 | `Form_TheSilkworm` |  |
| 形 · 1 | The Chalice | 圣餐杯 | `Form_TheChalice` | 英文资源也有拼写 `The Challice` |
| 形 · 2 | The Gryphon | 狮鹫 | `Form_TheGryphon` |  |
| 形 · 2 | Wealth | 富翁 | `Form_Wealth` | 飞升标题用「富翁」。同名独立状态 `AMER_WEALTH_FORCEDEXCHANGE` 的旧标题为「财富」 |
| 形 · 2 | The Basilisk | 巴西利斯克 | `Form_TheBasilisk` |  |
| 形 · 2 | The Dragon | 龙 | `Form_TheDragon` |  |
| 形 · 2 | Doppelganger | 二重身 | `Form_Doppelganger` |  |
| 形 · 3 | Cerberus | 刻尔柏洛斯 | `Form_Cerberus` |  |
| 形 · 3 | Sphinx | 斯芬克斯 | `Form_Sphinx` |  |
| 形 · 3 | The Ritual | 仪式 | `Form_TheRitual` |  |
| 惯 · 1 | The Armadillo | 犰狳 | `Inertia_TheArmadillo` |  |
| 惯 · 1 | The Auroch | 野牛 | `Inertia_TheAuroch` |  |
| 惯 · 1 | The Guardsman | 卫兵 | `Inertia_TheGuardsman` | 英文资源也有拼写 `The Gaurdsman` |
| 惯 · 1 | The Crab | 螃蟹 | `Inertia_TheCrab` |  |
| 惯 · 2 | The Centurion | 百夫长 | `Inertia_TheCenturion` |  |
| 惯 · 2 | The Rhinoceros | 犀牛 | `Inertia_TheRhinoceros` |  |
| 惯 · 2 | The Casque | 头盔 | `Inertia_TheCasque` |  |
| 惯 · 2 | The Hippopotamus | 河马 | `Inertia_TheHippopotamus` |  |
| 惯 · 2 | The Gladiator | 剑士 | `Inertia_TheGladiator` |  |
| 惯 · 3 | Champion | 斗士 | `Inertia_Champion` |  |
| 惯 · 3 | Fortress | 堡垒 | `Inertia_Fortress` |  |
| 惯 · 3 | The Arena | 竞技场 | `Inertia_TheArena` |  |
| 命 · 1 | The Rabbit | 兔子 | `Life_TheRabbit` |  |
| 命 · 1 | The Hind | 雌鹿 | `Life_TheHind` |  |
| 命 · 1 | The Lizard | 蜥蜴 | `Life_TheLizard` |  |
| 命 · 1 | The Beetle | 甲虫 | `Life_TheBeetle` |  |
| 命 · 2 | Pegasus | 珀加索斯 | `Life_Pegasus` | 旧战斗日志也写「珀伽索斯」 |
| 命 · 2 | The Stag | 牡鹿 | `Life_TheStag` |  |
| 命 · 2 | The Huntress | 女猎人 | `Life_TheHuntress` |  |
| 命 · 2 | The Nymph | 仙女 | `Life_TheNymph` |  |
| 命 · 2 | The Enchantress | 女巫 | `Life_TheEnchantress` |  |
| 命 · 3 | Splendor | 异彩 | `Life_Splendor` |  |
| 命 · 3 | The Goddess | 女神 | `Life_TheGoddess` |  |
| 命 · 3 | Hope | 希望 | `Life_Hope` |  |

## 神器系统

| 英文 | 主译 | 旧译出处 / 用法 |
| --- | --- | --- |
| Artifact | 神器 | `AMER_Gamble_Done_6` |
| Artifact Power | 神器威能 | `AMER_DELDUM_ARTIFACTPOWER_DisplayName` |
| Artifact Focus | 神器聚合 | `AMER_Artifacts_MustEquipToRune` |
| Artifact Rune | 神器符文 | `AMER_Artifacts_TryRune_IncompatibleSlot` |
| Focalize / Focalized | 聚合 / 已聚合 | `AMER_UI_Greatforge_Title_Focalize` |
| Focused [Artifact] / Focus of [Artifact] | 聚合：〔神器名〕 | 聚合物品标题格式，按下表套用装备主译 |
| The Greatforge | 伟大锻造炉 | `AMER_UI_Greatforge_MainHub_Title` |

### 神器名称

收录 104 件登记在 `AMER_GLO_Artifacts.txt` 的神器。按模板和装备组定位 `ItemProgression.lsb` 的装备标题，并与 `AMER_Artifacts.lsb` 的名称交叉核对。

| 英文装备名 | 主译 | 神器 ID | 备注 |
| --- | --- | --- | --- |
| Absence | 缺席 | `Artifact_Absence` |  |
| Abyss | 深渊 | `Artifact_Abyss` |  |
| Adamant | 坚石 | `Artifact_Adamant` | 装备旧译。对应神器状态旧译「硬石」 |
| Amaranthine Bulwark | 不死的筑垒保护 | `Artifact_AmaranthineBulwark` |  |
| Angel's Egg | 天使之蛋 | `Artifact_AngelsEgg` |  |
| Anomaly | 异常 | `Artifact_Deck` | `Deck` 是内部简称。实际装备标题为 `Anomaly` |
| Antediluvian Carapace | 上古之甲 | `Artifact_AntediluvianCarapace` | 与 `Anomaly`「异常」是不同装备。部分导出会受聚合模板键重用影响 |
| Apothecary's Guile | 药剂师指南 | `Artifact_ApothecarysGuile` | 旧神器名称表另译「药剂师的指南」 |
| Arcturus | 大角星 | `Artifact_Arcturus` |  |
| Austerity | 简朴 | `Artifact_Austerity` |  |
| Blackglass Brand | 黑玻璃烙印 | `Artifact_BlackglassBrand` |  |
| Bloodforge | 血炉 | `Artifact_Bloodforge` |  |
| Bounty Hunter | 赏金猎人 | `Artifact_BountyHunter` |  |
| Carnality | 色欲 | `Artifact_Carnality` |  |
| Cataclysm | 激变 | `Artifact_Cataclysm` |  |
| Charity | 施舍 | `Artifact_Charity` |  |
| Consecration | 奉献 | `Artifact_Consecration` |  |
| Convergence | 融合 | `Artifact_Convergence` |  |
| Coruscating Silks | 闪光的丝绸 | `Artifact_CorruscatingSilks` |  |
| Desperation | 绝望 | `Artifact_Desperation` | 对应神器状态旧译「绝境」 |
| Dominion | 支配 | `Artifact_Dominion` |  |
| Dread | 恐惧 | `Artifact_Dread` |  |
| Drog's Luck | 德罗格幸运 | `Artifact_DrogsLuck` |  |
| Eclipse | 日蚀 | `Artifact_Eclipse` |  |
| Empyrean Vestments | 苍天法衣 | `Artifact_EmpyreanVestments` |  |
| Ether Tide | 醚之潮汐 | `Artifact_EtherTide` |  |
| Exaltation | 升华 | `Artifact_Exaltation` |  |
| Expedition | 远征 | `Artifact_Expedition` |  |
| Eye of the Storm | 暴风之眼 | `Artifact_EyeOfTheStorm` | 旧战斗统计另译「风暴之眼」 |
| Face of the Fallen | 亡者的面孔 | `Artifact_FaceOfTheFallen` |  |
| Famine | 饥荒 | `Artifact_Famine` |  |
| Fecundity | 肥沃 | `Artifact_Fecundity` |  |
| Fist of Decay | 腐朽之拳 | `Artifact_FistOfDecay` |  |
| Ghostflame | 鬼火焰 | `Artifact_Ghostflame` |  |
| Giant's Skull | 巨人的颅骨 | `Artifact_GiantsSkull` |  |
| Glacier | 冰川 | `Artifact_Glacier` |  |
| Gluttony | 饕餮 | `Artifact_Gluttony` |  |
| Godspeed | 神佑 | `Artifact_Godspeed` |  |
| Goldforge | 金炉 | `Artifact_Goldforge` |  |
| Golem | 傀儡 | `Artifact_Golem` |  |
| Gram, Sword of Grief | 格拉姆，哀叹之剑 | `Artifact_GramSwordOfGrief` | 旧写「格拉姆-哀叹之剑」、「格拉姆, 哀叹之剑」，统一中文标点 |
| Hibernaculum | 蛰伏 | `Artifact_Hibernaculum` |  |
| Impetus | 动力 | `Artifact_Impetus` |  |
| Infernal Contract | 地狱契约 | `Artifact_InfernalContract` |  |
| Iron Maiden | 铁处女 | `Artifact_IronMaiden` |  |
| Judgement | 审判 | `Artifact_Judgement` |  |
| Kudzu | 野葛 | `Artifact_Kudzu` |  |
| Lambent Blade | 摇曳之刃 | `Artifact_LambentBlade` |  |
| Leper | 麻风病人 | `Artifact_Leper` |  |
| Leviathan | 利维坦 | `Artifact_Leviathan` |  |
| Lightspire | 光之尖塔 | `Artifact_Lightspire` |  |
| Malice | 怨恨 | `Artifact_Malice` |  |
| Malleus Maleficarum | 女巫之锤 | `Artifact_MalleusMaleficarum` |  |
| Mirage | 幻景 | `Artifact_Mirage` |  |
| Misery | 苦难 | `Artifact_Misery` |  |
| Momentum | 势头 | `Artifact_Momentum` | 取神器名称表旧译。装备表另译「激励」 |
| Mountain | 山 | `Artifact_Mountain` |  |
| Necromancer's Raiment | 死灵法师的衣服 | `Artifact_NecromancersRaiment` |  |
| Nemesis | 涅墨西斯 | `Artifact_Nemesis` |  |
| Nightmare | 梦魇 | `Artifact_Nightmare` |  |
| Nihility | 虚无 | `Artifact_Nihility` |  |
| Obelisk | 方尖碑 | `Artifact_Obelisk` |  |
| Occam | 奥卡姆 | `Artifact_Occam` |  |
| Onslaught | 疾风迅击 | `Artifact_Onslaught` | 取对应状态和同名技能旧译。装备表旧写「疾风迅疾」 |
| Ouroboros | 衔尾蛇 | `Artifact_Ouroboros` |  |
| Paragon | 帕拉贡 | `Artifact_Paragon` |  |
| Pariah | 贱民 | `Artifact_Pariah` |  |
| Pestilence | 瘟疫 | `Artifact_Pestilence` |  |
| Prismatic Barrier | 柱状的屏障 | `Artifact_PrismaticBarrier` |  |
| Prophecy | 预言 | `Artifact_Prophecy` |  |
| Pyre | 火葬柴堆 | `Artifact_Pyre` | 取神器名称表旧译。装备表旧写「火莽柴堆」 |
| Rapture | 销魂 | `Artifact_Rapture` |  |
| Red Orison | 红色祈祷 | `Artifact_RedOrison` |  |
| Rod of Abeyance | 搁置棒 | `Artifact_RodOfAbeyance` |  |
| Rod of Command | 命令棒 | `Artifact_RodOfCommand` |  |
| Rod of Conviction | 定罪棒 | `Artifact_RodOfConviction` |  |
| Salamander | 蝾螈 | `Artifact_Salamander` |  |
| Sanguine Harvest | 血腥收获 | `Artifact_SanguineHarvest` |  |
| Seraph | 六翼天使 | `Artifact_Seraph` |  |
| Serenity | 宁静 | `Artifact_Serenity` |  |
| Silkclimb | 攀丝 | `Artifact_Silkclimb` |  |
| Smother | 窒息 | `Artifact_Smother` |  |
| The Butcher's Disciple | 屠夫的信徒 | `Artifact_ButchersDisciple` |  |
| The Butcher's Will | 屠夫的意志 | `Artifact_ButchersWill` |  |
| The Cannibal | 食人者 | `Artifact_Cannibal` |  |
| The Chthonian | 幽冥 | `Artifact_Chthonian` |  |
| The Crucible | 坩埚 | `Artifact_Crucible` |  |
| The Jaguar | 美洲豹 | `Artifact_Jaguar` |  |
| The Locust Crown | 蝗虫王冠 | `Artifact_LocustCrown` |  |
| The Savage | 野蛮人 | `Artifact_Savage` |  |
| The Vault | 保险库 | `Artifact_Vault` |  |
| Thirst | 渴望 | `Artifact_Thirst` |  |
| Thorn Halo | 荆棘光环 | `Artifact_ThornHalo` |  |
| Trample | 践踏 | `Artifact_Trample` |  |
| Tundra | 冻土 | `Artifact_Tundra` |  |
| Urgency | 紧急 | `Artifact_Urgency` |  |
| Vertigo | 眩晕 | `Artifact_Vertigo` |  |
| Vortex | 漩涡 | `Artifact_Vortex` |  |
| Wendigo | 温迪戈 | `Artifact_Wendigo` |  |
| Winter's Grasp | 寒冬之握 | `Artifact_WintersGrasp` |  |
| Wraith | 幽灵 | `Artifact_Wraith` |  |
| Zeal | 热情 | `Artifact_Zeal` |  |
| Zenith | 顶点 | `Artifact_Zenith` |  |
| Zodiac | 黄道十二宫 | `Artifact_Zodiac` |  |

## 技能名称

收录当前检索资源中的 298 个技能显示名称，覆盖 368 个技能 ID。旧译主要来自 `Public/.../Localization/Stats/*_DisplayName.lsb`，按 `SkillData.DisplayName` 的键和句柄核对。同名技能放在一行。4 个没有对应旧名的 Origins 技能标为「暂译」。

### 大气学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Aerosphere | 大气 | `Shout_BreathingBubble`<br>`Target_AMER_BreathingBubble` |  |
| Apportation | 隔空取物 | `Target_Apportation` |  |
| Blessed Smoke Cloud | 祝福烟云 | `Target_BlessedSmokeCloud` |  |
| Blinding Radiance | 致盲之光 | `Shout_BlindingRadiance`<br>`Shout_BlindingRadiance_Infus_1`<br>`Shout_BlindingRadiance_Infus_2`<br>`Shout_BlindingRadiance_Infus_3` |  |
| Chain Lightning | 闪电链 | `Projectile_ChainLightning` |  |
| Closed Circuit | 环电结界 | `Shout_ElectricFence`<br>`Shout_ElectricFence_NEW` |  |
| Dazing Bolt | 天降霹雳 | `ProjectileStrike_DazingBolt` |  |
| Empowered Chain Lightning | 强化闪电链 | `Projectile_ChainLightning_Empowered` |  |
| Empowered Lightning Bolt | 强化闪电术 | `Projectile_LightningBolt_Empowered` |  |
| Empowered Netherswap | 强化幽冥换位 | `Teleportation_Netherswap_Empowered` |  |
| Erratic Wisp | 应激传送 | `Target_Windwalker` |  |
| Evasive Aura | 闪避光环 | `Shout_EvasiveAura` |  |
| Favourable Wind | 乘风之势 | `Shout_FavourableWind` |  |
| Lightning Bolt | 闪电术 | `Projectile_AMER_SCRIPT_ElectricFence`<br>`Projectile_LightningBolt` |  |
| Mass Aerosphere | 群体大气 | `Shout_MassBreathingBubbles` |  |
| Netherswap | 幽冥换位 | `Teleportation_IncarnateNetherswap`<br>`Teleportation_Netherswap` |  |
| Pressure Spike | 电压尖峰 | `Target_PressureSpike` |  |
| Shocking Touch | 电击之触 | `Target_ShockingTouch` |  |
| Smoke Cover | 烟雾护身 | `Shout_SmokeCover` |  |
| Superconductor | 超导效应 | `Projectile_Superconductor` |  |
| Teleportation | 传送术 | `Teleportation_FreeFall`<br>`Teleportation_IncarnateFreeFall` |  |
| Thunder Storm | 雷霆风暴 | `Storm_Lightning` |  |
| Thunderstorm | 雷霆风暴 | `Target_AMER_Storm_Lightning` |  |
| Thunderstorm: Relocate | 雷霆风暴：重新定位 | `Target_AMER_Storm_Lightning_Move` |  |
| Tornado | 飓风术 | `Tornado_Air` |  |
| Uncanny Evasion | 神奇闪避 | `Target_EvasiveManeuver` |  |
| Vacuum Aura | 真空光环 | `Shout_VacuumAura`<br>`Shout_VacuumAura_Infus_1`<br>`Shout_VacuumAura_Infus_2` |  |
| Vacuum Touch | 真空之触 | `Target_VacuumTouch` |  |
| Vaporize | 蒸发 | `Target_Vaporize` | 旧词缀也写「汽化（蒸发）」 |

### 地卜学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Acid Spores | 酸蚀孢子 | `Projectile_CON00_SetBonus` | **暂译** |
| Contamination | 剧毒污染 | `Shout_Contamination` |  |
| Corrosive Spray | 腐蚀喷雾 | `Cone_AMER_SCRIPT_CorrosiveSpray`<br>`Cone_AMER_SCRIPT_CorrosiveSpray_Infusion_2`<br>`Cone_CorrosiveSpray` |  |
| Corrosive Touch | 腐蚀之触 | `Target_CorrosiveTouch` |  |
| Dust Blast | 沙尘暴 | `Projectile_DustBlast` |  |
| Earthquake | 地震 | `Quake_Earthquake` |  |
| Empowered Living Wall | 强化毒藤之墙 | `Wall_LivingWall_Empowered_2`<br>`Wall_LivingWall_Empowered_3` |  |
| Empowered Magical Poison Dart | 强化魔法毒镖 | `Projectile_PoisonDartStart_Empowered` |  |
| Empowered Throw Dust | 强化扬尘 | `Projectile_ThrowDust_Empowered` |  |
| Fortify | 魔盔甲 | `Target_Fortify` |  |
| Fossil Strike | 落石术 | `Projectile_PyroclasticRock` |  |
| Impalement | 尖刺地狱 | `Target_RockSpikes` |  |
| Living Wall | 毒藤之墙 | `Wall_LivingWall` |  |
| Magical Poison Dart | 魔法毒镖 | `Projectile_AMER_SCRIPT_PoisonDartStart_Infusion_2`<br>`Projectile_PoisonDartStart` |  |
| Mass Oily Carapace | 群体油性覆甲 | `Shout_MassOilyCarapace` |  |
| Mend Metal | 金属修复 | `Shout_MendMetal` |  |
| Miasma | 瘴气 | `Shout_PoisonWave` |  |
| Oily Carapace | 油性覆甲 | `Shout_OilyCarapace`<br>`Target_AMER_OilyCarapace` |  |
| Pyroclastic Eruption | 大地之怒 | `Projectile_PyroclasticEruption` |  |
| Reactive Armor | 活化护甲 | `Shout_ReactiveArmor` |  |
| Siphon Poison | 毒素虹吸 | `Shout_SiphonPoison` |  |
| Throw Dust | 扬尘 | `Projectile_AMER_SCRIPT_ThrowDust_Infusion_2`<br>`Projectile_ThrowDust` |  |
| Trigger Spores | 引爆孢子 | `Shout_CON00_ActivateSpores` | **暂译** |
| Turn to Oil | 转化为油 | `Target_Condense` |  |
| Venom Coating | 淬毒 | `Shout_VenomCoating` |  |
| Venomous Aura | 浸毒光环 | `Shout_VenomousAura` |  |
| Virulent Spores | 剧毒孢子 | `Projectile_AMER_SCRIPT_AcidSpores_Infusion_3`<br>`Projectile_AcidSpores` |  |
| Worm Tremor | 蠕虫温床 | `Target_WormTremor` |  |

### 神射学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Arrow Spray | 连珠箭 | `Projectile_ArrowSpray` |  |
| Arrow Storm | 箭矢风暴 | `ProjectileStrike_RainOfArrows` |  |
| Assassinate | 暗箭伤人 | `Projectile_AMER_SCRIPT_Snipe_Infusion_1`<br>`Projectile_AMER_SCRIPT_Snipe_Infusion_2`<br>`Projectile_AMER_SCRIPT_Snipe_Infusion_3`<br>`Projectile_Snipe` |  |
| Ballistic Shot | 远距射击 | `Projectile_AMER_SCRIPT_BallisticShot_Infusion_2`<br>`Projectile_AMER_SCRIPT_BallisticShot_Infusion_3`<br>`Projectile_BallisticShot` |  |
| Barrage | 弹幕箭 | `Projectile_AMER_SCRIPT_Multishot_Infusion_1`<br>`Projectile_AMER_SCRIPT_Multishot_Infusion_3`<br>`Projectile_Multishot` |  |
| Elemental Arrowheads | 元素箭头 | `Target_ElementalArrowheads` |  |
| Empowered Arrow Spray | 强化连珠箭 | `Projectile_ArrowSpray_Empowered_2`<br>`Projectile_ArrowSpray_Empowered_3` |  |
| Fairy Fire | 仙火 | `Projectile_Mark` |  |
| Farsight | 远眺术 | `Target_Farsight` |  |
| First Aid | 急救术 | `Target_FirstAid` |  |
| Marksman's Fang | 穿甲射击 | `Projectile_PiercingShot` |  |
| Pin Down | 致残射击 | `Projectile_PinDown` |  |
| Reactive Shot | 反应射击 | `Target_ReactionShot` |  |
| Ricochet | 弹射箭 | `Projectile_Ricochet` | 技能说明中也写 `Ricochet Shot` |
| Sky Shot | 凌空射击 | `Projectile_SkyShot` |  |
| Tactical Retreat | 战术位移 | `Jump_DEV06_DevourerJump`<br>`Jump_TacticalRetreat` | Origins 变体沿用同名技能旧译 |

### 水占学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Arcane Stitch | 奥术充能 | `Target_ArcaneStitch` |  |
| Armour of Frost | 冰霜护甲 | `Target_FrostyShell` |  |
| Blizzard | 暴风雪 | `Target_AMER_Storm_Blizzard` |  |
| Blizzard: Relocate | 暴风雪：重新定位 | `Target_AMER_Storm_Blizzard_Move` |  |
| Cleanse Wounds | 清洗伤口 | `Target_CleanseWounds`<br>`Target_CleanseWounds_Empowered` |  |
| Cryogenic Stasis | 冰体守护 | `Target_CryogenicStasis` |  |
| Cryotherapy | 寒霜覆骨 | `Shout_Cryotherapy`<br>`Target_AMER_Cryotherapy` |  |
| Deep Freeze | 深度冻结 | `Cone_AMER_SCRIPT_Shatter_Infusion_2`<br>`Cone_Shatter` |  |
| Empowered Rain | 强化降雨 | `Rain_Water_Empowered`<br>`Rain_Water_Empowered_3` |  |
| Empowered Steam Lance | 强化痊愈之雾 | `Cone_SteamLance_Empowered` |  |
| Empowered Winter Blast | 强化凛冬爆炸 | `Target_WinterBlast_Empowered` |  |
| Empyrean Tears | 最高天之泪 | `Shout_HealingTears`<br>`Shout_HealingTears_Infus_3` |  |
| Glaciate | 冰川覆盖 | `Shout_GlobalCooling` | 旧同名状态有「冻结」 |
| Hail Storm | 冰雪风暴 | `ProjectileStrike_AMER_SCRIPT_HailAttack`<br>`ProjectileStrike_AMER_SCRIPT_HailAttack_Infus2`<br>`ProjectileStrike_AMER_SCRIPT_HailAttack_Infus3`<br>`ProjectileStrike_HailAttack` |  |
| Hail Strike | 冰雹打击 | `ProjectileStrike_HailStrike` |  |
| Ice Fan | 寒冰碎片 | `Projectile_AMER_SCRIPT_IceFan_Infusion_2`<br>`Projectile_AMER_SCRIPT_IceFan_NoFF`<br>`Projectile_IceFan` |  |
| Luminous Ritual | 明净仪式 | `Projectile_ChainHeal` |  |
| Mass Cleanse Wounds | 群体清洗伤口 | `Shout_MassCleanseWounds` |  |
| Mass Cryotherapy | 群体寒霜覆骨 | `Shout_MassCryotherapy` |  |
| Rain | 降雨 | `Rain_Water` |  |
| Restoration | 恢复 | `Target_Restoration` |  |
| Shatter | 粉碎 | `Shout_IceBreaker` | 技能。抗性减益 `Shatter` 为「击碎」 |
| Soothing Cold | 抚慰寒波 | `Shout_FrostAura` |  |
| Steam Lance | 痊愈之雾 | `Cone_AMER_SCRIPT_SteamLance_Cleanse`<br>`Cone_AMER_SCRIPT_SteamLance_Damage`<br>`Cone_AMER_SCRIPT_SteamLance_Heal`<br>`Cone_AMER_SCRIPT_SteamLance_Surface`<br>`Cone_AMER_SCRIPT_SteamLance_Surface_Infus1`<br>`Cone_SteamLance` |  |
| Vampiric Hunger | 猩红饥渴 | `Target_VampiricHunger` |  |
| Vampiric Hunger Aura | 猩红饥渴光环 | `Shout_VampiricHungerAura` |  |
| Winter Blast | 凛冬爆炸 | `Target_WinterBlast` |  |

### 死灵学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Accursed Vessel | 被诅咒的宿主 | `Target_BloatedCorpse_TheSupplicant` |  |
| Black Shroud | 诅咒黑雾 | `Target_BlackShroud` |  |
| Blood Storm | 鲜血风暴 | `Storm_Blood` |  |
| Blood Sucker | 噬血再生 | `Target_BloodBubble` | 旧词缀也写「嗜血再生」 |
| Bone Cage | 灵骨护体 | `Shout_BoneCage` |  |
| Corpse Explosion | 尸爆 | `Target_CorpseExplosion` |  |
| Corpse Mastery | 掌握尸体 | `Target_AMER_CorpseMastery` |  |
| Death Instinct | 死亡本能 | `Target_DeathWish` |  |
| Decaying Touch | 腐烂之触 | `Target_DecayingTouch` |  |
| Empowered Black Shroud | 强化诅咒黑雾 | `Target_BlackShroud_Empowered` |  |
| Empowered Decaying Touch | 强化腐烂之触 | `Target_DecayingTouch_Empowered_2`<br>`Target_DecayingTouch_Empowered_3` |  |
| Empowered Raise Bloated Corpse | 强化操纵尸体 | `Target_BloatedCorpse_Empowered` |  |
| Finger of Death | 死亡之指 | `Projectile_AMER_FingerOfDeath` |  |
| Grasp of the Starved | 饿鬼缠身 | `Target_GraspOfTheStarved` |  |
| Horrid Wilting | 枯萎术 | `Target_AMER_HorridWilting` |  |
| Infect | 传染疾病 | `Target_Infect` |  |
| Last Rites | 临终仪式 | `Teleportation_LastRites` |  |
| Mosquito Swarm | 蚊群肆虐 | `Target_MosquitoSwarm` |  |
| Necrotheosis | 命悬一线 | `Target_DeathsDoor` |  |
| Raining Blood | 血雨 | `Rain_Blood` |  |
| Raise Bloated Corpse | 操纵尸体 | `Target_BloatedCorpse` |  |
| Raise Bone Widow | 操纵白骨寡妇 | `Summon_BonePile` |  |
| Scourge | 灾厄 | `Target_AMER_Storm_Scourge` |  |
| Scourge: Relocate | 灾厄：重新定位 | `Target_AMER_Storm_Scourge_Move` |  |
| Shackles Of Pain | 苦痛枷锁 | `Target_ShacklesOfPain` |  |
| Silencing Stare | 沉默凝视 | `Cone_AMER_SCRIPT_SilencingStare_Infusion_2`<br>`Cone_SilencingStare` |  |
| Summon Accursed Vessel | 召唤被诅咒的宿主 | `Summon_AMER_AccursedVessel` |  |
| Totems of the Necromancer | 死灵图腾 | `Shout_NecromancerTotems` |  |

### 变形学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Acclimate | 服水土 | `Target_AMER_Acclimate` |  |
| Apotheosis | 化身成神 | `Shout_Apotheosis` |  |
| Aspect of the Bull | 牛形态 | `Shout_BullHorns` |  |
| Aspect of the Eagle | 鹰形态 | `Shout_Wings` |  |
| Aspect of the Gorgon | 美杜莎形态 | `Shout_MedusaHead` |  |
| Aspect of the Spider | 蜘蛛形态 | `Shout_SpiderLegs` |  |
| Chameleon Cloak | 变色龙伪装 | `Shout_ChameleonSkin` |  |
| Empowered Tentacle Lash | 强化鞭挞之触 | `Target_TentacleLash_Empowered` |  |
| Equalise | 均衡领域 | `Target_Equalize` |  |
| Flaming Skin | 炙热肌肤 | `Shout_FlamingSkin` |  |
| Forced Exchange | 强制交换 | `Target_DemonicBargain`<br>`Target_DemonicBargain_Wealth` |  |
| Heart of Steel | 钢铁之心 | `Shout_SteelSkin` |  |
| Ice Skin | 寒冰肌肤 | `Shout_IceSkin` |  |
| Jellyfish Skin | 水母肌肤 | `Shout_JellyfishSkin` |  |
| Poisonous Skin | 毒性肌肤 | `Shout_PoisonousSkin` |  |
| Revert To Original Form | 回归原始形态 | `Shout_CancelPolymorphism` |  |
| Ruin | 毁灭 | `Target_StripResistance` |  |
| Skin Graft | 改头换面 | `Shout_ShedSkin` |  |
| Tentacle Lash | 鞭挞之触 | `Target_TentacleLash` |  |
| Terrain Transmutation | 地表转换 | `Teleportation_SwapGround` |  |
| Transmogrify | 变形 | `Target_ChickenTouch` |  |
| Turn Into a Dwarf | 化身矮人 | `Shout_PolymorphIntoDwarf` |  |
| Turn Into a Elf | 化身精灵 | `Shout_PolymorphIntoElf` |  |
| Turn Into a Human | 化身人类 | `Shout_PolymorphIntoHuman` |  |
| Turn Into a Lizard | 化身蜥蜴人 | `Shout_PolymorphIntoLizard` |  |

### 烈火学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Deploy Mass Traps | 多重爆炸陷阱 | `Projectile_DeployMassTraps` |  |
| Empowered Fire Whip | 强化火焰之鞭 | `Target_FireWhip_Empowered` |  |
| Empowered Ignition | 强化引燃 | `Shout_Ignition_Empowered` |  |
| Empowered Ignition: Splendor | 强化引燃：异彩 | `Shout_Ignition_Splendor` |  |
| Empowered Incandescent Ray | 强化阳炎射线 | `Zone_LaserRay_Empowered` |  |
| Empowered Meteor Shower | 强化流星火雨 | `ProjectileStrike_MeteorShower_Empowered` |  |
| Empowered Throw Explosive Trap | 强化投掷爆炸陷阱 | `Projectile_LaunchExplosiveTrap_Empowered_1`<br>`Projectile_LaunchExplosiveTrap_Empowered_2` |  |
| Epidemic Of Fire | 燎原之焰 | `Projectile_AMER_SCRIPT_InfectiousFlame`<br>`Projectile_AMER_SCRIPT_InfectiousFlame_Infusion_2`<br>`Projectile_InfectiousFlame` |  |
| Fire Brand | 火灵附魔 | `Shout_FireBrand` |  |
| Fire Whip | 火焰之鞭 | `Target_FireWhip` |  |
| Fireball | 火球术 | `Projectile_Fireball` |  |
| Flaming Tongues | 火舌环绕 | `Shout_FlamingTongues`<br>`Shout_FlamingTongues_Infus_1`<br>`Shout_FlamingTongues_Infus_2`<br>`Shout_FlamingTongues_Infus_3` |  |
| Haste | 加速 | `Target_Haste` |  |
| Ignition | 引燃 | `Shout_Ignition` |  |
| Immolation | 献祭 | `Target_FlamingCrescendo` |  |
| Incandescent Ray | 阳炎射线 | `Zone_LaserRay` |  |
| Infernal Effigy | 地狱的雕像 | `Target_Fireblood` |  |
| Mass Corpse Explosion | 群体尸爆 | `Shout_MassCorpseExplosion` |  |
| Mass Sabotage | 群体破坏 | `Target_MassSabotage` |  |
| Master Of Sparks | 火花大师 | `Target_MasterOfSparks` |  |
| Meteor Shower | 流星火雨 | `ProjectileStrike_MeteorShower` |  |
| Peace of Mind | 心静神宁 | `Target_BurnMyEyes` |  |
| Searing Daggers | 灼烧匕首 | `Projectile_AMER_SCRIPT_FlamingDaggers_Infusion_2`<br>`Projectile_FlamingDaggers` |  |
| Sparking Swings | 火花飞溅 | `Shout_SlugSparkingSwings`<br>`Shout_SparkingSwings` |  |
| Spontaneous Combustion | 自燃 | `Target_SpontaneousCombustion` |  |
| Supernova | 超新星 | `Shout_Supernova` |  |
| Throw Explosive Trap | 投掷爆炸陷阱 | `Projectile_LaunchExplosiveTrap` |  |

### 刺杀学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Adrenaline | 肾上腺素 | `Shout_Adrenaline` |  |
| Chloroform | 催眠药剂 | `Projectile_AMER_SCRIPT_Chloroform_Infusion_2`<br>`Projectile_Chloroform` |  |
| Cloak And Dagger | 金蝉脱壳 | `Jump_CloakAndDagger` |  |
| Corrupted Blade | 腐蚀刀刃 | `Target_CorruptedBlade` |  |
| Curare | 箭毒 | `Target_SleepingArms` |  |
| Daggers Drawn | 利刃之舞 | `Target_DaggersDrawn` |  |
| Empowered Fan of Knives | 强化刀扇 | `Projectile_FanOfKnives_Empowered` |  |
| Empowered Throwing Knife | 强化利刃投掷 | `Projectile_ThrowingKnife_Empowered` |  |
| Empowered Vault | 强化跳跃 | `MultiStrike_Vault_Empowered`<br>`MultiStrike_Vault_Empowered_Sneak` |  |
| Execute | 处决 | `Target_Fatality` |  |
| Fan of Knives | 刀扇 | `Projectile_FanOfKnives` |  |
| Feign Death | 装死 | `Shout_PlayDead` |  |
| Gag Order | 噤声攻击 | `Target_GagOrder`<br>`Target_IncarnateGagOrder` |  |
| Puncture | 穿刺 | `Target_SerratedEdge` |  |
| Rupture Tendons | 撕裂肌腱 | `Target_KneeBreaker` |  |
| Sabotage | 破坏 | `Target_Sabotage` |  |
| Terrifying Cruelty | 凶残恐吓 | `Target_IncarnateTerrifyingCruelty`<br>`Target_TerrifyingCruelty` |  |
| Throwing Knife | 利刃投掷 | `Projectile_Quest_ThrowingKnife_Braccus`<br>`Projectile_ThrowingKnife` | Origins 变体沿用同名技能旧译 |
| Vault | 跳跃 | `MultiStrike_IncarnateVault`<br>`MultiStrike_Vault` |  |

### 召唤学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Acid Infusion | 酸腐注能 | `Target_AcidInfusion` | 旧状态标题为「酸性注入」 |
| Cannibalise | 牺牲契约 | `Target_Cannibalize` |  |
| Catagenesis | 退化 | `Projectile_AMER_SCRIPT_LaunchOilBlob`<br>`Projectile_LaunchOilBlob` |  |
| Clockwork Bomb | 发条炸弹 | `Projectile_AMER_SCRIPT_LaunchBomber`<br>`Projectile_LaunchBomber` |  |
| Commune | 灵魂挚友 | `Target_SoulMate` |  |
| Conjure Incarnate | 召唤魔妖 | `Summon_Incarnate` |  |
| Costly Evolution | 进化 | `Target_Supercharge` |  |
| Cursed Electric Infusion | 被诅咒的雷电注能 | `Target_CursedElectricInfusion` |  |
| Dimensional Bolt | 次元闪电 | `Projectile_DimensionalBolt` |  |
| Dominate Mind | 迷魂大法 | `Target_Charm` |  |
| Door To Eternity | 永恒之门 | `Shout_CloseTheDoor` |  |
| Electric Infusion | 雷电注能 | `Target_ElectricInfusion` |  |
| Elemental Infusion | 元素注能 | `Target_AMER_ElementalInfusion`<br>`Target_AMER_ElementalInfusion_Empowered` |  |
| Elemental Totem | 元素图腾 | `Summon_TotemFromSurface` |  |
| Empowered Cannibalise | 强化牺牲契约 | `Target_Cannibalize_Empowered` |  |
| Empowered Commune | 强化灵魂挚友 | `Target_SoulMate_Empowered` |  |
| Empowered Elemental Totem | 强化元素图腾 | `Summon_TotemFromSurface_Empowered` |  |
| Ethereal Storm | 缥缈风暴 | `Storm_Ethereal`<br>`Target_AMER_Storm_Ethereal` |  |
| Ethereal Storm: Relocate | 缥缈风暴：重新定位 | `Target_AMER_Storm_Ethereal_Move` |  |
| Farsight Infusion | 远眺注能 | `Target_RangedInfusion` |  |
| Fire Infusion | 火焰注能 | `Target_FireInfusion` |  |
| Harmony | 和谐 | `Target_Harmony` |  |
| Ice Infusion | 寒冰注能 | `Target_IceInfusion` |  |
| Inner Demon | 心魔 | `Shout_InnerDemon` |  |
| Necrofire Infusion | 死灵之火注能 | `Target_NecrofireInfusion` |  |
| Planar Gateway | 传送法阵 | `Summon_PlanarGateway` |  |
| Poison Infusion | 剧毒注能 | `Target_PoisonInfusion` |  |
| Power Infusion | 力量注能 | `Target_PowerInfusion` |  |
| Shadow Infusion | 暗影注能 | `Target_ShadowInfusion` |  |
| Summon Boneshaped Crusher | 召唤塑骨摧毁者 | `Summon_AMER_BoneshapedCrusher` |  |
| Summon Boneshaped Skitterer | 召唤塑骨跳跃者 | `Summon_AMER_BoneshapedSkitterer` |  |
| Summon Cat Familiar | 召唤黑猫 | `Summon_Cat` |  |
| Summon Condor | 召唤神雕 | `Summon_Condor` |  |
| Summon Dragonling | 召唤幼龙 | `Summon_Quest_SummonNewt` |  |
| Summon Fire Slug | 召唤火焰蛞蝓 | `Summon_FireSlug` |  |
| Summon Hungry Flower | 召唤饥饿魔花 | `Summon_ArtilleryPlant` |  |
| Warp Infusion | 传送注能 | `Target_WarpInfusion` |  |
| Water Infusion | 冰霜注能 | `Target_WaterInfusion` |  |

### 战场学派

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Battering Ram | 横冲直撞 | `Rush_BatteringRam` |  |
| Battle Stomp | 战争践踏 | `Cone_AMER_SCRIPT_Chthonian`<br>`Cone_GroundSmash` |  |
| Berserk | 狂暴 | `Shout_AMER_Enrage` |  |
| Blitz Attack | 闪电突袭 | `MultiStrike_BlinkStrike` |  |
| Bloodlust | 嗜血 | `Shout_ThickOfTheFight` |  |
| Bouncing Shield | 弹射盾牌 | `Projectile_BouncingShield` |  |
| Bouncing Shield: The Arena | 弹射盾牌:竞技场 | `Projectile_BouncingShield_TheArena` |  |
| Challenge | 挑战 | `Target_Challenge` |  |
| Crippling Blow | 致残打击 | `Target_CripplingBlow` |  |
| Deflective Barrier | 偏斜屏障 | `Shout_DeflectiveBarrier` |  |
| Empowered Battering Ram | 强化横冲直撞 | `Rush_BatteringRam_Empowered` |  |
| Empowered Blitz Attack | 强化闪电突袭 | `MultiStrike_BlinkStrike_Empowered_2` |  |
| Empowered Onslaught | 强化疾风迅击 | `Target_Flurry_Empowered` |  |
| Empowered Phoenix Dive | 强化凤凰俯冲 | `Jump_PhoenixDive_Empowered_1`<br>`Jump_PhoenixDive_Empowered_2` |  |
| Empowered Provoke | 强化挑衅 | `Shout_Taunt_Empowered_2`<br>`Shout_Taunt_Empowered_3`<br>`Target_AMER_Taunt_Empowered_2`<br>`Target_AMER_Taunt_Empowered_3` |  |
| Empowered Whirlwind | 强化旋风斩 | `Shout_Whirlwind_Empowered` |  |
| Enrage | 狂怒 | `Target_Enrage` |  |
| Guardian | 守卫 | `Shout_GuardianAngel` |  |
| Onslaught | 疾风迅击 | `Target_Flurry` |  |
| Overpower | 绝对压制 | `Target_Overpower` |  |
| Phoenix Dive | 凤凰俯冲 | `Jump_PhoenixDive` |  |
| Provoke | 挑衅 | `Shout_Taunt`<br>`Target_AMER_Taunt` |  |
| Whirlwind | 旋风斩 | `Shout_Whirlwind` |  |

### 秘源

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Bless | 祝福 | `Target_Bless` |  |
| Curse | 诅咒 | `Target_Curse` |  |
| Gift of the Devourer | 吞噬者的馈赠 | `Shout_DEV06_ConsumeSpirits` | **暂译** |
| Source Vampirism | 秘源汲取 | `Target_SourceVampirism` |  |
| Spirit Vision | 灵视 | `Shout_SpiritVision` |  |

### 其他

| 英文 | 主译 | 技能 ID | 备注 |
| --- | --- | --- | --- |
| Absence | 缺席 | `Shout_AMER_Artifact_Absence` |  |
| Adaptation | 适应 | `Shout_AMER_Adaptation` |  |
| All In | 全力一击 | `Target_HeavyAttack` |  |
| Blinding Squall | 致盲尖叫 | `Target_Squall` |  |
| Break The Shackles | 打破枷锁 | `Shout_BreakTheShackles` |  |
| Cluster Grenade | 分裂手雷 | `ProjectileStrike_Grenade_ClusterBomb` |  |
| Cursed Cluster Grenade | 诅咒分裂手雷 | `ProjectileStrike_Grenade_CursedClusterBomb` |  |
| Demonic Stare | 恶魔凝视 | `Target_DemonicStare` |  |
| Dragon's Blaze | 龙之焰 | `Cone_Flamebreath` |  |
| Draw a Card | 抽一张卡牌 | `Target_AMER_Artifact_Deck` |  |
| Encourage | 鼓舞 | `Shout_InspireStart` |  |
| Escapist | 脱逃专家 | `Jump_AMER_EscapistJump` |  |
| Face of the Fallen | 亡者的面孔 | `Target_AMER_Artifact_FaceOfTheFallen` |  |
| Flesh Sacrifice | 肉身献祭 | `Shout_FleshSacrifice` |  |
| Flurry | 风暴斩杀 | `Target_DualWieldingAttack` |  |
| Haruspicy | 占卜 | `Target_AMER_Haruspicy` | 旧飞升战斗日志也写「秘源占卜」 |
| Lute | 鲁特琴 | `Projectile_QUEST_Grenade_Lute` | **暂译** |
| Maddening Song | 狂乱之歌 | `Target_MaddeningSong` |  |
| Meditate | 冥想 | `Shout_NexusMeditate` |  |
| Mercy | 怜悯 | `Shout_AMER_Benevolence_Mercy`<br>`Target_AMER_Benevolence_Mercy` | 取飞升定义的旧译。旧技能标题「仁慈」 |
| Petrifying Touch | 石化之触 | `Target_PetrifyingTouch` |  |
| Prototrophize | 原养化 | `Shout_AMER_Core_GenerateSource` |  |
| Resuscitate | 复苏 | `Teleportation_Resuscitate` |  |
| Shields Up | 持盾以待 | `Shout_RecoverArmour` |  |
| Shields Up: Adamant | 持盾以待:坚石 | `Shout_AMER_Unyielding` |  |
| Shields Up: The Casque | 持盾以待:头盔 | `Shout_RecoverArmour_TheCasque` |  |
| Source Infusion | 秘源注能 | `Shout_SourceInfusion` | 统一机制译名。旧技能标题「源力注能」 |
| Staff Of Magus | 占星师之杖 | `Projectile_AMER_SCRIPT_Artifact_Obelisk_Infusion_2`<br>`Projectile_StaffOfMagus` |  |
| Sucker Punch | 赤手空拳 | `Target_SingleHandedAttack` |  |
| Summon Ifan's Soul Wolf | 召唤伊凡的灵狼 | `Summon_SoulWolf` |  |
| Time Warp | 扭曲时空 | `Target_TimeWarp` |  |
| Toggle Party Link | 切换队友链接 | `Shout_AMER_META_TogglePartyLink` |  |
| Vampiric Touch | 吸血之触 | `Target_AMER_VampiricTouch` |  |
