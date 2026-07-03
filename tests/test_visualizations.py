import unittest

from src.visualizations import build_knn_figure, has_knn_visualization, resolve_knn_visualization_data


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


if __name__ == "__main__":
    unittest.main()
