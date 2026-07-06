import unittest

from src.visualizations import (
    build_knn_figure,
    has_knn_visualization,
    resolve_knn_visualization_data,
    resolve_mermaid_visualization_code,
)


class VisualizationsTest(unittest.TestCase):
    def test_detects_knn_visualization_data(self):
        data = {"sample_points": [{"x": 1, "y": 2, "label": "A"}], "new_point": {"x": 3, "y": 4}}

        self.assertTrue(has_knn_visualization(data))

    def test_rejects_incomplete_knn_visualization_data(self):
        data = {"sample_points": [], "new_point": {"x": 3, "y": 4}}

        self.assertFalse(has_knn_visualization(data))

    def test_uses_fallback_knn_visualization_when_model_omits_points(self):
        data, is_fallback = resolve_knn_visualization_data({}, "KNN算法是一种K-最近邻分类方法。")

        self.assertTrue(is_fallback)
        self.assertTrue(has_knn_visualization(data))
        self.assertEqual(data["new_point"]["predicted_label"], "A 类")

    def test_builds_figure_with_sample_and_new_point_traces(self):
        data = {
            "x_axis_label": "特征 1",
            "y_axis_label": "特征 2",
            "sample_points": [
                {"x": 1, "y": 2, "label": "A"},
                {"x": 2, "y": 1, "label": "B"},
            ],
            "new_point": {"x": 1.5, "y": 1.5, "predicted_label": "A"},
        }

        fig = build_knn_figure(data, neighbor_count=2)

        self.assertEqual(len(fig.data), 4)
        self.assertEqual(fig.layout.xaxis.title.text, "特征 1")
        self.assertEqual(fig.layout.yaxis.title.text, "特征 2")
        self.assertEqual(fig.data[-1].name, "待分类样本 -> A")
        self.assertEqual(fig.data[-2].name, "最近 2 个邻居")
        self.assertEqual(fig.layout.paper_bgcolor, "#0f1117")
        self.assertEqual(fig.layout.plot_bgcolor, "#151821")

    def test_uses_decision_tree_mermaid_fallback_from_question_hint(self):
        code, is_fallback = resolve_mermaid_visualization_code(
            existing_code="",
            concept_hint="请解释决策树算法的核心思想、步骤、优点和局限。",
            raw_answer='{"neural_network": {"definition": "错误偏题内容"}}',
            algorithm_name="neural_network",
        )

        self.assertTrue(is_fallback)
        self.assertIn("graph TD", code)
        self.assertIn("根节点", code)
        self.assertNotIn("输入层", code)

    def test_uses_backprop_mermaid_fallback_from_question_hint(self):
        code, is_fallback = resolve_mermaid_visualization_code(
            existing_code="",
            concept_hint="请解释反向传播。",
            raw_answer='{"neural_network": {"definition": "错误偏题内容"}}',
            algorithm_name="neural_network",
        )

        self.assertTrue(is_fallback)
        self.assertIn("计算梯度", code)
        self.assertNotIn("输入层", code)

    def test_uses_cnn_mermaid_fallback_from_question_hint(self):
        code, is_fallback = resolve_mermaid_visualization_code(
            existing_code="",
            concept_hint="请解释 CNN 卷积。",
            raw_answer='{"neural_network": {"definition": "错误偏题内容"}}',
            algorithm_name="neural_network",
        )

        self.assertTrue(is_fallback)
        self.assertIn("卷积核", code)
        self.assertNotIn("隐藏层", code)

    def test_uses_a_star_mermaid_fallback_from_question_hint(self):
        code, is_fallback = resolve_mermaid_visualization_code(
            existing_code="",
            concept_hint="请解释 A* 搜索。",
            raw_answer="",
            algorithm_name="",
        )

        self.assertTrue(is_fallback)
        self.assertIn("OPEN", code)
        self.assertIn("f=g+h", code)

    def test_uses_minimax_mermaid_fallback_from_question_hint(self):
        code, is_fallback = resolve_mermaid_visualization_code(
            existing_code="",
            concept_hint="请解释 Minimax 博弈和 α-β 剪枝。",
            raw_answer="",
            algorithm_name="",
        )

        self.assertTrue(is_fallback)
        self.assertIn("MAX", code)
        self.assertIn("α", code)

    def test_uses_rag_mermaid_fallback_from_question_hint(self):
        code, is_fallback = resolve_mermaid_visualization_code(
            existing_code="",
            concept_hint="请解释 RAG 检索增强生成。",
            raw_answer="",
            algorithm_name="",
        )

        self.assertTrue(is_fallback)
        self.assertIn("Embedding", code)
        self.assertIn("向量库", code)

    def test_uses_overfitting_mermaid_fallback_from_question_hint(self):
        code, is_fallback = resolve_mermaid_visualization_code(
            existing_code="",
            concept_hint="请解释过拟合与欠拟合。",
            raw_answer="",
            algorithm_name="",
        )

        self.assertTrue(is_fallback)
        self.assertIn("欠拟合", code)
        self.assertIn("过拟合", code)

    def test_uses_peas_mermaid_fallback_from_question_hint(self):
        code, is_fallback = resolve_mermaid_visualization_code(
            existing_code="",
            concept_hint="请解释 PEAS 智能体模型。",
            raw_answer="",
            algorithm_name="",
        )

        self.assertTrue(is_fallback)
        self.assertIn("Performance", code)
        self.assertIn("Sensor", code)


if __name__ == "__main__":
    unittest.main()
