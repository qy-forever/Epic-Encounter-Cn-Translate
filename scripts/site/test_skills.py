import unittest
from pathlib import Path
from unittest.mock import patch

from skills import read_skills


class SkillsExportTest(unittest.TestCase):
    def test_chinese_translation_by_handle_and_key(self):
        fields = {"SkillType": "Projectile", "DisplayName": "NAME", "Description": "DESC",
                  "DescriptionRef": "Deals [1] in a [2] radius.",
                  "StatsDescriptionParams": "Damage;ExplodeRadius", "ExplodeRadius": "4"}
        sources = [("EE Core", Path("core"))]
        handles = {"name-handle": "酸蚀孢子", "description-handle": "对[2]米内的目标造成[1]。"}
        overrides = {"DESC": "description-handle"}

        def translate(key, text, handle):
            return handles.get(overrides.get(key, handle), text)

        with patch("skills.read_stats", return_value=[("Projectile_Test", fields)]), \
             patch.object(Path, "is_file", autospec=True, side_effect=lambda path: path.name == "Projectile_DisplayName.lsb"), \
             patch("skills.lsb_localization", return_value=[("NAME", ("Acid Spores", "name-handle"))]):
            skill, = read_skills(sources, str.strip, translate)

        self.assertEqual(skill["name"], "Acid Spores")
        self.assertEqual(skill["description"], "Deals [damage] in a 4 m radius.")
        self.assertEqual(skill["zh"]["name"], "酸蚀孢子")
        self.assertEqual(skill["zh"]["description"], "对4米内的目标造成[伤害值]。")

    def test_origins_override_and_inherited_tooltip(self):
        definitions = {
            "EE Core": '''new entry "Projectile_Base"
type "SkillData"
data "SkillType" "Projectile"
data "Ability" "Fire"
data "DisplayNameRef" "Base"
data "Icon" "Skill_Fire_Test"
data "DescriptionRef" "Deals [1] in a [2] radius."
data "StatsDescriptionParams" "Damage;ExplodeRadius"
data "ExplodeRadius" "4"
data "ActionPoints" "2"

new entry "Projectile_Child"
type "SkillData"
using "Projectile_Base"
data "DisplayNameRef" "Child"

new entry "Projectile_Boss"
type "SkillData"
using "Projectile_Base"
data "IsEnemySkill" "Yes"

new entry "Projectile_BossVariant"
type "SkillData"
using "Projectile_Boss"

new entry "Projectile_EnemyVariant"
type "SkillData"
using "Projectile_Base"

new entry "Projectile_Anonymous"
type "SkillData"
data "SkillType" "Projectile"

new entry "Projectile_AMER_SCRIPT_ViolentStrike_10"
type "SkillData"
data "SkillType" "Projectile"
data "DisplayNameRef" "Violent Strike"
data "DescriptionRef" "<font>&#x20;</font>"

new entry "Projectile_AMER_SCRIPT_ViolentStrike_40"
type "SkillData"
using "Projectile_AMER_SCRIPT_ViolentStrike_10"
data "Damage Multiplier" "40"

new entry "Projectile_AMER_TEST_Debug"
type "SkillData"
using "Projectile_Base"
data "DisplayNameRef" "Debug"

new entry "Projectile_PIP_Dummy_DamageTooltip"
type "SkillData"
using "Projectile_Base"
data "DisplayNameRef" "Damage tooltip helper"
''',
            "EE Origins": '''new entry "Projectile_Child"
type "SkillData"
using "Projectile_Child"
data "ActionPoints" "3"
''',
        }
        sources = [(source, Path(source)) for source in definitions]
        with patch.object(Path, "glob", autospec=True, side_effect=lambda path, _: [path / "Skill_Projectile.txt"]), \
             patch.object(Path, "read_text", autospec=True, side_effect=lambda path, **_: definitions[path.parts[0]]), \
             patch.object(Path, "is_file", return_value=False):

            skills = {skill["id"]: skill for skill in read_skills(sources, str.strip)}
        self.assertEqual(set(skills), {"Projectile_Base", "Projectile_Child"})
        child = skills["Projectile_Child"]
        self.assertEqual(child["name"], "Child")
        self.assertEqual(child["source"], "EE Origins")
        self.assertEqual(child["school"], "Pyrokinetic")
        self.assertEqual(child["icon"], "Skill_Fire_Test")
        self.assertEqual(child["ap"], "3")
        self.assertEqual(child["description"], "Deals [damage] in a 4 m radius.")

    def test_dp_text_and_stats_override_the_same_skill(self):
        fields = {"SkillType": "Projectile", "Ability": "Air", "DisplayName": "NAME",
                  "DisplayNameRef": "Lightning", "DescriptionRef": "Base description.",
                  "StatsDescriptionParams": "Damage;ExplodeRadius", "ExplodeRadius": "4", "ActionPoints": "3"}
        sources = [("EE Core", Path("core")), ("DP", Path("dp"))]
        with patch("skills.read_stats", side_effect=[
            [("Projectile_Lightning", fields)], [("Projectile_Lightning", {"ActionPoints": "2", "ExplodeRadius": "6"})],
        ]), patch.object(Path, "is_file", return_value=False):
            skill, = read_skills(
                sources, str.strip, lambda _, value, handle: "雷击" if handle == "name-handle" else value,
                keyed_overrides={"NAME": ("Lightning", "name-handle")},
                handle_overrides={"name-handle": "Lightning Bolt"},
                text_overrides={"Projectile_Lightning": {"Description": ["Deals [1] within [2].", "对[2]内造成[1]。"],
                                                         "SkillProperties": ["Set Charged.", "施加带电。"]}},
            )

        self.assertEqual(skill["name"], "Lightning Bolt")
        self.assertEqual(skill["description"], "Deals [damage] within 6 m.")
        self.assertEqual(skill["zh"]["name"], "雷击")
        self.assertEqual(skill["zh"]["description"], "对6 m内造成[伤害值]。")
        self.assertEqual(skill["zh"]["statsText"], "施加带电。")
        self.assertEqual(skill["ap"], "2")
