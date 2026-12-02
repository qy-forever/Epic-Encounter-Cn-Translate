"""Export EE Ascensions, Artifacts, Skills, and keyword descriptions without SQL."""

from collections import defaultdict
import json
from pathlib import Path
import re
from xml.etree import ElementTree

from resources import atlas_icons, dds_icon, lsb_localization, lsf_items
from skills import read_skills


PROJECT = Path(__file__).resolve().parents[2]
SITE = PROJECT / "ascensions-site"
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
SCHOOL_TEXTURES = {"Huntsman": "Marksman", "Necromancer": "Necromancy", "Pyrokinetic": "Pyromancer", "Summoning": "Summoner"}


def clean(value):
    value = value.replace("\u2019", "'").replace("\ufeff", "").replace("\u00bb", "&gt;")
    value = re.sub(r"<p align=['\"](?:left|center)['\"]>|</p>|\s+(?:face|size)=(['\"])[^'\"]*\1", "", value)
    return re.sub(
        r"(?:<br>)*<font color=['\"]a8a8a8['\"]>(?:You may choose from:|"
        r"Click on this node again to allocate it, granting:|Click on a node to view its properties\.)</font>(?:<br>)*",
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


def ascensions(localization, used):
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
                    elif "Gain:" in description:
                        node["implicit"] = description.split("Gain:", 1)[1].split("Additionally, you may choose from:", 1)[0].strip()
                    elif cluster == "Demilich" and parent == "5" and "Node_5.0" not in properties:
                        node["choices"].insert(0, {"id": "0", "description": description})
                if not nodes:
                    raise ValueError(f"No playable nodes found for {aspect}/{cluster}")
                groups.append({"id": cluster, "name": re.sub(r"(?<=[a-z])(?=[A-Z])", " ", cluster),
                               "aspect": aspect, "tier": tier,
                               "description": clean(next(value for key, value in properties.items() if key.startswith("Desc"))),
                               "rewards": clean(properties["Rewards"]), "nodes": list(nodes.values())})
    return groups


def keyword_descriptions(localization):
    descriptions = {}
    for key, (value, _) in localization.items():
        if not key.startswith(PREFIX + "KeywordDesc_"):
            continue
        name = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", key.split("KeywordDesc_", 1)[1])
        description = clean(value).split(":", 1)[1].removeprefix("</font>").strip()
        if name in {"Elementalist", "Predator", "Centurion", "Celestial", "Occultist"}:
            description = re.split(r'<br><font color=[\'"]cb9780[\'"]>&gt;</font>\s*<font color=[\'"]ebc808[\'"]\s*>Reaction:', description)[0]
        descriptions[name] = description
    return dict(sorted(descriptions.items()))


def artifacts(public):
    names, icons = {}, {}
    for path in sorted((public / "RootTemplates").glob("*.lsf")):
        if path.name == "_merged.lsf":
            continue
        for item in lsf_items(path):
            stats = item["Stats"].removeprefix("AMER_UNI_")
            icon = item.get("Icon", "")
            if stats.endswith("_Rune") and "DisplayName" in item:
                name = item["DisplayName"][0].strip().removeprefix("Focused ").removeprefix("Focus of ")
                names[stats.removesuffix("_Rune").upper()] = name
            elif icon.startswith("AMER_UNI_"):
                icons[stats.upper()] = (stats, icon)

    records = []
    statuses = public / "Localization" / "Stats" / "Status_CONSUME_DisplayName.lsb"
    for key, (value, handle) in lsb_localization(statuses):
        match = re.fullmatch(r"AMER_ARTIFACTPOWER_([A-Z0-9]+)_DisplayName", key)
        if not match:
            continue
        item_id = match[1]
        stats, icon = icons[item_id]
        name = names.get(item_id) or re.sub(r"(?<=[a-z])(?=[A-Z])", " ", stats)
        description = clean(value).removeprefix("Artifact Power:<font>").removesuffix("</font>")
        description = description.replace("<br>- ", BULLET + " ", 1)
        description = description.replace("<br>- ", "<br>" + BULLET + " ")
        records.append({"id": item_id, "name": name, "icon": icon, "description": description, "handle": handle})
    return sorted(records, key=lambda item: item["name"].casefold())


def export():
    unpacked = PROJECT / "unpacked"
    core = unpacked / CORE
    mod = core / "Mods" / CORE
    public = core / "Public" / CORE
    module = ElementTree.parse(mod / "meta.lsx")
    version = int(module.find(".//node[@id='ModuleInfo']/attribute[@id='Version']").attrib["value"])
    version = ".".join(str((version >> shift) & mask) for shift, mask in ((28, 15), (24, 15), (16, 255), (0, 65535)))
    localization = dict(lsb_localization(mod / "Localization" / "AMER_UI_Ascension.lsb"))
    used = live_node_ids(mod / "Story" / "RawFiles" / "Goals" / "AMER_GLO_UI_Ascension_NodeRewards_Definitions.txt")
    groups = ascensions(localization, used)
    items = artifacts(public)
    keywords = keyword_descriptions(localization)
    skill_sources = [("EE Core", public)]
    origins_public = unpacked / ORIGINS / "Public" / ORIGINS
    if origins_public.is_dir():
        skill_sources.append(("EE Origins", origins_public))
    skills = read_skills(skill_sources, clean)
    textures = public / "Assets" / "Textures"
    artifact_keys = {item["icon"] for item in items}
    skill_keys = {skill["icon"] for skill in skills if skill["icon"]}
    icons = dict(atlas_icons(textures / "Icons" / "AMER_Icons_Master.dds",
                             public / "GUI" / "AMER_Icons_Master.lsx", artifact_keys | skill_keys))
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
    for skill in skills:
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

    dist = SITE / "dist"
    icon_dir = dist / "icons"
    icon_dir.mkdir(parents=True, exist_ok=True)
    for name, png in icons.items():
        if not re.fullmatch(r"[A-Za-z0-9_]+", name):
            raise ValueError(f"Invalid icon filename: {name}")
        (icon_dir / f"{name}.png").write_bytes(png)
    payload = {"version": version, "ascensions": groups, "artifacts": items, "skills": skills,
               "schoolIcons": school_icons, "keywords": keywords}
    pending = dist / "data.js.tmp"
    pending.write_text("window.EE_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n",
                       encoding="utf-8")
    pending.replace(dist / "data.js")
    node_count = sum(len(cluster["nodes"]) for cluster in groups)
    choice_count = sum(len(node["choices"]) for cluster in groups for node in cluster["nodes"])
    print(f"EE Core {version}: {len(groups)} clusters, {node_count} nodes, {choice_count} choices, "
          f"{len(items)} artifacts, {len(skills)} skills, {len(keywords)} keywords, {len(icons)} icons")


if __name__ == "__main__":
    export()
