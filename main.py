"""
Git 시연용 간단한 게임

- 1P는 WASD, 2P는 방향키로 캐릭터를 움직여 코인을 모음 (키는 config.py에서 바꿀 수 있음)
- config.py의 PLAYER_NUM을 2로 바꾸면 2P가 등장함
  단, P2_KEYS에 이동 키가 할당돼 있지 않으면 2P는 등장하지 않음
- config.py를 고치고 저장하면 게임을 다시 켜지 않아도 바로 반영됨
- 소스트리에서 브랜치를 바꾸면 화면 오른쪽 위에 지금 브랜치 이름이 표시됨
- config.py에 충돌 표시(<<<<<<<)가 남아 있으면 화면에 경고가 뜸

실행: python main.py   (파이썬만 설치돼 있으면 됨. 추가 설치 없음)
"""

import os
import random
import tkinter as tk
from tkinter import font as tkfont

WIDTH, HEIGHT = 640, 480
MAX_PLAYERS = 2
HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "config.py")

DEFAULTS = {
    "TITLE": "Git 데모 게임",
    "BG_COLOR": "#1e2230",
    "PLAYER_NUM": 1,
    "PLAYER_NAME": "Player",
    "PLAYER_COLOR": "#3b82f6",
    "PLAYER_X": 320,
    "PLAYER_Y": 240,
    "P1_KEYS": ["w", "s", "a", "d"],
    "P2_NAME": "2P",
    "P2_COLOR": "#ef4444",
    "P2_X": 480,
    "P2_Y": 240,
    "P2_KEYS": [],
    "PLAYER_SIZE": 50,
    "PLAYER_SPEED": 12,
    "COIN_COLOR": "#facc15",
    "COIN_COUNT": 5,
}


def load_config():
    """config.py를 읽어 설정 값을 돌려줌. 문제가 있으면 (None, 오류 메시지)."""
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            source = f.read()
    except OSError:
        return None, "config.py 파일을 찾을 수 없음"
    if "<<<<<<<" in source or ">>>>>>>" in source:
        return None, "config.py에 충돌 표시가 남아 있음. 충돌을 해결하고 저장하세요"
    values = {}
    try:
        exec(compile(source, "config.py", "exec"), {}, values)
    except Exception as e:  # 문법 오류 등
        return None, f"config.py 오류: {e.__class__.__name__}"
    merged = dict(DEFAULTS)
    merged.update({k: v for k, v in values.items() if k in DEFAULTS})
    return merged, None


def valid_keys(keys):
    """위, 아래, 왼쪽, 오른쪽 네 개의 키가 모두 할당돼 있으면 소문자 목록으로 돌려줌."""
    if not isinstance(keys, (list, tuple)) or len(keys) != 4:
        return None
    if not all(isinstance(k, str) and k.strip() for k in keys):
        return None
    return [k.strip().lower() for k in keys]


def player_specs(cfg):
    """PLAYER_NUM과 키 할당을 보고 등장할 플레이어 목록과 안내 문구를 돌려줌."""
    table = [
        ("1P", cfg["PLAYER_NAME"], cfg["PLAYER_COLOR"], cfg["PLAYER_X"], cfg["PLAYER_Y"], cfg["P1_KEYS"]),
        ("2P", cfg["P2_NAME"], cfg["P2_COLOR"], cfg["P2_X"], cfg["P2_Y"], cfg["P2_KEYS"]),
    ]
    try:
        wanted = int(cfg["PLAYER_NUM"])
    except (TypeError, ValueError):
        wanted = 1
    notices = []
    if wanted > MAX_PLAYERS:
        notices.append(f"플레이어는 {MAX_PLAYERS}명까지 가능")
    specs = []
    for tag, name, color, x, y, keys in table[:max(0, min(wanted, MAX_PLAYERS))]:
        k = valid_keys(keys)
        if k is None:
            key_var = "P" + tag[0] + "_KEYS"  # 1P → P1_KEYS, 2P → P2_KEYS
            notices.append(f"{tag} 이동 키({key_var})가 할당되지 않아 {tag}가 등장하지 않음")
            continue
        specs.append({"tag": tag, "name": name, "color": color, "start": (float(x), float(y)), "keys": k})
    return specs, notices


def find_git_dir():
    path = HERE
    while True:
        candidate = os.path.join(path, ".git")
        if os.path.isdir(candidate):
            return candidate
        parent = os.path.dirname(path)
        if parent == path:
            return None
        path = parent


def current_branch():
    git_dir = find_git_dir()
    if not git_dir:
        return "Git 레포 아님"
    try:
        with open(os.path.join(git_dir, "HEAD"), encoding="utf-8") as f:
            head = f.read().strip()
    except OSError:
        return "?"
    if head.startswith("ref: refs/heads/"):
        return head[len("ref: refs/heads/"):]
    return head[:7]  # 특정 커밋을 체크아웃한 상태


def file_mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return None


class Game:
    def __init__(self, root):
        self.root = root
        self.cfg = dict(DEFAULTS)
        self.error = None
        self.notices = []
        self.keys = set()
        self.players = []

        families = set(tkfont.families())
        face = next((f for f in ("Malgun Gothic", "맑은 고딕", "Apple SD Gothic Neo", "Noto Sans CJK KR") if f in families), None)
        self.font_small = (face, 12) if face else ("TkDefaultFont", 12)
        self.font_bold = (face, 13, "bold") if face else ("TkDefaultFont", 13, "bold")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, highlightthickness=0)
        self.canvas.pack()

        root.bind("<KeyPress>", lambda e: self.keys.add(e.keysym.lower()))
        root.bind("<KeyRelease>", lambda e: self.keys.discard(e.keysym.lower()))

        # 처음부터 config.py에 문제가 있어도 게임이 뜨도록 기본값으로 먼저 준비
        self.players = [{"tag": "1P", "name": "Player", "color": DEFAULTS["PLAYER_COLOR"],
                         "start": (320.0, 240.0), "keys": ["w", "s", "a", "d"], "x": 320.0, "y": 240.0, "score": 0}]
        self.spawn_coins()
        self.apply_config(first=True)
        self.watch = (file_mtime(CONFIG_PATH), current_branch())
        self.tick()
        self.check_files()

    # ---------- 설정 ----------
    def apply_config(self, first=False):
        new, err = load_config()
        self.error = err
        if new is None:
            return
        old_count = self.cfg["COIN_COUNT"]
        self.cfg = new
        specs, self.notices = player_specs(new)

        # 이미 있던 플레이어는 위치와 점수를 이어받음 (시작 위치를 바꿨으면 그 위치로 이동)
        previous = {p["tag"]: p for p in self.players}
        players = []
        for spec in specs:
            p = dict(spec)
            before = previous.get(spec["tag"])
            if before and not first and before["start"] == spec["start"]:
                p["x"], p["y"], p["score"] = before["x"], before["y"], before["score"]
            else:
                p["x"], p["y"] = spec["start"]
                p["score"] = before["score"] if before else 0
            players.append(p)
        self.players = players

        if first or new["COIN_COUNT"] != old_count:
            self.spawn_coins()
        self.root.title(f'{new["TITLE"]}  [{current_branch()}]')

    def spawn_coins(self):
        rng = random.Random(42)
        self.coins = []
        gap = (self.cfg["PLAYER_SIZE"] + 60) ** 2
        while len(self.coins) < int(self.cfg["COIN_COUNT"]):
            cx, cy = rng.randint(40, WIDTH - 40), rng.randint(80, HEIGHT - 40)
            # 캐릭터 바로 옆에는 코인을 두지 않음
            if all((cx - p["x"]) ** 2 + (cy - p["y"]) ** 2 > gap for p in self.players):
                self.coins.append((cx, cy))

    def check_files(self):
        state = (file_mtime(CONFIG_PATH), current_branch())
        if state != self.watch:
            self.watch = state
            self.apply_config()
        self.root.after(400, self.check_files)

    # ---------- 게임 루프 ----------
    def tick(self):
        speed = float(self.cfg["PLAYER_SPEED"])
        half = self.cfg["PLAYER_SIZE"] / 2
        r = half + 10
        for p in self.players:
            up, down, left, right = p["keys"]
            dx = (right in self.keys) - (left in self.keys)
            dy = (down in self.keys) - (up in self.keys)
            p["x"] = min(max(p["x"] + dx * speed, half), WIDTH - half)
            p["y"] = min(max(p["y"] + dy * speed, 50 + half), HEIGHT - half)
            before = len(self.coins)
            self.coins = [(cx, cy) for cx, cy in self.coins if (cx - p["x"]) ** 2 + (cy - p["y"]) ** 2 > r * r]
            p["score"] += before - len(self.coins)
        if not self.coins:
            self.spawn_coins()
        self.draw()
        self.root.after(33, self.tick)

    def draw(self):
        c, cfg = self.canvas, self.cfg
        c.delete("all")
        c.configure(bg=cfg["BG_COLOR"])

        # 위쪽 정보 줄: 플레이어별 점수, 브랜치 이름
        c.create_rectangle(0, 0, WIDTH, 44, fill="#11141c", outline="")
        x = 16
        for p in self.players:
            c.create_text(x, 22, text=f'{p["tag"]}  {p["score"]}', anchor="w", fill=p["color"], font=self.font_bold)
            x += 110
        c.create_text(WIDTH - 16, 22, text=f"브랜치: {current_branch()}", anchor="e", fill="#fbbf24", font=self.font_bold)

        # 코인
        for cx, cy in self.coins:
            c.create_oval(cx - 10, cy - 10, cx + 10, cy + 10, fill=cfg["COIN_COLOR"], outline="")

        # 캐릭터
        s = cfg["PLAYER_SIZE"]
        for p in self.players:
            px, py = p["x"], p["y"]
            c.create_rectangle(px - s / 2, py - s / 2, px + s / 2, py + s / 2, fill=p["color"], outline="white", width=2)
            ex = s * 0.18
            for sx in (-1, 1):
                c.create_oval(px + sx * ex - s * 0.09, py - s * 0.2, px + sx * ex + s * 0.09, py - s * 0.02, fill="white", outline="")
            c.create_text(px, py - s / 2 - 12, text=p["name"], fill="white", font=self.font_small)

        # 아래쪽 안내: 오류(빨강)가 있으면 오류, 없으면 안내(노랑)
        if self.error:
            c.create_rectangle(20, HEIGHT - 70, WIDTH - 20, HEIGHT - 20, fill="#7f1d1d", outline="#f87171", width=2)
            c.create_text(WIDTH / 2, HEIGHT - 45, text=self.error, fill="white", font=self.font_bold)
        elif self.notices:
            c.create_rectangle(20, HEIGHT - 70, WIDTH - 20, HEIGHT - 20, fill="#713f12", outline="#facc15", width=2)
            c.create_text(WIDTH / 2, HEIGHT - 45, text=self.notices[0], fill="white", font=self.font_bold)


if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    Game(root)
    root.mainloop()
