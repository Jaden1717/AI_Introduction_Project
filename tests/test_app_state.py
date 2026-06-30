import unittest

from app import resolve_question_for_selected_concept


class AppStateTest(unittest.TestCase):
    def test_selecting_new_concept_replaces_question_with_example(self):
        question, previous = resolve_question_for_selected_concept(
            selected_concept="KNN 分类",
            previous_concept="决策树",
            current_question="我自己输入的问题",
            examples={"KNN 分类": "请解释 KNN", "决策树": "请解释决策树"},
        )

        self.assertEqual(question, "请解释 KNN")
        self.assertEqual(previous, "KNN 分类")

    def test_same_concept_keeps_custom_question_editable(self):
        question, previous = resolve_question_for_selected_concept(
            selected_concept="KNN 分类",
            previous_concept="KNN 分类",
            current_question="我想问一个自定义问题",
            examples={"KNN 分类": "请解释 KNN"},
        )

        self.assertEqual(question, "我想问一个自定义问题")
        self.assertEqual(previous, "KNN 分类")


if __name__ == "__main__":
    unittest.main()
