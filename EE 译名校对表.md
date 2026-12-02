# EE 译名校对表

在「我的定稿」列填写你要采用的译文。有旧译的条目留空时沿用当前主译。缺旧译的条目留空时仍为待定。原术语表可用于查更多资源 ID 和上下文。[EE 英中术语表](EE%20英中术语表.md)

## 缺少可复用旧译的技能名

| 英文 | 技能 ID | 当前暂译 | 我的定稿 |
| --- | --- | --- | --- |
| Acid Spores | `Projectile_CON00_SetBonus` | 酸蚀孢子 | |
| Trigger Spores | `Shout_CON00_ActivateSpores` | 引爆孢子 | |
| Gift of the Devourer | `Shout_DEV06_ConsumeSpirits` | 吞噬者的馈赠 | |
| Lute | `Projectile_QUEST_Grenade_Lute` | 鲁特琴 | |

## 沿用同名技能旧译的 Origins 变体

| 英文 | Origins 技能 ID | 当前主译 | 我的定稿 |
| --- | --- | --- | --- |
| Tactical Retreat | `Jump_DEV06_DevourerJump` | 战术位移 | 战术位移 |
| Throwing Knife | `Projectile_Quest_ThrowingKnife_Braccus` | 利刃投掷 | 利刃投掷 |

## 旧译有分歧的术语

| 英文 | 当前主译 | 其他旧译 | 我的定稿 |
| --- | --- | --- | --- |
| Source Infusion | 秘源注能 | 源力注能 | 源力注能|
| Defiance | 蔑视 | 挑衅 | 蔑视|
| Mercy | 怜悯 | 仁慈 | 怜悯 |
| Pegasus | 珀加索斯 | 珀伽索斯 | 珀珈索斯 |
| Warfare | 战场学派 | 战场技艺、战争技艺 |战场学派 |
| Tiered Status | 层级状态 | 堆叠状态、分层堆叠 | 堆叠状态 |
| Magic Armor | 魔法护甲 | 魔法护罩 |魔法护甲 |
| Magic Shell | 冰霜护甲 | 魔法护罩 |冰霜护甲 |
| Lifesteal | 吸血 | 生命偷取 |生命偷取 |
| All Resistances | 全抗性 | 所有抗性 |所有抗性 |
| Blessed Smoke | 祝福烟雾 | 祝福之烟 |祝福之烟 |
| Frostbitten | 冻伤 | 冰川覆盖 |冻伤 |
| Glaciate | 冰川覆盖 | 冻结 |冰川覆盖 |
| Slowed | 减速 | 缓慢 |减速 |
| Subjugated | 制伏 | 制服 |制伏 |
| Acid Infusion | 酸腐注能 | 酸性注入 | 酸性注入|
| Blood Sucker | 噬血再生 | 嗜血再生 |噬血再生 |
| Haruspicy | 占卜 | 秘源占卜 |秘源占卜 |
| Vaporize | 蒸发 | 汽化（蒸发） |蒸发 |
| AP Recovery | 行动点数恢复 | AP恢复 |AP恢复 |
| Basic Attack | 普通攻击 | 普攻 |普攻 |
| Round | 轮 | 回合 | 轮|
| Turn | 轮 | 回合 | 回合|

`Defiance` 是飞升效果。技能 `Provoke` 另有固定译名「挑衅」。`Mercy` 是触发 `Benevolence`（仁慈）的技能。

### 神器名称

| 英文 | 神器 ID | 当前主译 | 其他旧译 | 我的定稿 |
| --- | --- | --- | --- | --- |
| Adamant | `Artifact_Adamant` | 坚石 | 硬石 |坚石 |
| Apothecary's Guile | `Artifact_ApothecarysGuile` | 药剂师指南 | 药剂师的指南 | 药剂师的指南|
| Desperation | `Artifact_Desperation` | 绝望 | 绝境 |绝望 |
| Eye of the Storm | `Artifact_EyeOfTheStorm` | 暴风之眼 | 风暴之眼 |风暴之眼 |
| Gram, Sword of Grief | `Artifact_GramSwordOfGrief` | 格拉姆，哀叹之剑 | 格拉姆-哀叹之剑、格拉姆, 哀叹之剑 |格拉姆-哀叹之剑 |
| Momentum | `Artifact_Momentum` | 势头 | 激励 |激励 |
| Onslaught | `Artifact_Onslaught` | 疾风迅击 | 疾风迅疾 |疾风迅击 |
| Pyre | `Artifact_Pyre` | 火葬柴堆 | 火莽柴堆 |火葬柴堆 |

## 缺少旧版对应键的 Core 字符串

### 通用战斗文本（AMER_GAME.lsb）

旧版 `Prepared +1` 至 `Prepared +7` 用「预备状态+N」。回填游戏资源时保留原有颜色标签。

| 本地化键 | 英文 | 我的定稿 |
| --- | --- | --- |
| `AMER_Initiative_Prepared_8` | Prepared +8 | Prepared +8 |
| `AMER_Initiative_Prepared_9` | Prepared +9 | Prepared +9 |
| `AMER_Initiative_Prepared_10` | Prepared +10 | Prepared +10 |
| `AMER_Initiative_Prepared_11` | Prepared +11 | Prepared +11 |
| `AMER_Initiative_Prepared_12` | Prepared +12 | Prepared +12 |

### 伟大锻造炉（AMER_UI_Greatforge.lsb）

| 本地化键 | 英文 | 我的定稿 |
| --- | --- | --- |
| `AMER_UI_Greatforge_Combine_Fail_ItemTypes` | I cannot combine this because my item's type does not normally appear with this property. | 这类装备通常不会带有这项词条，无法融合。 |
| `AMER_UI_Greatforge_Combine_Fail_Level` | My item needs to be a higher level to combine this property. | 这件装备的等级不足，无法融合这项词条。 |
| `AMER_UI_Greatforge_Combine_Fail_Rarity` | My item needs to be a higher rarity to combine this property. | 这件装备的稀有度不足，无法融合这项词条。 |
| `AMER_UI_Greatforge_Combine_Fail_Value` | I cannot combine this because my item's type does not support such a large amount of this property. | 这项词条的数值超出这类装备允许的上限，无法融合。 |
