import os
os.environ['MPLBACKEND'] = 'Agg'
import csv
import hashlib
import io
import json
import math
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data_loader import load_movies
from src.part_a_genre import GENRES, select_genre, filter_genre
from src.part_b_rating import input_rating, filter_rating
from src.part_c_random import recommend



class ProgramTests(unittest.TestCase):
    def setUp(self):
        self.movies = [
            {'id': 'a', 'genres': ['액션', 'SF'], 'rating': 7.0},
            {'id': 'b', 'genres': ['액션'], 'rating': 6.99},
            {'id': 'c', 'genres': ['로맨스'], 'rating': 10.0},
            {'id': 'd', 'genres': ['액션'], 'rating': None},
            {'id': 'e', 'genres': ['액션'], 'rating': 0.0}]

    def test_a_invalid_input_and_number_mapping(self):
        for number, expected in enumerate(GENRES, 1):
            with patch('builtins.input', side_effect=['0', '9', '한글', str(number)]), redirect_stdout(io.StringIO()):
                self.assertEqual(select_genre(), expected)

    def test_a_multilabel_and_non_mutation(self):
        self.assertEqual([x['id'] for x in filter_genre(self.movies, 'SF')], ['a'])
        self.assertEqual(len(self.movies), 5)

    def test_b_numeric_validation(self):
        with patch('builtins.input', side_effect=['abc', '-1', '11', 'nan', 'inf', '7.5']), redirect_stdout(io.StringIO()):
            self.assertEqual(input_rating(), 7.5)

    def test_b_minimum_is_inclusive_and_missing_is_not_zero(self):
        self.assertEqual(filter_rating(self.movies, 7), ['a', 'c'])
        self.assertEqual(len(filter_rating(self.movies, 0)), 4)
        self.assertEqual(filter_rating(self.movies, 10), ['c'])

    def test_quit_both_inputs(self):
        with patch('builtins.input', return_value='Q'), redirect_stdout(io.StringIO()):
            self.assertIsNone(select_genre())
            self.assertIsNone(input_rating())

    def test_c_empty_single_and_membership(self):
        self.assertIsNone(recommend([], self.movies))
        self.assertIs(recommend(['a'], self.movies), self.movies[0])
        for _ in range(100):
            self.assertIn(recommend(['a','b','c','d','e'], self.movies), self.movies)

    def test_combined_conditions(self):
        candidates = filter_rating(filter_genre(self.movies, '액션'), 7)
        self.assertEqual(candidates, ['a'])
        self.assertEqual(recommend(candidates, self.movies)['id'], 'a')

    def test_full_dataset_provenance_and_calculation(self):
        movies = load_movies()
        manifest = json.loads((ROOT / 'data/collection_manifest.json').read_text())
        raw_path = ROOT / 'data/catalog_raw.json'
        raw = {r['id']: r for r in json.loads(raw_path.read_text())}
        digest = hashlib.sha256(raw_path.read_bytes()).hexdigest()
        self.assertEqual(len(movies), 5091)
        self.assertEqual(len(raw), len(movies))
        self.assertTrue(manifest['matches_reported_total'])
        for movie in movies:
            original = raw[movie['id']]['content']
            self.assertEqual(movie['title'], original['title'])
            self.assertTrue(movie['source_url'].startswith('https://www.justwatch.com/kr/'))
            self.assertEqual(movie['raw_sha256'], digest)
            scores = [original['scoring'][k] for k in ['imdbScore', 'tmdbScore']
                      if original['scoring'][k] is not None and 0 < original['scoring'][k] <= 10]
            if scores:
                average = sum(Decimal(str(v)) for v in scores) / len(scores)
                expected = float(average.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
            else:
                expected = None
            self.assertEqual(movie['rating'], expected)
            self.assertEqual(len(movie['genres']), len(set(movie['genres'])))

    def test_graph_aggregation_contract(self):
        movies = load_movies()
        summary = json.loads((ROOT / 'output/charts/chart_summary.json').read_text())
        with (ROOT / 'data/genre_rating_titles.csv').open(encoding='utf-8-sig') as file:
            members = list(csv.DictReader(file))
        for genre in GENRES:
            selected = filter_genre(movies, genre)
            stats = summary[genre]
            self.assertEqual(sum(stats['bar_counts']), len(selected))
            self.assertEqual(len([m for m in members if m['genre'] == genre]), len(selected))
            self.assertTrue(all(a >= b for a, b in zip(stats['remaining'], stats['remaining'][1:])))
            self.assertEqual(stats['remaining'][8], len(filter_rating(selected, 8)))
            self.assertEqual(stats['scatter_n'] + stats['scatter_excluded'], len(selected))

    def test_cli_retry_no_candidates_and_exit(self):
        # 액션 10점은 후보 없음. 다시 액션 7점으로 추천한 다음 종료한다.
        result = subprocess.run([sys.executable, str(ROOT / 'main.py')],
                                input='9\n1\nabc\n10\ny\n1\n7\nn\n',
                                text=True, capture_output=True, timeout=60, cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('조건에 맞는 영화가 없습니다', result.stdout)
        self.assertIn('[추천 영화]', result.stdout)
        self.assertIn('영화 정보 출처: https://www.justwatch.com/kr/', result.stdout)
        self.assertIn('프로그램을 종료합니다', result.stdout)


if __name__ == '__main__':
    unittest.main(verbosity=2)
