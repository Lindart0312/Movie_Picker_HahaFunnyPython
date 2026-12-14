"""10주차 CSV 읽기. 실행할 때 Movie-Picker 폴더에서 시작한다."""
import csv


def load_movies(path='data/movies.csv'):
    movies = []
    with open(path, encoding='utf-8-sig', newline='') as file:
        rows = csv.reader(file)
        header = next(rows)
        for row in rows:
            movie = {}
            for i in range(len(header)):
                movie[header[i]] = row[i]

            movie['genres'] = movie['genres'].split('|') if movie['genres'] else []
            for key in ['year', 'runtime_minutes']:
                movie[key] = int(movie[key]) if movie[key] else None
            # 평점이 없는 영화와 실제 0점은 다르다.
            movie['rating'] = float(movie['rating']) if movie['rating'] else None
            movies.append(movie)
    return movies
