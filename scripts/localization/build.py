"""Build the Simplified Chinese EE add-on from the unpacked English and EE 161 resources."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from struct import pack
import sys
from uuid import UUID, uuid5
from xml.etree import ElementTree as XML

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from resources import lsb_localization, lsf_items
from skills import read_stats

ROOT = Path(__file__).resolve().parents[2]
CORE = "Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0"
ORIGINS = "Epic_Encounters_d2d724e6-13c2-47c3-b356-19c3ff8bc622"
ADDON_ID = UUID("4cc1fe18-1dbf-485f-a6df-0812ebb0bf71")
FOLDER = f"EEChineseLocalization_{ADDON_ID}"
MOD = ROOT / "modding" / "EEChineseLocalization"
UNPACKED = ROOT / "unpacked"
OLD = UNPACKED / ".ee161-core"
CHINESE = re.compile(r"[\u3400-\u9fff]")
TAG = re.compile(r"</?[a-z][^<>]*>", re.I)
BREAK = re.compile(r"(<br\s*/?>|\r?\n)", re.I)
PARAM = re.compile(r"\[\d+%?\]|(?<!%)%(?:\d+\$)?[sd]|\{\d+\}")
HANDLE = re.compile(r"h[\da-fg]{36}|ResStr_[\da-f]+", re.I)
NUMBER = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)\s*([%％]|m(?![a-z])|米)", re.I)


def xml_bytes(root):
    XML.indent(root)
    return XML.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


def metadata_bytes(root):
    XML.indent(root, space="    ")
    payload = XML.tostring(root, encoding="utf-8", xml_declaration=False)
    return b'<?xml version="1.0" encoding="UTF-8" ?>\r\n' + payload.replace(b"\n", b"\r\n") + b"\r\n"


def plain(text):
    return TAG.sub("", text).strip(" |\t\r\n")


def table(path):
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("| ") and line.endswith("|") and not line.startswith("| ---"):
            yield [c.strip() for c in line[1:-1].split("|")]


def working_terms():
    direct, terms = {}, {}
    for row in table(ROOT / "EE 译名校对表.md"):
        if row[0].startswith("`"):
            key = row[0].strip("`")
            if row[-1]:
                direct[key] = row[-1]
        elif len(row) > 2 and row[1].startswith("`"):
            key = row[1].strip("`")
            direct[key if key.startswith("Artifact_") else key + "_DisplayName"] = row[-1] or row[2]
            if key.startswith("Artifact_"):
                terms[row[0]] = (row[-1] or row[2], {row[2], *row[3].split("、")})
        elif len(row) == 4 and row[-1] and row[0] != "英文":
            terms[row[0]] = (row[-1], {row[1], *row[2].split("、")})
    return direct, terms


def term_replacements(terms):
    pairs = []
    for name, (final, variants) in terms.items():
        if name in {"Round", "Turn"}:
            continue
        english = re.compile(r"(?<![A-Za-z])" + re.escape(name) + r"(?:s)?(?![A-Za-z])", re.I)
        old_names = sorted({final, *variants} - {final}, key=len, reverse=True)
        if old_names:
            pairs.append((name, english, re.compile("|".join(map(re.escape, old_names))), final))
    return pairs


def apply_terms(english, chinese, terms, replacements):
    name = plain(english)
    trail = name.rstrip(":：")
    if trail in terms:
        final = terms[trail][0] + name[len(trail):].replace(":", "：")
        return frame(english, final)
    english_lines, chinese_lines = BREAK.split(english), BREAK.split(chinese)
    if len(english_lines) == len(chinese_lines) and len(english_lines) > 1:
        return "".join(apply_terms(e, z, terms, replacements) if i % 2 == 0 else z
                       for i, (e, z) in enumerate(zip(english_lines, chinese_lines)))
    english = TAG.sub("", english)
    for name, pattern, old, final in replacements:
        if not pattern.search(english):
            continue
        if name == "Mercy" and re.search(r"Benevolence", english, re.I):
            chinese = re.sub(r"仁慈(?=技能|法术)|(?<=[施使]用)仁慈", final, chinese)
        elif name == "Defiance" and re.search(r"Provoke|Taunted", english, re.I):
            continue
        elif name == "Magic Shell" and re.search(r"Magic Armou?r", english, re.I):
            continue
        elif name == "Magic Armor" and re.search(r"Magic Shell", english, re.I):
            continue
        elif name == "Lifesteal":
            chinese = re.sub(r"吸血(?!鬼)", final, chinese)
        else:
            chinese = "".join(part if TAG.fullmatch(part) else old.sub(final, part)
                              for part in re.split(r"(</?[a-z][^<>]*>)", chinese, flags=re.I))
    if re.search(r"\b(?:round|rounds)\b", english, re.I):
        if not re.search(r"\b(?:turn|turns)\b", english, re.I):
            chinese = chinese.replace("回合", terms["Round"][0])
        else:
            chinese = re.sub(r"同一回合|一回合内", lambda m: m[0].replace("回合", terms["Round"][0]), chinese)
            if re.search(r"\bonce per round\b", english, re.I) and not re.search(r"\bonce per turn\b", english, re.I):
                chinese = chinese.replace("每回合一次", f"每{terms['Round'][0]}一次")
    elif re.search(r"\b(?:turn|turns)\b", english, re.I):
        chinese = re.sub(r"(?<=\d)轮(?!次)|(?<=[上本下])轮(?!次)", terms["Turn"][0], chinese)
    return chinese


def frame(english, chinese):
    # Keep the stock font wrappers and presentation markers for title-shaped strings.
    head = re.match(r"^(?:\s+|<(?!br\b)[a-z][^<>]*>|\|)*", english, re.I)[0]
    tail = re.search(r"(?:\s+|</[a-z][^<>]*>|\|)*$", english, re.I)[0]
    return head + chinese + tail if len(head) + len(tail) < len(english) else chinese


def keyed_lsb(entries):
    # DOS2 DE TranslatedStringKeys, with the same five attributes as the game's editor.
    names = ("TranslatedStringKeys", "root", "TranslatedStringKey", "Content",
             "UUID", "Speaker", "ExtraData", "Stub")

    def string(s):
        b = s.encode("utf-8") + b"\0"
        return pack("<I", len(b)) + b

    table_bytes = pack("<I", len(names)) + b"".join(
        string(name) + pack("<I", index) for index, name in enumerate(names)
    )
    nodes = pack("<3I", 1, 0, len(entries)) + b"".join(
        pack("<5I", 2, 5, 0, 3, 28) + string(value) + string(handle)
        + pack("<2I", 6, 23) + string("")
        + pack("<2I", 5, 22) + string("")
        + pack("<2I", 7, 19) + b"\1"
        + pack("<2I", 4, 22) + string(key)
        for key, (value, handle) in sorted(entries.items())
    )
    offset = 40 + len(table_bytes) + 12
    return (pack("<10I", 0x40000000, offset + len(nodes), 0, 0, 0, 0, 3, 6, 6, 0)
            + table_bytes + pack("<3I", 1, 0, offset) + nodes)


def new_handle(key):
    return "h" + str(uuid5(ADDON_ID, key)).replace("-", "g")


def metadata():
    sample = ROOT / "modding" / "EEHelloWorld" / "Mods"
    root = XML.parse(next(sample.glob("*/meta.lsx"))).getroot()
    modinfo = root.find(".//node[@id='ModuleInfo']")
    values = {
        "Description": "Epic Encounters Core Systems 和 Origins 简体中文翻译。",
        "Folder": FOLDER, "Name": "EEChineseLocalization", "UUID": str(ADDON_ID),
    }
    for attr in modinfo.findall("attribute"):
        if attr.attrib["id"] in values:
            attr.set("value", values[attr.attrib["id"]])
    dependencies = root.find(".//node[@id='Dependencies']/children")
    dependencies.clear()
    for module, version in ((CORE, "319094792"), (ORIGINS, "268828678")):
        source = XML.parse(UNPACKED / module / "Mods" / module / "meta.lsx")
        info = source.find(".//node[@id='ModuleInfo']")
        if info.find("./attribute[@id='Version']").get("value") != version:
            raise ValueError(f"Unexpected EE source version: {module}")
        dependency = XML.SubElement(dependencies, "node", id="ModuleShortDesc")
        for key in ("Folder", "MD5", "Name", "UUID", "Version"):
            dependency.append(info.find(f"./attribute[@id='{key}']"))
    return root


def build():
    files = {}
    output = {}
    keyed = defaultdict(dict)
    report = []
    risks = []
    missing = []
    used_extra = set()
    direct, terms = working_terms()
    replacements = term_replacements(terms)
    inputs = Path(__file__).with_name("additional.tsv")
    extra, corrections = {}, defaultdict(list)
    for line in inputs.read_text(encoding="utf-8-sig").splitlines():
        if line and not line.startswith("#"):
            k, v, *replacement = line.split("\t")
            if replacement:
                corrections[k].append((v, replacement[0]))
                continue
            if k in extra:
                raise ValueError(f"Duplicate supplementary key: {k}")
            extra[k] = v
    if not OLD.is_dir():
        raise FileNotFoundError(f"Extract EE 161 Core to {OLD} before building")
    core = UNPACKED / CORE
    origins = UNPACKED / ORIGINS
    mod_dir = Path("Mods", FOLDER)
    source_dir = core / "Mods" / CORE
    core_loc = Path("Mods", CORE, "Localization")
    zh = {e.get("contentuid"): e.text or ""
          for e in XML.parse(OLD / core_loc / "Chinese/chinese.xml").getroot()}

    def add(handle, value):
        if not HANDLE.fullmatch(handle):
            raise ValueError(f"Invalid localization handle: {handle}")
        if handle in output and output[handle] != value:
            raise ValueError(f"Two translations for the same handle: {handle}")
        output[handle] = value

    def translate(key, en, prev, path):
        if key in corrections:
            used_extra.add(key)
            for before, after in corrections[key]:
                if before not in prev:
                    raise ValueError(f"Cannot apply the legacy correction to {key}: {before}")
                prev = prev.replace(before, after)
        if prev and CHINESE.search(prev):
            translated = apply_terms(en, prev, terms, replacements)
        elif en == prev or not re.search(r"[A-Za-z]", plain(en)):
            translated = en
        else:
            translated = ""
        if key in direct:
            translated = frame(en, direct[key])
            if not CHINESE.search(prev):
                report.append((path, key, en, translated))
        elif key in extra:
            used_extra.add(key)
            translated = extra[key] if re.search(r"<(?:font|p)\b", extra[key], re.I) else frame(en, extra[key])
            report.append((path, key, en, translated))
        elif not CHINESE.search(prev) and re.search(r"[A-Za-z]", plain(en)):
            fixed_names = {"Dyed Armor": "染色护甲", "Dyed Weapon": "染色武器", "Dyed Shield": "染色盾牌"}
            if key.startswith("AMER_Dye_"):
                translated = frame(en, fixed_names[plain(en)])
                report.append((path, key, en, translated))
            elif translated != en or (plain(en) not in {"GENERIC", "SEPTUS", "FRIEDA", "VANESSA", "JIERDAN"}
                                      and not key.endswith("_StatsDescription") and en != prev):
                missing.append((path, key, en))
        if not translated or translated == en:
            return en
        if key.startswith(("AMER_DELDUM_RESRAT_", "AMER_CON_RESPOT_ALL_")):
            translated = re.sub(r"\+(\d+)\s*%", r"+\1点", translated)
            translated = translated.replace("全抗", terms["All Resistances"][0])
        if key in corrections:
            report.append((path, key, en, translated))
        if Counter(PARAM.findall(en)) != Counter(PARAM.findall(translated)):
            risks.append((path, key, en, translated, "占位符差异"))
            return en
        def quantities(text):
            visible = " ".join(plain(part) for part in BREAK.split(text)[::2])
            return Counter((float(value), "%" if unit in "%％" else "m")
                           for value, unit in NUMBER.findall(PARAM.sub("", visible)))
        en_quantities, zh_quantities = quantities(en), quantities(translated)
        each_percent = en.lower().count("per percent of")
        if each_percent and zh_quantities - en_quantities == Counter({(1.0, "%"): each_percent}):
            en_quantities[(1.0, "%")] += each_percent
        if prev and en_quantities != zh_quantities:
            risks.append((path, key, en, translated, "数值或格式差异"))
        return translated

    def record(path, key, en, handle, prev):
        translated = translate(key, en, prev, path.name)
        if translated == en:
            return
        if not HANDLE.fullmatch(handle):
            handle = new_handle(f"{path.as_posix()}::{key}")
            target = Path(path.parts[0], FOLDER, *path.parts[2:])
            existing = keyed[target].setdefault(key, (translated, handle))
            if existing != (translated, handle):
                raise ValueError(f"Conflicting keyed text in {target}: {key}")
        add(handle, translated)

    core_tables = []
    all_keys = set()
    for pkg in (core, origins):
        for path in sorted(pkg.rglob("*.lsb")):
            rel = path.relative_to(pkg)
            if "Localization" not in rel.parts:
                continue
            original = dict(lsb_localization(path))
            prior_path = OLD / rel
            prior = dict(lsb_localization(prior_path)) if pkg == core and prior_path.is_file() else {}
            all_keys.update(original)
            if pkg == core:
                core_tables.append((rel, original))
            for key, (en, handle) in original.items():
                if en:
                    prev = zh.get(handle, "")
                    if not CHINESE.search(prev):
                        prev = prior.get(key, ("", ""))[0]
                    record(rel, key, en, handle, prev)

    xml_source = core / core_loc / "English/english.xml"
    for entry in XML.parse(xml_source).getroot():
        handle, en = entry.get("contentuid"), entry.text or ""
        old_text = zh.get(handle, "")
        if not en or handle in output:
            continue
        if CHINESE.search(old_text) or en != entry.get("OT", en):
            record(core_loc / "English/english.xml", handle, en, handle, old_text)
    for handle, value in zh.items():
        if handle.startswith("ResStr_") and CHINESE.search(value) and handle not in output:
            add(handle, apply_terms("", value, terms, replacements))

    # Armor-set skills ship only a stats Ref for these text keys.
    for key, fields in read_stats(origins / "Public" / ORIGINS):
        for field in ("DisplayName", "Description", "StatsDescription"):
            text_key, fallback = fields.get(field), fields.get(field + "Ref")
            if text_key and text_key not in all_keys and fallback:
                kind = fields.get("SkillType") or key.split("_", 1)[0]
                record(Path("Public", ORIGINS, "Localization", "Stats", f"{kind}_{field}.lsb"),
                       text_key, fallback, "", "")
                all_keys.add(text_key)

    # The engine reads the equipment name by its progression key and the Focus name by its template handle.
    artifacts = {}
    for row in table(ROOT / "EE 英中术语表.md"):
        if len(row) == 4 and row[2].startswith("`Artifact_"):
            key = row[2].strip("`")
            artifacts[key] = direct.get(key, row[1])
    assert len(artifacts) == 104
    progression = next(values for path, values in core_tables if path.name == "ItemProgression.lsb")
    templates = core / "Public" / CORE / "RootTemplates"
    names_file = core / "Public" / CORE / "Stats/Generated/Data/ItemProgressionNames.txt"
    names = dict(re.findall(r'^new namegroup "(AMER_UNI_[^"]+)"\nadd name "([^"]+)"',
                            names_file.read_text(encoding="utf-8-sig"), flags=re.M))
    artifact_def = source_dir / "Story/RawFiles/Goals/AMER_GLO_Artifacts.txt"
    refs = re.findall(r'^DB_AMER_Artifacts\("([^"]+)", "([^"]+)", "[^"]+", "(Artifact_[^"]+)"\);',
                      artifact_def.read_text(encoding="utf-8-sig"), flags=re.M)
    assert {row[2] for row in refs} == set(artifacts)
    for item, rune, key in refs:
        stats = next(lsf_items(templates / (item.rsplit("_", 1)[1] + ".lsf")))["Stats"]
        _, handle = progression[names[stats]]
        output[handle] = artifacts[key]
        for data in lsf_items(templates / (rune.rsplit("_", 1)[1] + ".lsf")):
            if "DisplayName" in data:
                en, handle = data["DisplayName"]
                if HANDLE.fullmatch(handle):
                    text = f"聚合：{artifacts[key]}"
                    if not CHINESE.search(zh.get(handle, "")):
                        report.append(("RootTemplates", handle, en, text))
                    output[handle] = text
                break

    journal = Path("Story/Journal/quest_prototypes.lsx")
    current = XML.parse(source_dir / journal).getroot()
    old_journal = XML.parse(OLD / "Mods" / CORE / journal).getroot()
    source_fields = current.findall(".//attribute[@type='28']")
    old_fields = old_journal.findall(".//attribute[@type='28']")
    assert [a.get("id") for a in source_fields] == [a.get("id") for a in old_fields]
    for index, (field, prev) in enumerate(zip(source_fields, old_fields)):
        en, cn = field.get("value", ""), prev.get("value", "")
        if cn and CHINESE.search(cn):
            key = f"{field.get('id')}:{index}"
            text = translate(key, en, cn, journal.name)
            handle = new_handle(f"{journal.as_posix()}::{key}")
            field.set("handle", handle)
            field.set("value", text)
            add(handle, text)
    files[mod_dir / journal] = xml_bytes(current)

    dialogs = origins / "Mods" / ORIGINS / "Story/Dialogs"
    for path in sorted(dialogs.glob("*.lsj")):
        body = path.read_text(encoding="utf-8-sig")
        dialog = json.loads(body)
        fields = []

        def visit(node):
            if isinstance(node, dict):
                if node.get("type") == 28 and node.get("value"):
                    fields.append(node)
                for value in node.values():
                    visit(value)
            elif isinstance(node, list):
                for value in node:
                    visit(value)

        visit(dialog)
        for index, field in enumerate(fields):
            key = f"Origins/{path.name}"
            handle = new_handle(f"{key}::{index}")
            text = translate(key, field["value"], "", path.name)
            field["handle"] = handle
            field["value"] = text
            add(handle, text)
        if fields:
            files[mod_dir / "Story/Dialogs" / path.name] = (
                json.dumps(dialog, ensure_ascii=False, indent=2) + "\n"
            ).encode("utf-8")

    if missing:
        for row in missing:
            print("Missing:", *row)
        raise ValueError(f"Missing {len(missing)} translations")
    unused = (extra.keys() | corrections.keys()) - used_extra
    if unused:
        raise ValueError(f"Unused supplementary keys: {sorted(unused)}")

    loc = XML.Element("contentList")
    for handle, value in sorted(output.items()):
        XML.SubElement(loc, "content", contentuid=handle).text = value
    files[mod_dir / "Localization/Chinese/chinese.xml"] = xml_bytes(loc)
    files[mod_dir / "meta.lsx"] = metadata_bytes(metadata())
    files.update((path, keyed_lsb(rows)) for path, rows in keyed.items())

    assert len(output) >= 7000
    for path, data in files.items():
        destination = MOD / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        if path in keyed:
            assert dict(lsb_localization(destination)) == keyed[path], path
    for directory in (MOD / mod_dir / "Localization", MOD / "Public" / FOLDER / "Localization"):
        for path in directory.rglob("*.lsb"):
            if path.relative_to(MOD) not in files:
                path.unlink()

    def cell(value):
        value = " ".join(plain(part) for part in BREAK.split(value)[::2] if plain(part))
        return value.replace("|", r"\|").replace("`", "ˋ")

    md = ["# EE 汉化新增译文", "",
          "译文来自校对表定稿及补译。带版本差异的旧译在后附表中列出。", "",
          "| 文件 | 文本键 | 现版英文 | 译文 |", "| --- | --- | --- | --- |"]
    for path, key, en, text in report:
        md.append(f"| {path} | `{cell(key)}` | {cell(en)} | {cell(text)} |")
    if risks:
        md += ["", "## 复核项", "",
               "占位符不符的文本使用原版英文。下表也列出检测到的数值或格式差异。",
               "", "| 文件 | 文本键 | 现版英文 | 旧译 | 检查项 |", "| --- | --- | --- | --- | --- |"]
        for path, key, en, text, reason in risks:
            md.append(f"| {path} | `{cell(key)}` | {cell(en)} | {cell(text)} | {reason} |")
    (ROOT / "EE 汉化新增译文.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(output)} handles, {sum(len(rows) for rows in keyed.values())} keyed overrides, "
          f"{len(report)} review rows, {len(risks)} legacy review rows, {len(files)} files")


if __name__ == "__main__":
    assert frame("<font color='abc'>|Name|</font>", "名称") == "<font color='abc'>|名称|</font>"
    build()
