"""v4 수업 시연 및 통계 검증. 프로젝트 폴더에서 unittest discover로 실행."""
import os
os.environ['MPLBACKEND'] = 'Agg'
from unittest.mock import patch
import unittest
import statistics
from contextlib import redirect_stdout
from io import StringIO
import pandas as pd
import matplotlib.pyplot as plt
from src.data_loader import load_movies
from src.part_a_genre import GENRES, filter_genre, count_bins
from src.part_b_rating import genre_summary, filter_rating
from src.part_c_random import recommend, correlation
import main
import graphs


class PresentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.movies = load_movies()
        cls.action = filter_genre(cls.movies, '액션')

    def test_all_genres_and_decimals(self):
        for genre in GENRES:
            selected = filter_genre(self.movies, genre)
            for score in [0, 6.99, 7, 7.5, 8, 10]:
                ids = filter_rating(selected, score)
                expected = [m['id'] for m in self.movies if genre in m['genres']
                            and m['rating'] is not None and m['rating'] >= score]
                self.assertEqual(ids, expected)
                self.assertEqual(len(ids), len(set(ids)))

    def test_duplicate_titles(self):
        movies = [{'id':'x','title':'a'}, {'id':'y','title':'a'}]
        self.assertEqual(recommend(['y'], movies)['id'], 'y')
        self.assertEqual(filter_rating([], 3), [])

    def test_chart_input(self):
        self.assertEqual(count_bins(self.action), [360, 613, 264, 19, 2, 6])
        self.assertEqual(count_bins([{'rating':v} for v in [0, 6, 7, 8, 9, 10, None]]),
                         [1, 1, 1, 1, 2, 1])
        self.assertEqual(len(filter_rating(self.action, 7.5)), 100)
        self.assertEqual(len(filter_rating(self.action, 8)), 21)

    def test_groupby(self):
        means, counts = genre_summary(self.movies)
        self.assertEqual(means.index[-1], '다큐멘터리')
        for g in GENRES:
            rows = [m for m in self.movies if g in m['genres']]
            scores = [m['rating'] for m in rows if m['rating'] is not None]
            self.assertAlmostEqual(means[g], statistics.mean(scores))
            self.assertEqual(counts.loc[g].tolist(), [len(rows), len(scores)])

    def test_corr(self):
        df = pd.DataFrame(self.action).dropna(subset=['runtime_minutes','rating'])
        self.assertEqual(correlation(df), '0.029')
        self.assertEqual(correlation(df.iloc[:1]), '계산 불가')
        self.assertEqual(correlation(pd.DataFrame({'rating':[2,2],'runtime_minutes':[5,7]})), '계산 불가')

    def test_real_plots(self):
        def check(fig, path, note):
            bar, line, scatter, hist = fig.axes
            self.assertEqual(sum(x.get_height() for x in bar.patches), 1264)
            self.assertEqual(sum(x.get_height() for x in hist.patches), 1258)
            self.assertEqual(len(scatter.collections[0].get_offsets()), 1258)
            self.assertEqual(line.collections[0].get_offsets()[0].tolist(), [7.5, 100])
            self.assertEqual(len(scatter.texts), 1)
            plt.close(fig)
        film = recommend(filter_rating(self.action, 7.5), self.action)
        with patch('graphs.finish', side_effect=check) as finish:
            graphs.show_graphs(self.action, '액션', 7.5, film)
            finish.assert_called_once()

    def test_interactive_flow(self):
        saved = []
        with patch('builtins.input',side_effect=['1','8','g','a','y','1','10','n']), \
             patch('matplotlib.pyplot.savefig', side_effect=lambda f, **kw: saved.append(f)), \
             patch('matplotlib.pyplot.show') as show, redirect_stdout(StringIO()) as output:
            main.main()
        self.assertEqual(show.call_count, 4)
        self.assertEqual(saved, ['output/액션.png']*2 + ['output/전체장르.png','output/액션.png'])
        self.assertIn('조건에 맞는 영화가 없습니다', output.getvalue())
        self.assertEqual(output.getvalue().count('[추천 영화]'),1)
        for text in ['설명서','대본','PDF','자료 메뉴']:
            self.assertNotIn(text,output.getvalue())
