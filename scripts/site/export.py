"""Export EE Ascensions, Artifacts, Skills, and keyword descriptions without SQL."""

from collections import Counter, defaultdict
from html import unescape
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

from resources import atlas_icons, dds_icon, lsb_localization, lsf_items
from skills import read_skills

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "localization"))
import build_derpy as derpy
import build_epip as epip


PROJECT = Path(__file__).resolve().parents[2]
SITE = PROJECT / "ascensions-site"
ADDON = PROJECT / "modding" / "EEChineseLocalization"
ADDON_FOLDER = "EEChineseLocalization_4cc1fe18-1dbf-485f-a6df-0812ebb0bf71"
CORE = "Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0"
ORIGINS = "Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622"
CLUSTER_ORDER = {
    "Force": ["TheHatchet TheHornet TheSerpent TheFalcon",
              "TheScorpion TheManticore TheArcanist TheTiger TheArcher", "TheConqueror TheKraken Wrath"],
    "Entropy": ["TheFly TheWolf TheVulture TheCrow", "TheSupplicant TheImp TheHyena Extinction BloodApe",
                "Death Decay Demilich"],
    "Form": ["TheKey TheNautilus TheSilkworm TheChalice", "TheGryphon Wealth TheBasilisk TheDragon Doppelganger",
             "Cerberus Sphinx TheRitual"],
    "Inertia": ["TheArmadillo TheAuroch TheGuardsman TheCrab",
                "TheCenturion TheRhinoceros TheCasque TheHippopotamus TheGladiator", "Champion Fortress TheArena"],
    "Life": ["TheRabbit TheHind TheLizard TheBeetle", "Pegasus TheStag TheHuntress TheNymph TheEnchantress",
             "Splendor TheGoddess Hope"],
}
PREFIX = "AMER_UI_Ascension_"
GRAPH_LINK = "PROC_AMER_UI_ElementChain_Node_Link_Add"
REWARD = re.compile(r"^(?:DB_AMER_UI_Ascension_Node_Reward_(?:SpecialLogic|FlexStat|ExtendedStat|Keyword|"
                    r"StatusMod_(?:FlexStat|ExtendedStat)|ScalingStat_StatusMod_(?:ExtendedStat|FlexStat))|"
                    r"PROC_AMER_UI_Ascension_Node_AddReward_FromReal)\(")
NODE = re.compile(r"Node_(\d+)(?:\.(\d+))?")
BULLET = '<font color="cb9780">&gt;</font>'
IMPLICIT = re.compile(r"(?:Gain:|获得：)</font>(?:<br>)*(.*?)(?:<br>)*"
                      r"(?:<font color=['\"]a8a8a8['\"]>(?:Additionally, you may choose from:|"
                      r"(?:并且，)?你可以选择：|此外，还可从以下效果中选择：)</font>|$)", re.S)
REACTION = re.compile(r'<br><font color=[\'"]cb9780[\'"]>&gt;</font>\s*'
                      r'<font color=[\'"]ebc808[\'"]\s*>(?:Reaction:|反应动作[：:])')
SCHOOL_TEXTURES = {"Huntsman": "Marksman", "Necromancer": "Necromancy", "Pyrokinetic": "Pyromancer", "Summoning": "Summoner"}


EFFECT_BREAK = re.compile(r"(<br\s*/?>)", re.I)
EFFECT_MARKUP = re.compile(r"(<[^>]+>|&(?:#[xX]?[a-fA-F0-9]+|[A-Za-z]+);)")
EFFECT_NUMBER = re.compile(r"[+-]?\d+(?:\.\d+)?")


def clean(value):
    value = value.replace("\u2019", "'").replace("\ufeff", "").replace("\u00bb", "&gt;")
    value = re.sub(r"<p align=['\"](?:left|center)['\"]>|</p>|\s+(?:face|size)=(['\"])[^'\"]*\1", "", value)
    return re.sub(
        r"(?:<br>)*<font color=['\"]a8a8a8['\"]>(?:You may choose from:|"
        r"Click on this node again to allocate it, granting:|Click on a node to view its properties\.|"
        r"再次点击该节点进行分配，获得：|再次点击此节点即可分配，获得：|"
        r"可从以下效果中选择：|点击节点查看其属性。)</font>(?:<br>)*",
        "", value, flags=re.IGNORECASE,
    ).strip()


def live_node_ids(rewards_path):
    used = defaultdict(set)
    for line in rewards_path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith(GRAPH_LINK + "("):
            graph, cluster, *linked = re.findall(r'"([^"]*)"', line)
            if graph == "AMER_UI_Ascension":
                used[cluster].update(node for node in linked if NODE.fullmatch(node))
        elif REWARD.match(line):
            match = re.match(r'^[^(]+\("([^"]+)",\s*"(Node_[\d.]+)"', line)
            if match:
                used[match[1]].add(match[2])
    return used


def ascensions(localization, used, *, chinese=False):
    groups = []
    for aspect, tiers in CLUSTER_ORDER.items():
        for tier, cluster_ids in enumerate(tiers, 1):
            for cluster in cluster_ids.split():
                prefix = f"{PREFIX}{aspect}_{cluster}_"
                properties = {key[len(prefix):]: value for key, (value, _) in localization.items()
                              if key.startswith(prefix)}
                nodes = {}
                for key in sorted(used[f"{aspect}_{cluster}"], key=lambda k: tuple(map(int, k[5:].split(".")))):
                    if key not in properties:
                        continue
                    parent, _, child = key[5:].partition(".")
                    node = nodes.setdefault(parent, {"id": parent, "implicit": "", "choices": []})
                    description = clean(properties[key]).rstrip(",. ")
                    if "activate Finesse's AP recovery effect" in description:
                        description = description.replace("Aerotheurge", "Spellcaster's Finesse: <br>Aerotheurge", 1)
                    if child:
                        node["choices"].append({"id": child, "description": description})
                    elif gain := IMPLICIT.search(description):
                        node["implicit"] = gain[1].strip()
                    elif cluster == "Demilich" and parent == "5" and "Node_5.0" not in properties:
                        node["choices"].insert(0, {"id": "0", "description": description})
                if not nodes:
                    raise ValueError(f"No playable nodes found for {aspect}/{cluster}")
                name = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", cluster)
                if chinese and properties.get("Title"):
                    name = re.sub(r"<[^>]+>", "", properties["Title"]).split("/", 1)[0].strip()
                groups.append({"id": cluster, "name": name,
                               "aspect": aspect, "tier": tier,
                               "description": clean(next(value for key, value in properties.items() if key.startswith("Desc"))),
                               "rewards": clean(properties["Rewards"]), "nodes": list(nodes.values())})
    return groups


def keyword_descriptions(localization, translations):
    descriptions, chinese = {}, {}
    for key, (value, handle) in localization.items():
        if not key.startswith(PREFIX + "KeywordDesc_"):
            continue
        name = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", key.split("KeywordDesc_", 1)[1])
        for text, localized in ((value, False), (translations.get(handle), True)):
            if not text:
                continue
            heading, _, description = clean(text).partition("</font>")
            description = description.strip()
            if name in {"Elementalist", "Predator", "Centurion", "Celestial", "Occultist"}:
                description = REACTION.split(description, 1)[0]
            if localized:
                title = re.sub(r"<[^>]+>", "", heading).strip().rstrip(":：")
                chinese[name] = {"name": title, "description": description}
            else:
                descriptions[name] = description
    return descriptions, chinese


def artifact_effect(value):
    description = re.sub(r"^(?:Artifact Power:|神器威能：)\s*<font>", "", clean(value)).removesuffix("</font>")
    description = description.replace("<br>- ", BULLET + " ", 1)
    return description.replace("<br>- ", "<br>" + BULLET + " ")


def artifacts(public, translations, english=None):
    english = english or {}
    names, chinese_names, icons = {}, {}, {}
    for path in sorted((public / "RootTemplates").glob("*.lsf")):
        if path.name == "_merged.lsf":
            continue
        for item in lsf_items(path):
            stats = item["Stats"].removeprefix("AMER_UNI_")
            icon = item.get("Icon", "")
            if stats.endswith("_Rune") and "DisplayName" in item:
                value, handle = item["DisplayName"]
                item_id = stats.removesuffix("_Rune").upper()
                names[item_id] = english.get(handle, value).strip().removeprefix("Focused ").removeprefix("Focus of ")
                chinese_names[item_id] = translations.get(handle, "").removeprefix("聚合：")
            elif icon.startswith("AMER_UNI_"):
                icons[stats.upper()] = (stats, icon)

    # Deck has no Focused Rune template. Its equipment title is Anomaly.
    progression = dict(lsb_localization(public / "Localization" / "ItemProgression.lsb"))
    chinese_names["DECK"] = translations.get(progression.get("Anomaly", ("", ""))[1], "")

    records = []
    statuses = public / "Localization" / "Stats" / "Status_CONSUME_DisplayName.lsb"
    for key, (value, handle) in lsb_localization(statuses):
        match = re.fullmatch(r"AMER_ARTIFACTPOWER_([A-Z0-9]+)_DisplayName", key)
        if not match:
            continue
        item_id = match[1]
        stats, icon = icons[item_id]
        name = names.get(item_id) or re.sub(r"(?<=[a-z])(?=[A-Z])", " ", stats)
        value = english.get(handle, value)
        description = artifact_effect(value)
        records.append({"id": item_id, "name": name, "icon": icon, "description": description, "handle": handle,
                        "zh": {"name": chinese_names.get(item_id) or name,
                               "description": artifact_effect(translations.get(handle) or value)}})
    return sorted(records, key=lambda item: item["name"].casefold())


def strings(path):
    return {entry.attrib["contentuid"]: entry.text for entry in ElementTree.parse(path).getroot() if entry.text}


def stats_strings(folder):
    return dict(row for path in sorted(folder.glob("*.lsb")) for row in lsb_localization(path))


def effect_text(html):
    return " ".join(unescape(derpy.TAG.sub("", html)).split())


def match_effect_values(english, chinese, updated):
    """Carry EE wording forward when the English effect only changes its numbers."""
    before, after = effect_text(english), effect_text(updated)
    if EFFECT_NUMBER.sub("#", before) != EFFECT_NUMBER.sub("#", after):
        return None
    old = EFFECT_NUMBER.findall(before)
    new = EFFECT_NUMBER.findall(after)
    if Counter(old) != Counter(EFFECT_NUMBER.findall(effect_text(chinese))):
        return None
    replacements = dict(zip(old, new))
    if any(replacements[value] != replacement for value, replacement in zip(old, new)):
        return None
    parts = EFFECT_MARKUP.split(chinese)
    for index in range(0, len(parts), 2):
        parts[index] = EFFECT_NUMBER.sub(lambda match: replacements.get(match[0], match[0]), parts[index])
    revised = "".join(parts)
    if Counter(new) == Counter(EFFECT_NUMBER.findall(effect_text(revised))):
        return revised
    return None


def align_effect(english, chinese, updated, translated):
    if not all((english, chinese, updated, translated)):
        return translated
    if aligned := match_effect_values(english, chinese, updated):
        return aligned

    before, before_zh = EFFECT_BREAK.split(english), EFFECT_BREAK.split(chinese)
    after, after_zh = EFFECT_BREAK.split(updated), EFFECT_BREAK.split(translated)
    if len(before) != len(before_zh) or len(after) != len(after_zh):
        return translated
    clauses = defaultdict(set)
    for source, translation in zip(before[::2], before_zh[::2]):
        clauses[EFFECT_NUMBER.sub("#", effect_text(source))].add((source, translation))

    def tags(text):
        return re.findall(r"</?\w+", "".join(derpy.TAG.findall(text)))

    for index in range(0, len(after), 2):
        source = effect_text(after[index])
        if len(source) < 20 or not source.endswith((".", "!", "?")):
            continue
        candidates = clauses.get(EFFECT_NUMBER.sub("#", source), ())
        if len(candidates) == 1:
            old, old_zh = next(iter(candidates))
            if tags(old) == tags(old_zh) == tags(after[index]) == tags(after_zh[index]):
                replacement = match_effect_values(old, old_zh, after[index])
                if replacement:
                    after_zh[index] = replacement
    return "".join(after_zh)


def align_dp_copy(ee, dp):
    def pair_records(base, updated):
        by_id = {record["id"]: record for record in base}
        return ((by_id[record["id"]], record) for record in updated if record["id"] in by_id)

    def align_fields(english, chinese, updated, translated, *fields):
        for field in fields:
            value, base = translated.get(field), chinese.get(field)
            source, dp_source = english.get(field), updated.get(field)
            if value and (value != base or source != dp_source):
                translated[field] = align_effect(source, base, dp_source, value)

    for group, fields in (("skills", ("description", "statsText")), ("artifacts", ("description",)),
                          ("ascensions", ("rewards",))):
        for original, updated in pair_records(ee[group], dp[group]):
            if group == "skills" and updated.get("source") == "DP":
                continue
            align_fields(original, original["zh"], updated, updated["zh"], *fields)
            if group != "ascensions":
                continue
            english_nodes = {node["id"]: node for node in original["nodes"]}
            updated_nodes = {node["id"]: node for node in updated["nodes"]}
            for base_zh, dp_zh in pair_records(original["zh"]["nodes"], updated["zh"]["nodes"]):
                base_node, dp_node = english_nodes.get(base_zh["id"]), updated_nodes.get(dp_zh["id"])
                if not base_node or not dp_node:
                    continue
                align_fields(base_node, base_zh, dp_node, dp_zh, "implicit")
                base_choices = {choice["id"]: choice for choice in base_node["choices"]}
                dp_choices = {choice["id"]: choice for choice in dp_node["choices"]}
                for base_copy, dp_copy in pair_records(base_zh["choices"], dp_zh["choices"]):
                    if base_copy["id"] in base_choices and dp_copy["id"] in dp_choices:
                        align_fields(base_choices[base_copy["id"]], base_copy, dp_choices[dp_copy["id"]], dp_copy,
                                     "description")
    for key, translated in dp["keywordsZh"].items():
        if key in ee["keywordsZh"]:
            translated["description"] = align_effect(
                ee["keywords"].get(key), ee["keywordsZh"][key]["description"],
                dp["keywords"].get(key), translated["description"],
            )


def site_data(localization, used, public, translations, keyed, sources, skill_options=None):
    skill_options = skill_options or {}
    english = skill_options.get("handle_overrides", {})
    if english:
        localization = {key: (english.get(handle, value), handle)
                        for key, (value, handle) in localization.items()}

    def translate_skill(key, value, handle):
        value, handle = keyed.get(key, (value, handle))
        return translations.get(handle) or value

    groups = ascensions(localization, used)
    chinese_loc = {key: (translations.get(handle) or value, handle)
                   for key, (value, handle) in localization.items()}
    for group, translated in zip(groups, ascensions(chinese_loc, used, chinese=True)):
        group["zh"] = {key: translated[key] for key in ("name", "description", "rewards", "nodes")}
    keywords, chinese_keywords = keyword_descriptions(localization, translations)
    return {"ascensions": groups, "artifacts": artifacts(public, translations, english),
            "skills": read_skills(sources, clean, translate_skill, **skill_options),
            "keywords": keywords, "keywordsZh": chinese_keywords}


def dp_data(localization, used, public, translations, keyed, sources, skill_options):
    dp_english = strings(derpy.SOURCE_MOD / "Localization/English/english.xml")
    addon = derpy.DESTINATION
    chinese = strings(addon / derpy.MODULE / "Localization/Chinese/chinese.xml")
    dp_keyed = stats_strings(addon / "Public" / derpy.FOLDER / "Localization/Stats")
    dp_stats = {key: (text, "") for _, key, text in derpy.ref_tables()}
    dp_stats.update(stats_strings(derpy.SOURCE_PUBLIC / "Localization/Stats"))
    inherited_stats = skill_options["keyed_overrides"]
    inherited_handles = {}
    for _, source in sources:
        inherited_handles.update(stats_strings(source / "Localization/Stats"))
    # A Derpy handle override takes precedence over an Epip stats Ref for that key.
    replaced_keys = dp_stats.keys() | {key for key, (_, handle) in inherited_handles.items() if handle in dp_english}
    keyed = {key: pair for key, pair in keyed.items() if key not in replaced_keys}
    inherited_stats = {key: pair for key, pair in inherited_stats.items() if key not in replaced_keys}
    translated = json.loads(derpy.TRANSLATIONS.read_text(encoding="utf-8"))

    def translate_lua(_, text):
        return translated.get(derpy.translation_id(text), text)

    patches = derpy.read_lua(translate_lua)["skills"]
    for skill_id, text in derpy.skill_properties():
        patches.setdefault(skill_id, {})["SkillProperties"] = [text, translate_lua(None, text)]
    dp_nodes = defaultdict(set, {cluster: nodes.copy() for cluster, nodes in used.items()})
    for path in (derpy.SOURCE_MOD / "Story/RawFiles/Goals").glob("*Ascension*.txt"):
        for cluster, nodes in live_node_ids(path).items():
            dp_nodes[cluster].update(nodes)
    data = site_data(localization, dp_nodes, public, {**translations, **chinese}, {**keyed, **dp_keyed},
                     [*sources, ("DP", derpy.SOURCE_PUBLIC)],
                     {"keyed_overrides": {**inherited_stats, **dp_stats},
                      "handle_overrides": {**skill_options["handle_overrides"], **dp_english},
                      "text_overrides": patches})
    for skill in data["skills"]:
        if skill["id"] in patches:
            skill["source"] = "DP"
    data["dpVersion"] = derpy.SOURCE.name.rsplit(" ", 1)[-1]
    return data


def module_version(meta):
    module = ElementTree.parse(meta)
    value = int(module.find(".//node[@id='ModuleInfo']/attribute[@id='Version']").attrib["value"])
    return ".".join(str((value >> shift) & mask) for shift, mask in ((28, 15), (24, 15), (16, 255), (0, 65535)))


def epip_profiles(localization, used, public, translations, keyed, sources):
    chinese = strings(epip.DESTINATION / epip.MODULE / "Localization/Chinese/chinese.xml")
    translated_stats = stats_strings(epip.DESTINATION / epip.LOCALIZATION / "Stats")
    stats = {key: (text, "") for path, key, text in epip.source_texts() if path and path.parent.name == "Stats"}
    skill_options = {"keyed_overrides": stats,
                     "handle_overrides": strings(epip.SOURCE_MOD / "Localization/English/english.xml")}
    sources = [*sources, ("Epip", epip.SOURCE_PUBLIC)]
    translations = {**translations, **chinese}
    keyed = {**keyed, **translated_stats}
    gameplay = site_data(localization, used, public, translations, keyed, sources, skill_options)
    gameplay["epipVersion"] = module_version(epip.SOURCE_MOD / "meta.lsx")
    derpy_profile = (dp_data(localization, used, public, translations, keyed, sources, skill_options)
                     if derpy.SOURCE.is_dir() else None)

    artifact_name = "Idola Deus"
    artifact_key = "PIP_ARTIFACTPOWER_IDOLADEUS_DisplayName"
    names = dict(lsb_localization(epip.DESTINATION / epip.LOCALIZATION / "ItemProgression.lsb"))
    artifact = {
        "id": "IDOLADEUS", "name": artifact_name, "icon": "",
        "description": artifact_effect(stats[artifact_key][0]),
        "zh": {"name": names[artifact_name][0], "description": artifact_effect(translated_stats[artifact_key][0])},
    }
    for profile in filter(None, (gameplay, derpy_profile)):
        profile["artifacts"].append(artifact)
        profile["artifacts"].sort(key=lambda item: item["name"].casefold())
    return gameplay, derpy_profile


def export(dist=SITE / "dist"):
    unpacked = PROJECT / "unpacked"
    core = unpacked / CORE
    mod = core / "Mods" / CORE
    public = core / "Public" / CORE
    version = module_version(mod / "meta.lsx")
    localization = dict(lsb_localization(mod / "Localization" / "AMER_UI_Ascension.lsb"))
    used = live_node_ids(mod / "Story" / "RawFiles" / "Goals" / "AMER_GLO_UI_Ascension_NodeRewards_Definitions.txt")
    chinese_xml = ADDON / "Mods" / ADDON_FOLDER / "Localization" / "Chinese" / "chinese.xml"
    translations = strings(chinese_xml)
    chinese_stats = ADDON / "Public" / ADDON_FOLDER / "Localization" / "Stats"
    keyed = stats_strings(chinese_stats)
    skill_sources = [("EE Core", public)]
    origins_public = unpacked / ORIGINS / "Public" / ORIGINS
    if origins_public.is_dir():
        skill_sources.append(("EE Origins", origins_public))
    payload = site_data(localization, used, public, translations, keyed, skill_sources)
    groups, items, skills, keywords = (payload[key] for key in ("ascensions", "artifacts", "skills", "keywords"))
    gameplay, dp = (epip_profiles(localization, used, public, translations, keyed, skill_sources)
                    if epip.SOURCE.is_dir() else (None, None))
    if dp:
        align_dp_copy(payload, dp)
    all_skills = [skill for profile in filter(None, (payload, gameplay, dp)) for skill in profile["skills"]]
    textures = public / "Assets" / "Textures"
    artifact_keys = {item["icon"] for item in items}
    skill_keys = {skill["icon"] for skill in all_skills if skill["icon"]}
    icons = dict(atlas_icons(textures / "Icons" / "AMER_Icons_Master.dds",
                             public / "GUI" / "AMER_Icons_Master.lsx", artifact_keys | skill_keys))
    if dp:
        for name in ("newAtlas", "talentsAndAbilities"):
            icons.update(atlas_icons(derpy.SOURCE_PUBLIC / "Assets/Textures/Icons" / f"{name}.dds",
                                     derpy.SOURCE_PUBLIC / "GUI" / f"{name}.lsx", skill_keys))
    if not items or not keywords or artifact_keys - icons.keys():
        raise ValueError(f"Incomplete EE export. Missing icons: {sorted(artifact_keys - icons.keys())}")
    if not skills or not any(skill["description"] for skill in skills):
        raise ValueError("No skills with tooltips found in the unpacked EE files")
    skill_icon_dir = SITE / "skill-icons"
    for key in sorted(skill_keys - icons.keys()):
        if not re.fullmatch(r"[A-Za-z0-9_]+", key):
            continue
        file = skill_icon_dir / f"{key}.png"
        if file.is_file():
            png = file.read_bytes()
            if not png.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError(f"Invalid PNG skill icon: {file}")
            icons[key] = png
    school_icons = {}
    for skill in all_skills:
        if skill["icon"] in icons:
            continue
        # shortcut: unmatched skills use local school artwork until their icon is available.
        skill["icon"] = ""
        school = skill["school"]
        texture = textures / f"AMER_FX_Icon_Library_{SCHOOL_TEXTURES.get(school, school)}.dds"
        if school not in school_icons and texture.is_file():
            icon = f"School_{school}"
            school_icons[school] = icon
            icons[icon] = dds_icon(texture)
    assert groups[0]["id"] == "TheHatchet" and "Abeyance" in keywords
    assert len({item["id"] for item in items}) == len(items)

    icon_dir = dist / "icons"
    icon_dir.mkdir(parents=True, exist_ok=True)
    for name, png in icons.items():
        if not re.fullmatch(r"[A-Za-z0-9_ ]+", name):
            raise ValueError(f"Invalid icon filename: {name}")
        (icon_dir / f"{name}.png").write_bytes(png)
    payload.update(version=version, schoolIcons=school_icons)
    if gameplay:
        payload["epip"] = gameplay
    if dp:
        payload["dp"] = dp
    pending = dist / "data.js.tmp"
    pending.write_text("window.EE_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n",
                       encoding="utf-8")
    pending.replace(dist / "data.js")
    node_count = sum(len(cluster["nodes"]) for cluster in groups)
    choice_count = sum(len(node["choices"]) for cluster in groups for node in cluster["nodes"])
    print(f"EE Core {version}: {len(groups)} clusters, {node_count} nodes, {choice_count} choices, "
          f"{len(items)} artifacts, {len(skills)} skills, {len(keywords)} keywords, {len(icons)} icons")
    if gameplay:
        print(f"EE + Epip {gameplay['epipVersion']}: {len(gameplay['skills'])} skills")
    if dp:
        print(f"EE + Epip + DP {dp['dpVersion']}: {len(dp['skills'])} skills")


if __name__ == "__main__":
    export()
