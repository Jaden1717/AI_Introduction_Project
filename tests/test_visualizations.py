import unittest

from src.visualizations import (
    build_concept_flow_figure,
    build_knn_figure,
    has_knn_visualization,
    resolve_knn_visualization_data,
    resolve_mermaid_visualization_code,
)


class VisualizationsTest(unittest.TestCase):
    def test_builds_local_flow_figure_for_each_non_knn_concept(self):
        for concept in ("决策树", "反向传播", "CNN 卷积", "Prompt 工程"):
            with self.subTest(concept=concept):
                figure = build_concept_flow_figure(concept)
                self.assertIsNotNone(figure)
                self.assertGreaterEqual(len(figure.data), 2)
                self.assertEqual(figure.layout.dragmode, "pan")
                self.assertEqual(figure.data[-1].hoverinfo, "text")

    def test_unknown_concept_has_no_local_flow_figure(self):
        self.assertIsNone(build_concept_flow_figure("未知概念"))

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

    def test_non_knn_selection_does_not_use_knn_fallback_from_wrong_answer(self):
        data, is_fallback = resolve_knn_visualization_data(
            {},
            "这段偏题回答错误地介绍了 KNN。",
            concept_hint="决策树",
        )

        self.assertFalse(is_fallback)
        self.assertEqual(data, {})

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


if __name__ == "__main__":
    unittest.main()
