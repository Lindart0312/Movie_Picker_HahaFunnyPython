"""B 이희반 / Pandas 표에서 평점으로 행 고르기."""
import pandas as pd


def input_rating():
    while True:
        text = input('최소 평점 (0~10, 소수 가능, 종료 q): ').strip()
        if text.lower() == 'q':
            return None
        try:
            minimum = float(text)
        except ValueError:
            print('숫자로 입력하세요. 예: 7.5')
            continue
        if 0 <= minimum <= 10:
            return minimum
        print('0부터 10 사이의 숫자를 입력하세요.')


def filter_rating(selected, minimum):
    if len(selected) == 0:
        return []
    df = pd.DataFrame(selected)
    valid = df.dropna(subset=['rating'])
    passed = valid[valid['rating'] >= minimum]
    candidates = passed['id'].values.tolist()
    return candidates


def genre_summary(movies):
    # 여러 장르에 속하면 장르마다 한 행씩 만든다.
    rows = []
    for movie in movies:
        for genre in movie['genres']:
            rows.append({'장르': genre, '평점': movie['rating']})
    df = pd.DataFrame(rows)
    groups = df.groupby('장르')['평점']
    means = groups.mean().dropna().sort_values()
    counts = pd.DataFrame({'전체': groups.size(), '평점 있음': groups.count()})
    return means, counts.sort_values('전체', ascending=False)


def draw_counts(ax, counts):
    counts.plot.bar(ax=ax, rot=30, color=['#3067A3', '#EA8A37'])
    ax.set_title('장르별 전체 편수와 평점이 있는 편수')
    ax.set_ylabel('영화 수 (편)')
    ax.set_xlabel('장르')
    ax.legend()


def draw_line(ax, valid, minimum):
    thresholds = list(range(11))
    if minimum not in thresholds:
        thresholds.append(minimum)
        thresholds.sort()
    remaining = []
    for score in thresholds:
        remaining.append(len(valid[valid >= score]))
    n = len(valid[valid >= minimum])
    ax.plot(thresholds, remaining, marker='o', linestyle='-', label='후보 수')
    ax.scatter([minimum], [n], s=65, color='#DA5218', zorder=3,
               label=str(minimum) + '점 이상 ' + str(n) + '편')
    ax.set_title('최소 평점에 따라 남는 후보')
    ax.set_xticks(range(11))
    ax.set_xlabel('최소 평점 (점)')
    ax.set_ylabel('후보 수 (편)')
    ax.legend()
    ax.grid(True, alpha=0.25)


def draw_hist(ax, valid):
    ax.hist(valid, bins=range(11), color='#238678', rwidth=0.92)
    ax.set_title('평점 분포  (평점이 있는 %d편)' % len(valid))
    ax.set_xticks(range(11))
    ax.set_xlabel('평점 (1점 간격)')
    ax.set_ylabel('영화 수 (편)')
    if len(valid) > 0:
        stats = valid.describe()
        print('평균 %.2f점 / 중앙값 %.2f점' % (stats['mean'], stats['50%']))
