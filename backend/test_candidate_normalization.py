import unittest
from services.llm_service import normalize_candidate_info


class CandidateNormalizationTests(unittest.TestCase):
    def test_only_expected_fields_and_clean_skills_remain(self):
        result = normalize_candidate_info({
            "skills": [" Python ", "Python", ""],
            "experience": [{"title": " Engineer ", "private": "omit"}],
            "education": [{"degree": "BSc", "extra": "omit"}],
        })
        self.assertEqual(result, {"skills": ["Python"], "experience": [{"title": "Engineer"}],
                                  "education": [{"degree": "BSc"}]})

    def test_nested_non_string_field_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_candidate_info({"skills": [], "experience": [{"company": {"nested": "data"}}], "education": []})

    def test_oversized_skill_list_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_candidate_info({"skills": ["Skill"] * 101, "experience": [], "education": []})
