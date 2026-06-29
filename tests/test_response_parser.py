import unittest


from src.response_parser import ParsedConcept, parse_backend_payload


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


if __name__ == "__main__":
    unittest.main()
