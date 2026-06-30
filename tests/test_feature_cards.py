import unittest

from src.ui_components import build_feature_cards_markup, build_page_css


class FeatureCardsTest(unittest.TestCase):
    def test_feature_cards_markup_contains_project_specific_cards(self):
        markup = build_feature_cards_markup()

        self.assertIn("概念解析", markup)
        self.assertIn("交互可视化", markup)
        self.assertIn("结构化输出", markup)
        self.assertIn("feature-card-glow", markup)
        self.assertIn("linear-gradient(137deg, #FF3D77", markup)
        self.assertNotIn('class=\\"feature-card', markup)

    def test_page_css_keeps_dark_inputs_readable(self):
        css = build_page_css()

        self.assertIn('section[data-testid="stSidebar"] input', css)
        self.assertIn("-webkit-text-fill-color: #f8fafc", css)
        self.assertIn(".concept-input-card", css)
        self.assertIn('textarea[aria-label="输入想学习的 AI 概念或问题"]', css)
        self.assertIn(".stButton > button", css)


if __name__ == "__main__":
    unittest.main()
