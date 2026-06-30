import unittest

from src.ui_components import build_feature_cards_markup


class FeatureCardsTest(unittest.TestCase):
    def test_feature_cards_markup_contains_project_specific_cards(self):
        markup = build_feature_cards_markup()

        self.assertIn("概念解析", markup)
        self.assertIn("交互可视化", markup)
        self.assertIn("结构化输出", markup)
        self.assertIn("feature-card-glow", markup)
        self.assertIn("linear-gradient(137deg, #FF3D77", markup)


if __name__ == "__main__":
    unittest.main()

