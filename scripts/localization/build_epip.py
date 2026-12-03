"""Build the Simplified Chinese EpipGameplay add-on from the unpacked PAK."""

from collections import Counter, defaultdict
from copy import deepcopy
import json
from pathlib import Path
import re
import sys
from uuid import UUID, uuid5
from xml.etree import ElementTree as XML

from build import CHINESE, FOLDER as EE_FOLDER, MOD as EE_MOD, PARAM, ROOT, TAG, UNPACKED
from build import keyed_lsb, lsb_localization, metadata_bytes, xml_bytes
from build_derpy import quantities, translation_id
from skills import ENTRY, FIELD


NAME = "EpipGameplayChineseLocalization"
ADDON_ID = UUID("8a608b80-1f3f-4f2c-8b6c-0df83d91b1b5")
EPIP_ID = "6fd5667e-fb05-43ad-b3a9-764b63b21497"
FOLDER = f"{NAME}_{ADDON_ID}"
EPIP_FOLDER = f"EpipGameplay_{EPIP_ID}"
SOURCE = UNPACKED / EPIP_FOLDER
SOURCE_MOD = SOURCE / "Mods" / EPIP_FOLDER
SOURCE_PUBLIC = SOURCE / "Public" / EPIP_FOLDER
SOURCE_STATS = SOURCE_PUBLIC / "Stats/Generated/Data"
DESTINATION = ROOT / "modding" / NAME
MODULE = Path("Mods", FOLDER)
LOCALIZATION = Path("Public", FOLDER, "Localization")
CATALOG = UNPACKED / ".epip-catalog.json"
TRANSLATIONS = Path(__file__).with_name("epip.json")
FIELDS = ("DisplayName", "Description", "StatsDescription", "ExtraDescription", "OnUseDescription")
# The original story references these keys without shipping their localization tables.
CRAFT_MESSAGES = {
    "PIP_ArtifactFragment_NotEnough": "You need 2 memory fragments to create an artifact.",
    "PIP_CraftArtifact_InBags": "Move the 2 memory fragments out of bags and into your main inventory before using them.",
}
MISC_MESSAGES = {
    "PIP_PrototrophizeSourceGenExtended": "Source Generation extended",
    "PIP_Artifact_Thirst_Buffered": "<font color='c80030'>Thirst: Action Point stored</font>",
    "PIP_TUT_InfusedReactions": (
        '<font color="ebc808" size="26" face="Averia Serif">Epic Encounters</font><br>'
        '<p align="left">You unlocked Source Infusion for reactions. Use Source Infusion before ending your turn. '
        'Your next eligible reaction will be infused.</p>'
    ),
    "AMER_UI_ModSettings_Global_BlitzMode_DescTitle": '<font color="ebc808" size="30">Blitz Mode</font>',
    "AMER_UI_ModSettings_Global_BlitzMode_FrameTitle": '<font color="ebc808" size="20">Blitz Mode</font>',
    "AMER_UI_ModSettings_Global_BlitzMode_Desc": (
        '<p align="left"><font color="cb9780">»</font> Source Generation starts granting Source on turn 1.</p>'
    ),
}
IDOLA_MESSAGES = {
    "Artifact_IdolaDeus": "Idola Deus",
    "Artifact_IdolaDeus_SurfaceImbued": "Idola Deus infuses your weapon with elemental power.",
    "PIP_IdolaDeus_Banter_1": "May the king of Olympus guide your journey!",
    "AMER_Reactions_DisplayName_IdolaDeus": "Creation",
}


def metadata():
    root = XML.parse(EE_MOD / "Mods" / EE_FOLDER / "meta.lsx").getroot()
    info = root.find(".//node[@id='ModuleInfo']")
    source = XML.parse(SOURCE_MOD / "meta.lsx").find(".//node[@id='ModuleInfo']")
    if (source.find("attribute[@id='UUID']").get("value"),
            source.find("attribute[@id='Version']").get("value")) != (EPIP_ID, "268435457"):
        raise ValueError("Unexpected EpipGameplay module UUID or version")
    deps = root.find(".//node[@id='Dependencies']/children")
    deps.clear()
    for dependency in (source, deepcopy(info)):
        short = XML.SubElement(deps, "node", id="ModuleShortDesc")
        for field in ("Folder", "MD5", "Name", "UUID", "Version"):
            short.append(deepcopy(dependency.find(f"attribute[@id='{field}']")))
    for field, value in {
        "Description": "EpipGameplay 简体中文翻译。",
        "Folder": FOLDER, "Name": NAME, "UUID": str(ADDON_ID), "Version": "268435456",
    }.items():
        info.find(f"attribute[@id='{field}']").set("value", value)
    return root


def source_texts():
    source = XML.parse(SOURCE_MOD / "Localization/English/english.xml")
    # The later artifact descriptions reflect the final rules in the PAK.
    handles = {row.attrib["contentuid"]: row.text for row in source.getroot() if row.text}
    for key, english in handles.items():
        yield None, key, english

    for path in sorted(SOURCE_STATS.glob("*.txt")):
        for body in ENTRY.split(path.read_text(encoding="utf-8-sig"))[2::2]:
            fields = dict(FIELD.findall(body))
            for field in FIELDS:
                key, text = fields.get(field), fields.get(field + "Ref")
                if key and text:
                    filename = f"{path.stem.removeprefix('Skill_')}_{field}.lsb"
                    yield LOCALIZATION / "Stats" / filename, key, text
    names = (SOURCE_STATS / "ItemProgressionNames.txt").read_text(encoding="utf-8-sig")
    for name in re.findall(r'^add name "([^"]+)"', names, re.M):
        yield LOCALIZATION / "ItemProgression.lsb", name, name
    crafting = (SOURCE_MOD / "Story/RawFiles/_PIP_GLO_CraftArtifact.txt").read_text(encoding="utf-8-sig")
    assert set(re.findall(r'^OpenMessageBox\([^,]+, "([^"]+)"\);', crafting, re.M)) == CRAFT_MESSAGES.keys()
    misc = MODULE / "Localization/Miscellaneous.lsb"
    for key, text in {**CRAFT_MESSAGES, **MISC_MESSAGES}.items():
        yield misc, key, text
    # shortcut: mirror the reference PAK's 1–12 notification variants until the source adds others.
    for amount in range(1, 13):
        yield misc, f"PIP_Artifact_Thirst_Retrieved_{amount}", f"<font color='c80030'>Thirst: +{amount} AP</font>"
    for key, text in IDOLA_MESSAGES.items():
        yield MODULE / "Localization/PIP_Artifacts.lsb", key, text


def build(catalog_only=False):
    rows = list(source_texts())
    catalog = {}
    for _, key, text in rows:
        catalog.setdefault(translation_id(text), {"key": key, "en": text})
    if catalog_only:
        CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Catalogued {len(catalog)} English texts at {CATALOG}")
        return

    translations = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))
    if translations.keys() != catalog.keys():
        raise ValueError("Translation catalog does not match the extracted EpipGameplay resources")
    localized = {}
    tables = defaultdict(dict)
    for path, key, english in rows:
        text = translations[translation_id(english)]
        if (not CHINESE.search(text) or TAG.findall(english) != TAG.findall(text)
                or Counter(PARAM.findall(english)) != Counter(PARAM.findall(text))
                or quantities(english) != quantities(text)):
            raise ValueError(f"Missing translation or changed markup, parameters or numbers: {key}")
        handle = key if path is None else "h" + str(uuid5(ADDON_ID, f"{path.name}/{key}")).replace("-", "g")
        previous = localized.setdefault(handle, text)
        if previous != text:
            raise ValueError(f"Conflicting translation: {key}")
        if path is not None:
            tables[path][key] = (text, handle)
    localized["h" + str(ADDON_ID).replace("-", "g")] = "简体中文"
    xml = XML.Element("contentList")
    for handle, text in sorted(localized.items()):
        XML.SubElement(xml, "content", contentuid=handle).text = text
    files = {MODULE / "meta.lsx": metadata_bytes(metadata()),
             MODULE / "Localization/Chinese/chinese.xml": xml_bytes(xml)}
    for path, entries in tables.items():
        files[path] = keyed_lsb(entries)
    for path, data in files.items():
        target = DESTINATION / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        if path in tables:
            assert dict(lsb_localization(target)) == tables[path], path
    print(f"{len(catalog)} translated texts, {len(localized) - 1} localized entries")


if __name__ == "__main__":
    build(sys.argv[1:] == ["--catalog"])
