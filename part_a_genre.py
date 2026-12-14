"""A 김장원 / 번호, 리스트와 인덱스로 장르 선택하기."""

GENRES = ['액션', '로맨스', '코미디', 'SF', '애니메이션',
          '다큐멘터리', '범죄스릴러', '판타지']


def select_genre():
    print('\n[장르 선택]')
    i = 0
    while i < len(GENRES):
        print(i + 1, GENRES[i])
        i += 1

    number = input('장르 번호 (1~8, 종료 q): ').strip()
    while number not in ['1', '2', '3', '4', '5', '6', '7', '8']:
        if number.lower() == 'q':
            return None
        number = input('1~8 중 하나를 입력하세요 (종료 q): ').strip()
    genre = GENRES[int(number) - 1]
    return genre


def filter_genre(movies, genre):
    selected = []
    i = 0
    while i < len(movies):
        if genre in movies[i]['genres']:
            selected.append(movies[i])
        i += 1
    return selected


def count_bins(selected):
    counts = [0, 0, 0, 0, 0, 0]
    for movie in selected:
        score = movie['rating']
        if score is None:
            counts[5] += 1
        elif score < 6:
            counts[0] += 1
        elif score < 7:
            counts[1] += 1
        elif score < 8:
            counts[2] += 1
        elif score < 9:
            counts[3] += 1
        else:
            counts[4] += 1
    return counts


def draw_bar(ax, selected):
    labels = ['6 미만', '6~7', '7~8', '8~9', '9~10', '미상']
    counts = count_bins(selected)
    ax.bar(labels, counts, color='#3067A3')
    ax.set_title('평점 구간별 영화 수  (전체 %d편)' % len(selected))
    ax.set_xlabel('평점 (시작값 포함, 끝값 미만, 10점 포함)')
    ax.set_ylabel('영화 수 (편)')
    ax.set_ylim(0, max(counts) * 1.2 + 1)
    for i in range(len(counts)):
        ax.text(i, counts[i], str(counts[i]), ha='center', va='bottom')


def draw_means(ax, means):
    ax.barh(means.index, means.values, color='#3067A3')
    ax.set_xlim(0, 10)
    ax.set_title('장르별 평균 평점')
    ax.set_xlabel('통합 참고 평점 (10점 만점)')
    for i, score in enumerate(means.values):
        ax.text(score + 0.1, i, '%.2f' % score, va='center')
