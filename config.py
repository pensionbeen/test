# ------------------------------------------
#  게임 설정 파일
#  이 파일의 값을 바꾸고 저장하면 게임에 바로 반영됨
#  Git 시연: 브랜치마다 다른 값을 넣어 비교
# ------------------------------------------

# 창
TITLE = "Git 데모 게임"
BG_COLOR = "#1e2230"

# 플레이어 수 (1 또는 2)
PLAYER_NUM = 2 # 주석달기

# 1P
PLAYER_NAME = "Player"
PLAYER_COLOR = "#3b82f6"
PLAYER_X = 320
PLAYER_Y = 240
P1_KEYS = ["w", "s", "a", "d"]

# 2P (PLAYER_NUM이 2이고, P2_KEYS가 할당돼 있어야 등장)
P2_NAME = "2P"
P2_COLOR = "#ef4444"
P2_X = 480
P2_Y = 240
P2_KEYS = ["Up", "Down", "Left", "Right"]

# 공통
PLAYER_SIZE = 50
PLAYER_SPEED = 12

# 코인
COIN_COLOR = "#facc15"
COIN_COUNT = 5
