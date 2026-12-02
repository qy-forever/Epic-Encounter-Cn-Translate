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


def read_stats(public):
    for path in sorted((public / "Stats" / "Generated" / "Data").glob("Skill_*.txt")):
        entries = ENTRY.split(path.read_text(encoding="utf-8-sig"))
        for skill_id, body in zip(entries[1::2], entries[2::2]):
            if not re.search(r'^type "SkillData"[ \t]*$', body, flags=re.MULTILINE):
                continue
            fields = dict(FIELD.findall(body))
            if parent := PARENT.search(body):
                fields["parent"] = parent[1]
            yield skill_id, fields


def fill_placeholders(text, fields, parameters):
    parameters = parameters.split(";")

    def replace(match):
        index = int(match[1]) - 1
        if not 0 <= index < len(parameters) or not parameters[index].strip():
            return match[0]
        parameter = parameters[index].strip()
        value = fields.get(parameter, "")
        if re.fullmatch(r"\d+(?:\.\d+)?", value):
            if parameter in DISTANCES:
                has_unit = text[match.end():].startswith(("m", " m"))
                return value if has_unit else f"{value} m"
            if parameter in COUNTS:
                return value
        # The game resolves scaled damage and values from other stats at runtime.
        label = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", parameter.rsplit(":", 1)[-1])
        return f"[{label.lower()}]"

    return PLACEHOLDER.sub(replace, text)


def read_skills(sources, clean):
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
                    localization.update((key, value) for key, (value, _) in lsb_localization(path))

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

    def localized(fields, key):
        return localization.get(fields.get(key)) or fields.get(key + "Ref", "")

    skills = []
    for skill_id in stats:
        fields = resolve(skill_id)
        stat_name = skill_id.partition("_")[2]
        if fields.get("IsEnemySkill") == "Yes" or stat_name.startswith(("Enemy", "AMER_TEST_", "TEST")):
            continue
        name = clean(localized(fields, "DisplayName")).strip("|").strip()
        if not name:
            continue
        ability = fields.get("Ability", "None")
        school = SCHOOLS.get(ability, ability if ability and ability != "None" else "Other")
        parameters = fields.get("StatsDescriptionParams", "")
        description = fill_placeholders(localized(fields, "Description"), fields,
                                        fields.get("DescriptionParams", parameters))
        description = clean(description).strip("|").strip()
        stats_text = clean(fill_placeholders(localized(fields, "StatsDescription"), fields, parameters))
        if not unescape(re.sub(r"</?[A-Za-z][^>]*>", "", description + stats_text)).strip():
            continue
        skills.append({
            "id": skill_id, "name": name, "school": school,
            "kind": fields.get("SkillType", ""), "source": source_by_skill[skill_id],
            "icon": fields.get("Icon", ""),
            "description": description, "statsText": stats_text,
            "ap": fields.get("ActionPoints", ""), "sp": fields.get("Magic Cost", ""),
            "cooldown": fields.get("Cooldown", ""), "memory": fields.get("Memory Cost", ""),
        })
    return sorted(skills, key=lambda skill: (skill["name"].casefold(), skill["id"]))
