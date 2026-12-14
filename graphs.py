"""선택한 장르와 최소 평점으로 그래프를 그린다."""
import matplotlib.pyplot as plt
import pandas as pd
from src.part_a_genre import draw_bar, draw_means
from src.part_b_rating import draw_line, draw_hist, genre_summary, draw_counts
from src.part_c_random import draw_scatter

# Windows와 Mac에서 설치된 한글 글꼴을 순서대로 사용한다.
plt.rc('font', family='sans-serif')
plt.rcParams['font.sans-serif'] = ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
SOURCE = 'JustWatch 한국 Netflix 정액제 영화   2026.12.04   /   IMDb와 TMDB 재게시 점수 기준'


def finish(fig, path, note):
    fig.text(0.5, 0.015, SOURCE + '   /   ' + note, ha='center', fontsize=9)
    plt.tight_layout(rect=(0, 0.05, 1, 0.97))
    try:
        plt.savefig(path, dpi=150)
        print('그래프 저장:', path)
    except OSError:
        print('그래프 저장 실패. output 폴더와 쓰기 권한을 확인하세요.')
    print('그래프 창을 닫으면 다음 선택으로 돌아갑니다.')
    plt.show()
    plt.close(fig)


def show_graphs(selected, genre, minimum, movie):
    df = pd.DataFrame(selected, columns=['rating', 'runtime_minutes'])
    valid = df['rating'].dropna()
    missing = df['rating'].isnull().sum()
    fig, axs = plt.subplots(2, 2, figsize=(11, 7))
    fig.suptitle('%s 영화 분석     |     최소 %s점 이상 %d편' %
                 (genre, minimum, len(valid[valid >= minimum])), fontsize=15)
    draw_bar(axs[0, 0], selected)
    draw_line(axs[0, 1], valid, minimum)
    draw_scatter(axs[1, 0], df, movie)
    draw_hist(axs[1, 1], valid)
    finish(fig, 'output/' + genre + '.png', '평점 미상 %d편' % missing)


def compare_genres(movies):
    means, counts = genre_summary(movies)
    print(counts)
    print(means.round(2))
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.5))
    fig.suptitle('8개 장르의 평균 평점과 영화 수', fontsize=15)
    draw_means(axs[0], means)
    draw_counts(axs[1], counts)
    finish(fig, 'output/전체장르.png', '복수 장르 중복 집계, 평균에서 미상 제외')
