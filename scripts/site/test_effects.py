import unittest

from export import align_dp_copy, align_effect


class EffectCopyTest(unittest.TestCase):
    def test_preserves_derpy_skill_copy_when_english_differs_only_by_value(self):
        original = {"id": "Skill_Test", "description": "Recover 2 AP.", "zh": {"description": "恢复2 AP。"}}
        updated = {"id": "Skill_Test", "source": "DP", "description": "Recover 3 AP.",
                   "zh": {"description": "回复3点行动点数。"}}
        base = {"skills": [original], "artifacts": [], "ascensions": [], "keywordsZh": {}}
        dp = {**base, "skills": [updated]}
        align_dp_copy(base, dp)
        self.assertEqual(updated["zh"]["description"], "回复3点行动点数。")

    def test_retains_ee_word_order_with_dp_values(self):
        self.assertEqual(
            align_effect("Gain +3% damage near enemies within 4m.",
                         '<font color="46b195">4米内有敌人时，伤害+3%。</font>',
                         "Gain +6% damage near enemies within 8m.",
                         "获得+6%的伤害，附近8米内的敌人。"),
            '<font color="46b195">8米内有敌人时，伤害+6%。</font>',
        )

    def test_leaves_ambiguous_number_replacements_alone(self):
        dp = "移动5米，并恢复3点行动点。"
        self.assertEqual(
            align_effect("Move 3m and recover 3 AP.", "移动3米，并恢复3点行动点。",
                         "Move 5m and recover 3 AP.", dp),
            dp,
        )

    def test_keeps_changed_mechanics_and_aligns_matching_clause(self):
        self.assertEqual(
            align_effect("Gain 2 AP at the end of your turn.<br>Apply Burning for 2 turns.",
                         "自身回合结束时，获得2点行动点。<br>施加2回合燃烧。",
                         "Gain 3 AP at the end of your turn.<br>Apply Chilled for 4 turns.",
                         "获取3AP，在回合结束阶段。<br>施加4回合冻僵。"),
            "自身回合结束时，获得3点行动点。<br>施加4回合冻僵。",
        )

    def test_does_not_treat_a_damage_reduction_as_a_damage_multiplier(self):
        dp = "造成原伤害的75%。"
        self.assertEqual(
            align_effect("Deals 50% of its damage.", "伤害-50%。",
                         "Deals 75% of its damage.", dp),
            dp,
        )
