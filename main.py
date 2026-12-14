"""세 파트와 그래프를 연결하는 공통 실행 파일."""
from src.data_loader import load_movies
from src.part_a_genre import select_genre, filter_genre
from src.part_b_rating import input_rating, filter_rating
from src.part_c_random import recommend, show_result
from graphs import show_graphs, compare_genres


def main():
    movies = load_movies()
    print('MOVIE PICKER   한국 넷플릭스 영화 추천')
    print('JustWatch 한국 정액제 영화 목록 / 2026-12-04 수집 /', len(movies), '편')
    print('현재 재생 여부는 별도로 확인해야 합니다.')
    while True:
        genre = select_genre()
        if genre is None:
            break
        selected = filter_genre(movies, genre)
        minimum = input_rating()
        if minimum is None:
            break
        candidates = filter_rating(selected, minimum)
        print(genre, len(selected), '편 / 평점 조건 통과:', len(candidates), '편')
        movie = recommend(candidates, selected)
        show_result(movie)
        show_graphs(selected, genre, minimum, movie)

        while True:
            key = input('\ny 다시 선택 / g 그래프 다시 보기 / a 전체 장르 비교 / n 종료: ').strip().lower()
            if key == 'y':
                break
            elif key == 'g':
                show_graphs(selected, genre, minimum, movie)
            elif key == 'a':
                compare_genres(movies)
            elif key in ['n', 'q']:
                print('프로그램을 종료합니다.')
                return
            else:
                print('y, g, a, n 중 하나를 입력하세요.')
    print('프로그램을 종료합니다.')


if __name__ == '__main__':
    main()
