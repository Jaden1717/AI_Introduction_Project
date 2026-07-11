import unittest


from src.response_parser import ParsedConcept, parse_backend_payload, resolve_display_name


class ResponseParserTest(unittest.TestCase):
    def test_parses_json_string_answer(self):
        payload = {
            "answer": '{"algorithm_name":"KNN","core_idea":"nearest neighbors","key_steps":["compute distance"],"visualization_data":{"sample_points":[{"x":1,"y":2,"label":"A"}],"new_point":{"x":2,"y":3,"predicted_label":"A"}}}'
        }

        parsed = parse_backend_payload(payload)

        self.assertIsInstance(parsed, ParsedConcept)
        self.assertEqual(parsed.algorithm_name, "KNN")
        self.assertEqual(parsed.core_idea, "nearest neighbors")
        self.assertEqual(parsed.key_steps, ["compute distance"])
        self.assertEqual(parsed.visualization_data["new_point"]["predicted_label"], "A")
        self.assertTrue(parsed.is_structured)

    def test_parses_markdown_fenced_json_answer(self):
        payload = {"answer": '```json\n{"algorithm_name":"决策树","core_idea":"逐层划分样本"}\n```'}

        parsed = parse_backend_payload(payload)

        self.assertEqual(parsed.algorithm_name, "决策树")
        self.assertEqual(parsed.core_idea, "逐层划分样本")
        self.assertTrue(parsed.is_structured)

    def test_plain_text_answer_becomes_fallback(self):
        payload = {"answer": "KNN 是一种基于距离的监督学习算法。"}

        parsed = parse_backend_payload(payload)

        self.assertEqual(parsed.algorithm_name, "未识别结构化概念")
        self.assertEqual(parsed.raw_answer, "KNN 是一种基于距离的监督学习算法。")
        self.assertFalse(parsed.is_structured)

    def test_unrecognized_name_falls_back_to_selected_concept(self):
        self.assertEqual(resolve_display_name("未识别结构化概念", "决策树"), "决策树")

    def test_structured_name_has_priority_over_selected_concept(self):
        self.assertEqual(resolve_display_name("Decision Tree", "决策树"), "Decision Tree")

    def test_missing_answer_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "answer"):
            parse_backend_payload({"message": "ok"})

    def test_extracts_mermaid_code_from_markdown_answer(self):
        payload = {
            "answer": """## 📌 核心定义
神经网络由多个层级组成。

```mermaid
graph TD
    A[输入层] --> B[隐藏层]
    B --> C[输出层]
```
"""
        }

        parsed = parse_backend_payload(payload)

        self.assertEqual(parsed.mermaid_code.strip().splitlines()[0], "graph TD")

    def test_extracts_mermaid_code_from_visualization_data_string(self):
        payload = {
            "answer": '{"algorithm_name":"CNN 卷积","visualization_data":"graph TD\\nA[图像输入] --> B[卷积核扫描]"}'
        }

        parsed = parse_backend_payload(payload)

        self.assertEqual(parsed.mermaid_code.strip().splitlines()[0], "graph TD")

    def test_parses_backend_chinese_nested_schema(self):
        payload = {
            "answer": '{"KNN算法":{"全称":"K-最近邻算法","类型":"监督学习算法","核心思想":"根据最近邻投票分类。","关键步骤":["计算距离","选择近邻"],"特点":{"优点":["直观"],"缺点":["计算慢"]}}}'
        }

        parsed = parse_backend_payload(payload)

        self.assertEqual(parsed.algorithm_name, "KNN算法")
        self.assertEqual(parsed.category, "监督学习算法")
        self.assertEqual(parsed.core_idea, "根据最近邻投票分类。")
        self.assertEqual(parsed.key_steps, ["计算距离", "选择近邻"])
        self.assertEqual(parsed.advantages, ["直观"])
        self.assertEqual(parsed.disadvantages, ["计算慢"])

    def test_parses_backend_english_nested_schema(self):
        payload = {
            "answer": '{"backpropagation":{"definition":"反向传播用于计算损失函数对参数的梯度。","category":"神经网络训练算法","steps":["前向传播","计算损失","反向传播梯度"],"advantages":["高效"],"limitations":["容易受梯度消失影响"]}}'
        }

        parsed = parse_backend_payload(payload)

        self.assertEqual(parsed.algorithm_name, "backpropagation")
        self.assertEqual(parsed.category, "神经网络训练算法")
        self.assertEqual(parsed.core_idea, "反向传播用于计算损失函数对参数的梯度。")
        self.assertEqual(parsed.key_steps, ["前向传播", "计算损失", "反向传播梯度"])
        self.assertEqual(parsed.advantages, ["高效"])
        self.assertEqual(parsed.disadvantages, ["容易受梯度消失影响"])


if __name__ == "__main__":
    unittest.main()
