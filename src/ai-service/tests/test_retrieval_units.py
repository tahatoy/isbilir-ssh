import unittest

from retrieval.fusion import reciprocal_rank_fusion
from retrieval.query_parsing import fulltext_query, normalize_codes, split_codes, stem_prefix, turkish_lower


class QueryParsingTests(unittest.TestCase):
    def test_normalize_codes(self):
        self.assertEqual(normalize_codes("e204 ve E 205, X-300"), ["E-204", "E-205", "X-300"])

    def test_split_models_and_errors(self):
        models, errors = split_codes("X-300 E-204 hatası", {"X-300"}, {"E-204"})
        self.assertEqual((models, errors), (["X-300"], ["E-204"]))

    def test_turkish_lower_and_prefix(self):
        self.assertEqual(turkish_lower("IŞIK İhlal"), "ışık ihlal")
        self.assertEqual(stem_prefix("contası"), "conta")
        self.assertEqual(stem_prefix("sırası"), "sıra")

    def test_fulltext_query_keeps_codes_and_drops_stopwords(self):
        q = fulltext_query("X-300 E-204 contası aşınmış, ne yapmalıyım?")
        self.assertIn('"E-204"', q)
        self.assertIn('"conta*"', q)
        self.assertNotIn("yapma", q)

    def test_fulltext_query_strips_quotes(self):
        self.assertNotIn('""', fulltext_query('basınç" OR "x') or "")


class FusionTests(unittest.TestCase):
    def test_rrf_prefers_items_ranked_high_in_many_lists(self):
        fused = reciprocal_rank_fusion({"a": [1, 2, 3], "b": [2, 1, 4]})
        self.assertEqual({fused[0][0], fused[1][0]}, {1, 2})

    def test_weights(self):
        fused = reciprocal_rank_fusion({"vector": [1, 2], "error_code": [2]}, weights={"error_code": 2.0})
        self.assertEqual(fused[0][0], 2)


if __name__ == "__main__":
    unittest.main()
