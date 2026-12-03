"""Read SkillData definitions and their tooltips from unpacked EE packages."""

from html import unescape
import re

from resources import lsb_localization


ENTRY = re.compile(r'^new entry "([^"]+)"[ \t]*\n', re.MULTILINE)
FIELD = re.compile(r'^data "([^"]+)" "(.*)"[ \t]*$', re.MULTILINE)
PARENT = re.compile(r'^using "([^"]+)"[ \t]*$', re.MULTILINE)
PLACEHOLDER = re.compile(r"\[(\d+)\]")
SCHOOLS = {
    "Air": "Aerotheurge", "Death": "Necromancer", "Earth": "Geomancer", "Fire": "Pyrokinetic",
    "Ranger": "Huntsman", "Rogue": "Scoundrel", "Warrior": "Warfare", "Water": "Hydrosophist",
}
DISTANCES = {"AreaRadius", "ExplodeRadius", "HitRadius", "Range", "TargetRadius"}
COUNTS = {"AmountOfTargets", "ForkLevels", "MaxAttacks", "MinSurfaces", "ProjectileCount", "StrikeCount"}
PARAMETERS_ZH = {
    "accuracy boost": "命中率加成", "action points": "行动点", "air resistance": "雷电抗性",
    "angle": "角度", "armor": "护甲值", "aura radius": "光环半径", "charges": "充能次数",
    "constitution": "体质", "critical chance": "暴击率", "damage": "伤害值", "damage boost": "伤害加成",
    "damage percentage": "伤害百分比", "distance damage multiplier": "距离伤害倍率", "dodge boost": "闪避加成",
    "earth resistance": "大地抗性", "explode radius": "爆炸半径", "fire resistance": "火焰抗性",
    "heal amount": "治疗量", "intelligence": "智力", "life steal": "生命偷取", "magic armor": "魔法护甲值",
    "max distance": "最大距离", "poison resistance": "毒素抗性", "stealth damage multiplier": "潜行伤害倍率",
    "strength": "力量", "wits": "智慧",
}


def read_stats(public):
    for path in sorted((public / "Stats" / "Generated" / "Data").glob("Skill_*.txt")):
        entries = ENTRY.split(path.read_text(encoding="utf-8-sig"))
        for skill_id, body in zip(entries[1::2], entries[2::2]):
            if not re.search(r'^type "SkillData"[ \t]*$', body, flags=re.MULTILINE):
                continue
            fields = dict(FIELD.findall(body))
            if (parent := PARENT.search(body)) and parent[1] != skill_id:
                fields["parent"] = parent[1]
            yield skill_id, fields


def fill_placeholders(text, fields, parameters, *, chinese=False):
    parameters = parameters.split(";")

    def replace(match):
        index = int(match[1]) - 1
        if not 0 <= index < len(parameters) or not parameters[index].strip():
            return match[0]
        parameter = parameters[index].strip()
        value = fields.get(parameter, "")
        if re.fullmatch(r"\d+(?:\.\d+)?", value):
            if parameter in DISTANCES:
                has_unit = text[match.end():].startswith(("m", " m", "米", " 米"))
                return value if has_unit else f"{value} m"
            if parameter in COUNTS:
                return value
        # The game resolves scaled damage and values from other stats at runtime.
        label = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", parameter.rsplit(":", 1)[-1]).lower()
        return f"[{PARAMETERS_ZH.get(label, label) if chinese else label}]"

    return PLACEHOLDER.sub(replace, text)


def read_skills(sources, clean, translate=None, *, keyed_overrides=None, handle_overrides=None, text_overrides=None):
    stats, localization, source_by_skill = {}, {}, {}
    for source, public in sources:
        for skill_id, fields in read_stats(public):
            stats.setdefault(skill_id, {}).update(fields)
            source_by_skill[skill_id] = source

    stat_types = {fields["SkillType"] for fields in stats.values() if fields.get("SkillType")}
    for _, public in sources:
        localization_dir = public / "Localization" / "Stats"
        for kind in sorted(stat_types):
            for field in ("DisplayName", "Description", "StatsDescription"):
                path = localization_dir / f"{kind}_{field}.lsb"
                if path.is_file():
                    localization.update(lsb_localization(path))
    localization.update(keyed_overrides or {})
    handle_overrides = handle_overrides or {}
    text_overrides = text_overrides or {}

    inherited = {}

    def resolve(skill_id, parents=()):
        if skill_id in parents:
            raise ValueError(f"Circular skill inheritance: {' -> '.join((*parents, skill_id))}")
        if skill_id not in stats:
            return {}
        if skill_id not in inherited:
            fields = stats[skill_id]
            inherited[skill_id] = {**resolve(fields.get("parent"), (*parents, skill_id)), **fields}
        return inherited[skill_id]

    def tooltip(fields, patch, translate=None):
        def localized(field):
            if field in patch:
                return patch[field][bool(translate)]
            key = fields.get(field)
            value, handle = localization.get(key, ("", ""))
            value = handle_overrides.get(handle, value) or fields.get(field + "Ref", "")
            return translate(key, value, handle) if translate else value

        parameters = fields.get("StatsDescriptionParams", "")
        description = fill_placeholders(localized("Description"), fields, fields.get("DescriptionParams", parameters),
                                        chinese=bool(translate))
        stats = clean(fill_placeholders(localized("StatsDescription"), fields, parameters, chinese=bool(translate)))
        properties = clean(localized("SkillProperties")) if "SkillProperties" in patch else ""
        return {
            "name": clean(localized("DisplayName")).strip("|").strip(),
            "description": clean(description).strip("|").strip(),
            "statsText": "<br>".join(filter(None, (stats, properties))),
        }

    skills = []
    for skill_id in stats:
        fields = resolve(skill_id)
        stat_name = skill_id.partition("_")[2]
        if fields.get("IsEnemySkill") == "Yes" or stat_name.startswith(("Enemy", "AMER_TEST_", "TEST", "PIP_Dummy_")):
            continue
        patch = text_overrides.get(skill_id, {})
        text = tooltip(fields, patch)
        if not text["name"] or not unescape(re.sub(r"</?[A-Za-z][^>]*>", "", text["description"] + text["statsText"])).strip():
            continue
        ability = fields.get("Ability", "None")
        school = SCHOOLS.get(ability, ability if ability and ability != "None" else "Other")
        skill = {
            "id": skill_id, "school": school, **text,
            "kind": fields.get("SkillType", ""), "source": source_by_skill[skill_id],
            "icon": fields.get("Icon", ""),
            "ap": fields.get("ActionPoints", ""), "sp": fields.get("Magic Cost", ""),
            "cooldown": fields.get("Cooldown", ""), "memory": fields.get("Memory Cost", ""),
        }
        if translate:
            skill["zh"] = tooltip(fields, patch, translate)
        skills.append(skill)
    return sorted(skills, key=lambda skill: (skill["name"].casefold(), skill["id"]))
