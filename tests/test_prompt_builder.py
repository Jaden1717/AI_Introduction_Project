import unittest

from src.examples import EXAMPLE_QUESTIONS
from src.prompt_builder import build_teaching_prompt


class PromptBuilderTest(unittest.TestCase):
    def test_prompt_requires_markdown_sections_and_latex(self):
        prompt = build_teaching_prompt("KNN", k_value=3, visualization_mode="KNN 散点图")

        self.assertIn("Prompt 模板版本", prompt)
        self.assertIn("目标概念：KNN", prompt)
        self.assertIn("必须回答用户输入的具体概念", prompt)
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
        self.assertIn("不要使用中文字段名", prompt)
        self.assertIn('"algorithm_name"', prompt)

    def test_non_knn_prompt_does_not_mention_knn_visualization(self):
        prompt = build_teaching_prompt("反向传播", k_value=5, visualization_mode="自动")

        self.assertNotIn("sample_points", prompt)
        self.assertNotIn("KNN", prompt)

    def test_decision_tree_prompt_does_not_leak_neural_network_example(self):
        prompt = build_teaching_prompt("决策树", k_value=5, visualization_mode="自动")

        self.assertIn("目标概念：决策树", prompt)
        self.assertIn("algorithm_name", prompt)
        self.assertNotIn("神经网络", prompt)
        self.assertNotIn("输入层", prompt)
        self.assertNotIn("隐藏层", prompt)
        self.assertNotIn("输出层", prompt)
        self.assertIn("根节点", prompt)

    def test_backprop_prompt_uses_gradient_flow_not_layer_template(self):
        prompt = build_teaching_prompt("反向传播", k_value=5, visualization_mode="自动")

        self.assertIn("目标概念：反向传播", prompt)
        self.assertNotIn("输入层", prompt)
        self.assertNotIn("隐藏层", prompt)
        self.assertNotIn("输出层", prompt)
        self.assertIn("梯度", prompt)

    def test_backprop_example_prompt_removes_neural_network_anchor(self):
        prompt = build_teaching_prompt(EXAMPLE_QUESTIONS["反向传播"], k_value=5, visualization_mode="自动")

        self.assertIn("目标概念：反向传播", prompt)
        self.assertIn("用户概念或问题：反向传播", prompt)
        self.assertNotIn("神经网络", prompt)
        self.assertNotIn("neural_network", prompt)

    def test_cnn_example_prompt_targets_cnn_not_generic_neural_network(self):
        prompt = build_teaching_prompt(EXAMPLE_QUESTIONS["CNN 卷积"], k_value=5, visualization_mode="自动")

        self.assertIn("目标概念：CNN 卷积", prompt)
        self.assertIn("用户概念或问题：CNN 卷积", prompt)
        self.assertNotIn("神经网络", prompt)
        self.assertNotIn("neural_network", prompt)
        self.assertIn("卷积核扫描", prompt)

    def test_material_concepts_are_available_as_examples(self):
        for concept_name in ("A* 搜索", "Minimax 博弈", "过拟合与欠拟合", "PEAS 智能体", "RAG 检索增强"):
            self.assertIn(concept_name, EXAMPLE_QUESTIONS)

    def test_a_star_prompt_uses_course_formula_and_search_terms(self):
        prompt = build_teaching_prompt(EXAMPLE_QUESTIONS["A* 搜索"], k_value=5, visualization_mode="自动")

        self.assertIn("目标概念：A* 搜索", prompt)
        self.assertIn("用户概念或问题：A* 搜索", prompt)
        self.assertIn("f(n)=g(n)+h(n)", prompt)
        self.assertIn("OPEN", prompt)
        self.assertNotIn("sample_points", prompt)

    def test_rag_prompt_uses_retrieval_flow(self):
        prompt = build_teaching_prompt(EXAMPLE_QUESTIONS["RAG 检索增强"], k_value=5, visualization_mode="自动")

        self.assertIn("目标概念：RAG 检索增强", prompt)
        self.assertIn("分块", prompt)
        self.assertIn("Embedding", prompt)
        self.assertIn("向量库", prompt)

    def test_overfitting_prompt_uses_comparison_template(self):
        prompt = build_teaching_prompt(EXAMPLE_QUESTIONS["过拟合与欠拟合"], k_value=5, visualization_mode="自动")

        self.assertIn("目标概念：过拟合与欠拟合", prompt)
        self.assertIn("欠拟合", prompt)
        self.assertIn("正常拟合", prompt)
        self.assertIn("过拟合", prompt)


if __name__ == "__main__":
    unittest.main()
