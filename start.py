"""프로그램 실행 시 바로 장르 선택부터 시작한다."""
from main import main


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print('\n프로그램을 종료합니다.')
