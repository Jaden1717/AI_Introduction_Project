import unittest

from src.prompt_builder import build_teaching_prompt


class PromptBuilderTest(unittest.TestCase):
    def test_prompt_requires_markdown_sections_and_latex(self):
        prompt = build_teaching_prompt("KNN", k_value=3, visualization_mode="KNN 散点图")

        self.assertIn("## 📌 核心定义", prompt)
        self.assertIn("## ⚙️ 运行机制", prompt)
        self.assertIn("## 💡 典型应用场景", prompt)
        self.assertIn("LaTeX", prompt)
        self.assertIn("$", prompt)
        self.assertIn("KNN", prompt)
        self.assertIn("K = 3", prompt)

    def test_prompt_requests_visualization_json(self):
        prompt = build_teaching_prompt("KNN", k_value=5, visualization_mode="KNN 散点图")

        self.assertIn("visualization_data", prompt)
        self.assertIn("sample_points", prompt)
        self.assertIn("new_point", prompt)


if __name__ == "__main__":
    unittest.main()

