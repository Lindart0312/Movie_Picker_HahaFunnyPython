"""C 김규민 / 후보 ID 추첨, 영화 검색과 결과 표시."""
import random


def find_movie(selected, picked):
    for movie in selected:
        if movie['id'] == picked:
            return movie
    return None


def recommend(candidates, selected):
    if len(candidates) == 0:
        return None
    picked = random.choice(candidates)
    return find_movie(selected, picked)


def show_result(movie):
    if movie is None:
        print('조건에 맞는 영화가 없습니다. 평점을 낮추거나 장르를 바꾸세요.')
        return
    print('\n[추천 영화]')
    print('제목:', movie['title'])
    print('개봉연도:', movie['year'] or '미상')
    print('장르:', ', '.join(movie['genres']))
    print('통합 참고 평점:', movie['rating'], '/ 10')
    print('사용한 평점:', movie['rating_sources'])
    print('상영시간:', movie['runtime_minutes'] or '미상', '분')
    print('영화 정보 출처:', movie['source_url'])
    print('썸네일:', movie['poster_url'] or '미제공')
    print('수집 시각:', movie['collected_at'])


def correlation(points):
    x = points['runtime_minutes']
    y = points['rating']
    if len(points) < 2 or x.min() == x.max() or y.min() == y.max():
        return '계산 불가'
    return '%.3f' % x.corr(y).round(3)


def draw_scatter(ax, df, movie):
    points = df.dropna(subset=['runtime_minutes', 'rating'])
    points = points[points['runtime_minutes'] > 0]
    r = correlation(points)
    ax.scatter(points['runtime_minutes'], points['rating'], s=10, alpha=0.35)
    ax.set_title('상영시간과 평점  (상관계수 ' + r + ')')
    ax.set_xlabel('상영시간 (분)  /  %d편 표시, %d편 제외' %
                  (len(points), len(df) - len(points)))
    ax.set_ylabel('통합 참고 평점 (점)')
    ax.set_ylim(0, 10.5)
    ax.grid(True, alpha=0.25)
    if movie and movie['runtime_minutes'] and movie['runtime_minutes'] > 0:
        x = movie['runtime_minutes']
        y = movie['rating']
        title = movie['title']
        if len(title) > 15:
            title = title[:14] + '…'
        ax.scatter([x], [y], s=65, color='#DA5218')
        side = 'right' if x > points['runtime_minutes'].max() / 2 else 'left'
        offset = -16 if y >= 8.8 else 6
        ax.annotate(title, (x, y), xytext=(0, offset), textcoords='offset points',
                    ha=side, fontsize=9, color='#9B300A')
