"""Yerel oyuncu ayarları ve yeni mini oyunlar. Python 3.9+ / pygame-ce."""
import array
import json
import math
import random
from pathlib import Path

import pygame

COLORS = ((67, 222, 231), (255, 93, 153), (255, 211, 93), (92, 230, 158),
          (165, 112, 255), (255, 142, 76), (112, 165, 255), (235, 236, 245))
COSTUMES = ("Normal", "Sapka", "Tac", "Kulaklik")
THEMES = ("Gece", "Buz", "Orman", "Gunbatimi")
THEME_TINTS = ((255, 255, 255), (190, 235, 255), (184, 245, 198), (255, 203, 174))
EXTRA_GAMES = (
    ("Buz Arenasi", "BA", COLORS[6]),
    ("Renk Yarisi", "RY", COLORS[5]),
    ("Platform Yarisi", "PY", COLORS[4]),
    ("Top Tasima", "TT", COLORS[2]),
    ("Labirent Yarisi", "LY", COLORS[3]),
    ("Hafiza Oyunu", "HO", COLORS[0]),
    ("Kacis Arenasi", "KA", COLORS[1]),
)
BOARD = pygame.Rect(216, 158, 748, 418)
DIRECTIONS = ("up", "left", "down", "right")
VECTORS = ((0, -1), (-1, 0), (0, 1), (1, 0))


class PartySettings:
    def __init__(self, path):
        self.path = Path(path)
        self.data = {
            "profiles": [{"name": "P%d" % (i + 1), "color": i, "costume": 0}
                         for i in range(4)],
            "directions": {}, "actions": {}, "favorites": [], "order": [],
            "theme": 0, "sound": True, "music": False, "volume": 45,
            "wins": [0, 0, 0, 0], "history": [],
        }
        try:
            saved = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                for key in self.data:
                    if key in saved and isinstance(saved[key], type(self.data[key])):
                        self.data[key] = saved[key]
        except (OSError, ValueError):
            pass
        profiles = self.data["profiles"]
        if len(profiles) != 4 or any(
                not isinstance(p, dict) or not isinstance(p.get("name"), str)
                or not isinstance(p.get("color"), int) or not 0 <= p["color"] < len(COLORS)
                or not isinstance(p.get("costume"), int) or not 0 <= p["costume"] < len(COSTUMES)
                for p in profiles):
            self.data["profiles"] = [{"name": "P%d" % (i + 1), "color": i, "costume": 0}
                                     for i in range(4)]
        self.data["theme"] = max(0, min(len(THEMES) - 1, self.data["theme"]))
        self.data["volume"] = max(0, min(100, self.data["volume"]))
        self.data["favorites"] = [i for i in self.data["favorites"]
                                  if isinstance(i, int) and 0 <= i < 11 + len(EXTRA_GAMES)]
        wins = self.data["wins"]
        if len(wins) != 4 or any(not isinstance(n, int) or n < 0 for n in wins):
            self.data["wins"] = [0, 0, 0, 0]
        self.data["history"] = [
            h for h in self.data["history"] if isinstance(h, dict)
            and isinstance(h.get("game"), int) and 0 <= h["game"] < 11 + len(EXTRA_GAMES)
            and h.get("count") in (2, 3, 4) and h.get("winner") in (None, 0, 1, 2, 3)
            and isinstance(h.get("names"), list) and len(h["names"]) >= h["count"]
        ][:50]
        self.error = ""

    def save(self):
        try:
            temporary = self.path.with_suffix(".tmp")
            temporary.write_text(json.dumps(self.data, ensure_ascii=False, indent=2),
                                 encoding="utf-8")
            temporary.replace(self.path)
            self.error = ""
        except OSError:
            self.error = "Ayarlar kaydedilemedi."

    def name(self, index):
        return self.data["profiles"][index]["name"]

    def color(self, index):
        return COLORS[self.data["profiles"][index]["color"]]

    def costume(self, index):
        return self.data["profiles"][index]["costume"]

    def costume_name(self, index):
        return COSTUMES[self.costume(index)]

    def cycle_color(self, index):
        used = {p["color"] for i, p in enumerate(self.data["profiles"]) if i != index}
        current = self.data["profiles"][index]["color"]
        for step in range(1, len(COLORS) + 1):
            candidate = (current + step) % len(COLORS)
            if candidate not in used:
                self.data["profiles"][index]["color"] = candidate
                break
        self.save()

    def toggle_favorite(self, index):
        favorites = self.data["favorites"]
        if index in favorites:
            favorites.remove(index)
        else:
            favorites.append(index)
        self.save()

    def record(self, game, count, winner):
        if winner is not None:
            self.data["wins"][winner] += 1
        self.data["history"].insert(0, {"game": game, "count": count, "winner": winner,
                                        "names": [self.name(i) for i in range(count)]})
        del self.data["history"][50:]
        self.save()


class PartyAudio:
    """Kısa özgün sesler; ses aygıtı yoksa oyun sessiz çalışır."""
    def __init__(self, settings):
        self.settings = settings
        self.effects = {}
        self.music = None
        self.ready = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            rate, fmt, channels = pygame.mixer.get_init()
            if fmt != -16:
                return
            self.effects["click"] = self.tone([660], rate, channels, 0.065)
            self.effects["point"] = self.tone([660, 880], rate, channels, 0.10)
            self.effects["win"] = self.tone([523, 659, 784, 1047], rate, channels, 0.16)
            self.music = self.tone([262, 330, 392, 330, 294, 349, 440, 349,
                                    262, 330, 523, 392, 294, 349, 392, 330],
                                   rate, channels, 0.24)
            self.ready = True
            self.sync()
        except (pygame.error, TypeError, ValueError):
            pass

    @staticmethod
    def tone(notes, rate, channels, duration):
        samples = array.array("h")
        size = int(rate * duration)
        for frequency in notes:
            for i in range(size):
                envelope = min(1.0, i / max(1, rate * 0.012),
                               (size - i) / max(1, rate * 0.045))
                value = int(3300 * envelope * math.sin(2 * math.pi * frequency * i / rate))
                samples.extend([value] * channels)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, effect):
        if self.ready and self.settings.data["sound"]:
            sound = self.effects[effect]
            sound.set_volume(self.settings.data["volume"] / 100.0)
            sound.play()

    def sync(self):
        if not self.ready or self.music is None:
            return
        if self.settings.data["music"]:
            self.music.set_volume(self.settings.data["volume"] / 180.0)
            if not self.music.get_num_channels():
                self.music.play(loops=-1)
        else:
            self.music.stop()


def make_maze():
    rng = random.Random(27)
    width, height = 15, 11
    grid = [[1] * width for _ in range(height)]
    grid[1][1] = 0
    stack = [(1, 1)]
    while stack:
        x, y = stack[-1]
        choices = [(x + dx * 2, y + dy * 2, dx, dy) for dx, dy in VECTORS
                   if 0 < x + dx * 2 < width - 1 and 0 < y + dy * 2 < height - 1
                   and grid[y + dy * 2][x + dx * 2]]
        if not choices:
            stack.pop()
            continue
        nx, ny, dx, dy = rng.choice(choices)
        grid[y + dy][x + dx] = grid[ny][nx] = 0
        stack.append((nx, ny))
    return grid


class ExtraRound:
    """Yeni oyunların durumu ve girişleri; çizimden bağımsız çalışır."""
    def __init__(self, game, count):
        self.game = game
        self.count = count
        self.time = 0.0
        self.over = False
        self.winner = None
        self.players = []
        self.rng = random.Random()
        self.target = self.rng.randrange(count)
        self.maze = make_maze()
        self.sequence = []
        self.memory_round = 0
        self.memory_phase = "show"
        self.phase_time = 0.0
        self.hazards = [[320.0, 265.0, 120.0, 90.0],
                        [820.0, 470.0, -105.0, -125.0],
                        [610.0, 220.0, 80.0, 140.0]]
        for i in range(count):
            x = 590 + math.cos(i * 2 * math.pi / count) * 175
            y = 367 + math.sin(i * 2 * math.pi / count) * 105
            self.players.append({"x": x, "y": y, "vx": 0.0, "vy": 0.0,
                                 "alive": True, "score": 0, "progress": 0.0,
                                 "jump": 0.0, "jump_v": 0.0, "stun": 0.0,
                                 "ball_x": 440.0, "ball_y": float(self.lane(i).centery),
                                 "carrying": False,
                                 "mx": 1, "my": 1, "move_wait": 0.0,
                                 "memory": 0, "mistakes": 0})
            if game == 14:
                self.players[-1]["x"] = 265
                self.players[-1]["y"] = self.lane(i).centery
        self.new_sequence()

    def new_sequence(self):
        self.sequence = [self.rng.randrange(4) for _ in range(min(3 + self.memory_round, 7))]
        self.memory_phase = "show"
        self.phase_time = 0.0
        for p in self.players:
            p["memory"] = 0
            p["mistakes"] = 0

    def finish(self, winner):
        self.over, self.winner = True, winner

    def best(self, field):
        best = max(p[field] for p in self.players)
        leaders = [i for i, p in enumerate(self.players) if p[field] == best]
        self.finish(leaders[0] if len(leaders) == 1 else None)

    def bounds(self):
        inset = min(145, int(self.time * 3.5)) if self.game == 17 else 0
        return pygame.Rect(260 + inset, 190 + inset, 660 - inset * 2, 350 - inset * 2)

    def keydown(self, key, directions, actions):
        if self.over:
            return
        for i, keys in enumerate(directions[:self.count]):
            p = self.players[i]
            if not p["alive"]:
                continue
            if self.game in (15, 16) and key in [keys[d] for d in DIRECTIONS]:
                direction = [keys[d] for d in DIRECTIONS].index(key)
                if self.game == 15 and p["move_wait"] <= 0:
                    self.maze_move(p, direction)
                    p["move_wait"] = 0.16
                elif self.game == 16 and self.memory_phase == "input":
                    n = p["memory"]
                    if n < len(self.sequence):
                        if direction == self.sequence[n]:
                            p["memory"] += 1
                            if p["memory"] == len(self.sequence):
                                p["score"] += 1
                        else:
                            p["memory"] = 0
                            p["mistakes"] += 1
                return
            if self.game in (13, 14) and key == actions[self.game][i]:
                if self.game == 13 and p["jump"] <= 0:
                    p["jump_v"] = 390.0
                    p["jump"] = 0.01
                elif self.game == 14:
                    if p["carrying"]:
                        p["carrying"] = False
                        p["ball_x"], p["ball_y"] = p["x"], p["y"]
                    elif math.hypot(p["x"] - p["ball_x"], p["y"] - p["ball_y"]) < 32:
                        p["carrying"] = True
                return

    def maze_move(self, p, direction):
        dx, dy = VECTORS[direction]
        x, y = p["mx"] + dx, p["my"] + dy
        if 0 <= x < 15 and 0 <= y < 11 and not self.maze[y][x]:
            p["mx"], p["my"] = x, y
            if (x, y) == (13, 9):
                p["score"] = 1

    def update(self, delta, directions, pressed):
        if self.over:
            return
        self.time += delta
        for p in self.players:
            p["move_wait"] = max(0, p["move_wait"] - delta)
        if self.game in (11, 12, 14, 17):
            bounds = self.bounds()
            for i, p in enumerate(self.players):
                if not p["alive"]:
                    continue
                keys = directions[i]
                dx = int(pressed(keys["right"])) - int(pressed(keys["left"]))
                dy = int(pressed(keys["down"])) - int(pressed(keys["up"]))
                length = max(1, math.hypot(dx, dy))
                if self.game == 11:
                    drag = math.exp(-2.2 * delta)
                    p["vx"] = p["vx"] * drag + dx / length * 470 * delta
                    p["vy"] = p["vy"] * drag + dy / length * 470 * delta
                    p["x"] += p["vx"] * delta
                    p["y"] += p["vy"] * delta
                else:
                    speed = 205 if self.game == 14 else 230
                    p["x"] += dx / length * speed * delta
                    p["y"] += dy / length * speed * delta
                if self.game in (11, 17):
                    if not bounds.inflate(-18, -18).collidepoint(p["x"], p["y"]):
                        p["alive"] = False
                elif self.game == 14:
                    lane = self.lane(i)
                    p["x"] = max(245, min(930, p["x"]))
                    p["y"] = max(lane.top + 12, min(lane.bottom - 12, p["y"]))
                    if p["carrying"] and p["x"] >= 885:
                        p["score"] += 1
                        p["carrying"] = False
                        p["ball_x"], p["ball_y"] = 440, lane.centery
                    elif p["carrying"]:
                        p["ball_x"], p["ball_y"] = p["x"], p["y"]
                else:
                    p["x"] = max(bounds.left + 10, min(bounds.right - 10, p["x"]))
                    p["y"] = max(bounds.top + 10, min(bounds.bottom - 10, p["y"]))
                    if math.hypot(p["x"] - self.target_pos()[0], p["y"] - self.target_pos()[1]) < 25:
                        p["score"] += 1
                        self.target = (self.target + self.rng.randrange(1, self.count)) % self.count
            if self.game == 11:
                for i, a in enumerate(self.players):
                    for b in self.players[i + 1:]:
                        if not a["alive"] or not b["alive"]:
                            continue
                        dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                        distance = math.hypot(dx, dy)
                        if 0 < distance < 28:
                            nx, ny = dx / distance, dy / distance
                            a["vx"] -= nx * 95
                            a["vy"] -= ny * 95
                            b["vx"] += nx * 95
                            b["vy"] += ny * 95
            if self.game == 17:
                bounds = self.bounds().inflate(-32, -32)
                for h in self.hazards:
                    h[0] += h[2] * delta
                    h[1] += h[3] * delta
                    if not bounds.left <= h[0] <= bounds.right:
                        h[2] *= -1
                        h[0] = max(bounds.left, min(bounds.right, h[0]))
                    if not bounds.top <= h[1] <= bounds.bottom:
                        h[3] *= -1
                        h[1] = max(bounds.top, min(bounds.bottom, h[1]))
                    for p in self.players:
                        if math.hypot(p["x"] - h[0], p["y"] - h[1]) < 21:
                            p["alive"] = False
        elif self.game == 13:
            for p in self.players:
                p["stun"] = max(0, p["stun"] - delta)
                if not p["stun"]:
                    p["progress"] += 125 * delta
                if p["jump"] > 0:
                    p["jump"] += p["jump_v"] * delta
                    p["jump_v"] -= 900 * delta
                    if p["jump"] <= 0:
                        p["jump"] = 0
                for obstacle in range(260, 1200, 180):
                    if abs(p["progress"] - obstacle) < 19 and p["jump"] < 30 and not p["stun"]:
                        p["progress"] = max(0, obstacle - 24)
                        p["stun"] = 0.45
            if any(p["progress"] >= 1200 for p in self.players):
                self.best("progress")
        elif self.game == 15:
            for i, p in enumerate(self.players):
                if p["move_wait"] <= 0:
                    for d, name in enumerate(DIRECTIONS):
                        if pressed(directions[i][name]):
                            self.maze_move(p, d)
                            p["move_wait"] = 0.16
                            break
            if any(p["score"] for p in self.players):
                winners = [i for i, p in enumerate(self.players) if p["score"]]
                self.finish(winners[0] if len(winners) == 1 else None)
        elif self.game == 16:
            self.phase_time += delta
            if self.memory_phase == "show" and self.phase_time >= len(self.sequence) * 0.65 + 0.4:
                self.memory_phase, self.phase_time = "input", 0.0
            elif self.memory_phase == "input" and (
                    self.phase_time >= 7 or all(p["memory"] == len(self.sequence) for p in self.players)):
                self.memory_round += 1
                if self.memory_round >= 5:
                    self.best("score")
                else:
                    self.new_sequence()
        if self.game in (11, 17):
            alive = [i for i, p in enumerate(self.players) if p["alive"]]
            if len(alive) <= 1 or self.time >= 60:
                self.finish(alive[0] if len(alive) == 1 else None)
        elif self.game in (12, 14) and any(p["score"] >= 5 if self.game == 12
                                           else p["score"] >= 3 for p in self.players):
            self.best("score")

    def lane(self, index):
        height = 390 // self.count
        return pygame.Rect(230, 172 + index * height, 720, height - 5)

    def target_pos(self):
        positions = ((340, 245), (840, 245), (340, 490), (840, 490))
        return positions[self.target]

    def maze_layout(self, index):
        cols = 2 if self.count > 2 else self.count
        rows = 2 if self.count > 2 else 1
        width, height = 720 // cols, 390 // rows
        cell = min((width - 28) // 15, (height - 25) // 11)
        x = 230 + (index % cols) * width + (width - 15 * cell) // 2
        y = 175 + (index // cols) * height + (height - 11 * cell) // 2
        return x, y, cell

    def draw(self, screen, ui, settings, directions, actions, mouse):
        text, button = ui["text"], ui["button"]
        small, medium = ui["small"], ui["medium"]
        white, muted = (244, 246, 255), (160, 171, 207)
        colors = [settings.color(i) for i in range(self.count)]
        title = EXTRA_GAMES[self.game - 11][0].upper()
        hints = {
            11: "Kaygan zeminde kal; carpisma rakipleri iter.",
            12: "Gosterilen renkli noktaya ilk ulasan puan alir. 5 puan kazanir.",
            13: "Engellere yaklasirken aksiyon tusuyla zipla.",
            14: "Topa yaklasip aksiyona bas; topu sagdaki hedefe tasi.",
            15: "Labirentte yildiza ulas. Yon tuslarini kullan.",
            16: "Gosterilen yon sirasini kendi yon tuslarinla tekrarla.",
            17: "Daralan alanda hareketli engellerden kac.",
        }
        text(title, medium, white, 60, 38)
        text(hints[self.game], small, muted, 62, 74)
        button(pygame.Rect(1000, 42, 120, 44), "MENU", (61, 70, 116), mouse, small)
        for i in range(self.count):
            rect = pygame.Rect(60 + i * 276, 103, 254, 40)
            pygame.draw.rect(screen, (35, 43, 79), rect)
            pygame.draw.rect(screen, colors[i], rect, 2)
            label = "" if self.game == 13 else directions[i]["move_label"]
            if self.game in (13, 14):
                label += (" + " if label else "") + pygame.key.name(actions[self.game][i]).upper()
            text(settings.name(i), small, colors[i], rect.x + 8, rect.y + 2)
            text(label[:29], small, white, rect.x + 8, rect.y + 20)
        pygame.draw.rect(screen, (24, 33, 66), BOARD)
        pygame.draw.rect(screen, (103, 118, 164), BOARD, 4)
        if self.game in (11, 17):
            bounds = self.bounds()
            pygame.draw.rect(screen, (67, 111, 145) if self.game == 11 else (47, 78, 96), bounds)
            pygame.draw.rect(screen, (173, 218, 228), bounds, 5)
            if self.game == 17:
                for x, y, _, _ in self.hazards:
                    pygame.draw.rect(screen, (255, 139, 89), (int(x) - 13, int(y) - 13, 26, 26))
            else:
                for x in range(bounds.left + 15, bounds.right - 10, 40):
                    pygame.draw.rect(screen, (105, 157, 181), (x, bounds.top + 12, 16, 3))
        elif self.game == 12:
            for i in range(self.count):
                x, y = self.target_pos_for(i)
                pygame.draw.rect(screen, colors[i], (x - 21, y - 21, 42, 42))
                if i == self.target:
                    pygame.draw.rect(screen, white, (x - 27, y - 27, 54, 54), 4)
        elif self.game == 13:
            for i, p in enumerate(self.players):
                lane = self.lane(i)
                pygame.draw.rect(screen, (53, 70, 100), lane)
                pygame.draw.line(screen, (135, 156, 183), (lane.left, lane.bottom - 14),
                                 (lane.right, lane.bottom - 14), 3)
                for obstacle in range(260, 1200, 180):
                    x = 320 + obstacle - p["progress"]
                    if lane.left <= x <= lane.right:
                        pygame.draw.rect(screen, (232, 145, 80),
                                         (int(x), lane.bottom - 44, 28, 30))
                text("%d%%" % min(100, int(p["progress"] / 12)), small, white,
                     lane.right - 62, lane.top + 3)
        elif self.game == 14:
            for i in range(self.count):
                lane = self.lane(i)
                pygame.draw.rect(screen, (47, 79, 92), lane)
                pygame.draw.rect(screen, colors[i], (885, lane.top + 4, 42, lane.height - 8), 4)
                p = self.players[i]
                if not p["carrying"]:
                    pygame.draw.circle(screen, (255, 222, 112),
                                       (int(p["ball_x"]), int(p["ball_y"])), 10)
                text("%d/3" % p["score"], small, white, lane.left + 5, lane.top + 2)
        elif self.game == 15:
            for i, p in enumerate(self.players):
                x, y, cell = self.maze_layout(i)
                for row, line in enumerate(self.maze):
                    for col, wall in enumerate(line):
                        color = (87, 108, 157) if wall else (33, 47, 77)
                        pygame.draw.rect(screen, color, (x + col * cell, y + row * cell, cell, cell))
                pygame.draw.rect(screen, (255, 219, 91), (x + 13 * cell, y + 9 * cell, cell, cell))
                pygame.draw.rect(screen, colors[i], (x + p["mx"] * cell + 1,
                                                     y + p["my"] * cell + 1, cell - 2, cell - 2))
                text(settings.name(i), small, colors[i], x, y - 20)
        elif self.game == 16:
            labels = ("YUKARI", "SOL", "ASAGI", "SAG")
            if self.memory_phase == "show":
                index = int(self.phase_time / 0.65)
                label = labels[self.sequence[index]] if index < len(self.sequence) else "HAZIR"
                text(label, ui["big"], white, 590, 335, center=True)
            else:
                text("SIRAYI TEKRARLA", medium, white, 590, 300, center=True)
                for i, p in enumerate(self.players):
                    text("%s %d/%d" % (settings.name(i), p["memory"], len(self.sequence)),
                         small, colors[i], 300 + i * 180, 420, center=True)
            return
        if self.game == 15:
            return
        for i, p in enumerate(self.players):
            if not p["alive"]:
                continue
            if self.game == 13:
                lane = self.lane(i)
                x, y = 320, lane.bottom - 60 - int(min(p["jump"], lane.height - 62))
            else:
                x, y = int(p["x"]), int(p["y"]) - 22
            ui["avatar"](x, y, colors[i])
            if self.game == 14 and p["carrying"]:
                pygame.draw.circle(screen, (255, 222, 112), (int(x), int(y) - 5), 9)
            if self.game == 12:
                text(str(p["score"]), small, colors[i], int(x), int(y) - 20, center=True)

    def target_pos_for(self, index):
        return ((340, 245), (840, 245), (340, 490), (840, 490))[index]


class FeatureMenu:
    """Aynı düzen çizim ve tıklama için kullanılır."""
    def __init__(self):
        self.player = 0
        self.action_index = 0
        self.order_page = 0
        self.editing = False
        self.binding = None
        self.message = ""

    def buttons(self, page, settings, games, directions, actions, tournament):
        items = []

        def add(x, y, w, h, label, *command):
            items.append((pygame.Rect(x, y, w, h), label, command))

        add(1000, 42, 120, 44, "GERI", "back")
        if page == "features":
            entries = (("Oyuncular", "profiles"), ("Tus ayarlari", "controls"),
                       ("Ses ve tema", "audio"), ("Istatistikler", "stats"),
                       ("Oyun sirasi", "order"), ("Turnuva", "tournament_setup"))
            for i, (label, dest) in enumerate(entries):
                add(235 + (i % 2) * 365, 190 + (i // 2) * 115, 340, 82,
                    label, "page", dest)
        elif page in ("profiles", "controls"):
            for i in range(4):
                add(250 + i * 150, 140, 130, 44, "P%d" % (i + 1), "player", i)
            if page == "profiles":
                add(350, 235, 480, 54, "Ismi duzenle", "name")
                add(350, 315, 480, 54, "Rengi degistir", "color")
                add(350, 395, 480, 54, "Kostum: " + settings.costume_name(self.player),
                    "costume")
                if self.editing:
                    add(350, 475, 480, 48, "Kaydet / Enter", "name_save")
            else:
                action_games = sorted(actions)
                game = action_games[self.action_index % len(action_games)]
                add(270, 212, 70, 42, "<", "action_game", -1)
                add(840, 212, 70, 42, ">", "action_game", 1)
                for row, field in enumerate(DIRECTIONS):
                    key = directions[self.player][field]
                    add(415, 275 + row * 54, 350, 44,
                        field.upper() + "  " + pygame.key.name(key).upper(), "bind", field)
                add(415, 491, 350, 44, "AKSIYON  " +
                    pygame.key.name(actions[game][self.player]).upper(), "bind", "action")
                add(415, 555, 350, 44, "Varsayilan tuslar", "reset_keys")
        elif page == "audio":
            d = settings.data
            add(350, 190, 480, 52, "Efekt sesi: " + ("Acik" if d["sound"] else "Kapali"),
                "setting", "sound")
            add(350, 260, 480, 52, "Muzik: " + ("Acik" if d["music"] else "Kapali"),
                "setting", "music")
            add(350, 330, 100, 48, "-", "volume", -10)
            add(730, 330, 100, 48, "+", "volume", 10)
            add(350, 405, 480, 52, "Tema: " + THEMES[d["theme"]], "theme")
            add(350, 480, 480, 52, "Tam ekran: " +
                ("Acik" if pygame.display.get_surface() and
                 pygame.display.get_surface().get_flags() & pygame.FULLSCREEN else "Kapali"),
                "fullscreen")
        elif page == "order":
            order = settings.data["order"]
            for row, index in enumerate(order[self.order_page * 8:self.order_page * 8 + 8]):
                y = 145 + row * 54
                add(740, y, 65, 42, "^", "order_move", index, -1)
                add(815, y, 65, 42, "v", "order_move", index, 1)
            add(390, 600, 90, 44, "<", "order_page", -1)
            add(700, 600, 90, 44, ">", "order_page", 1)
            add(480, 660, 220, 40, "Varsayilana don", "reset_order")
        elif page == "stats":
            pass
        elif page == "tournament_setup":
            add(365, 245, 450, 65, "5 turluk turnuva", "tournament", 5)
            add(365, 340, 450, 65, "10 turluk turnuva", "tournament", 10)
        elif page == "tournament_end":
            add(420, 555, 340, 56, "Oyun listesine don", "back")
        return items

    def draw(self, page, screen, ui, settings, games, directions, actions, tournament, mouse):
        text, button = ui["text"], ui["button"]
        small, medium, big = ui["small"], ui["medium"], ui["big"]
        white, muted, yellow = (244, 246, 255), (160, 171, 207), (255, 211, 93)
        titles = {"features": "OZELLIKLER", "profiles": "OYUNCULAR", "controls": "TUS AYARLARI",
                  "audio": "SES VE TEMA", "stats": "ISTATISTIKLER", "order": "OYUN SIRASI",
                  "tournament_setup": "TURNIVA", "tournament_end": "TURNIVA SONUCU"}
        text(titles[page], medium, white, 60, 42)
        text("TWO THREE FOUR PLAYER GAMES", small, muted, 62, 80)
        if page in ("profiles", "controls"):
            text(settings.name(self.player), medium, settings.color(self.player), 590, 112, center=True)
        if page == "profiles":
            text("Oyuncu sec, ismini, rengini ve kostumunu ayarla.", small, muted, 590, 575, center=True)
            if self.editing:
                text("Yeni isim: " + self.message, medium, yellow, 590, 555, center=True)
        elif page == "controls":
            game = sorted(actions)[self.action_index % len(actions)]
            text(games[game][0], small, yellow, 590, 233, center=True)
            if self.binding or self.message:
                text(self.message or "Yeni tusa bas (ESC iptal)", small, yellow, 590, 640, center=True)
        elif page == "audio":
            text("Ses seviyesi: %d%%" % settings.data["volume"], small, yellow, 590, 355, center=True)
            if self.message:
                text(self.message, small, yellow, 590, 590, center=True)
        elif page == "order":
            order = settings.data["order"]
            for row, index in enumerate(order[self.order_page * 8:self.order_page * 8 + 8]):
                text("%02d  %s" % (self.order_page * 8 + row + 1, games[index][0]),
                     small, white, 310, 155 + row * 54)
            text("%d / %d" % (self.order_page + 1, max(1, math.ceil(len(order) / 8))),
                 small, muted, 590, 622, center=True)
        elif page == "stats":
            for i in range(4):
                text("%s  %d galibiyet" % (settings.name(i), settings.data["wins"][i]),
                     medium, settings.color(i), 285 + (i % 2) * 335, 150 + (i // 2) * 55)
            text("SON TURLAR", small, yellow, 285, 275)
            for row, entry in enumerate(settings.data["history"][:8]):
                winner = entry["winner"]
                name = "Berabere" if winner is None else entry["names"][winner]
                text("%s  /  %d kisi  /  %s" % (games[entry["game"]][0], entry["count"], name),
                     small, white, 285, 306 + row * 32)
            if not settings.data["history"]:
                text("Henuz tamamlanan tur yok.", small, muted, 285, 310)
        elif page == "tournament_setup":
            text("Secili oyuncu sayisiyla rastgele oyunlar oynanir.", small, muted,
                 590, 185, center=True)
        elif page == "tournament_end" and tournament:
            scores = tournament["scores"]
            text("TURNIVA BITTI", big, yellow, 590, 175, center=True)
            for i, score in enumerate(scores):
                text("%s  %d" % (settings.name(i), score), medium, settings.color(i),
                     590, 260 + i * 58, center=True)
        for rect, label, _ in self.buttons(page, settings, games, directions, actions, tournament):
            button(rect, label, (61, 70, 116), mouse, small)
        if settings.error:
            text(settings.error, small, yellow, 590, 708, center=True)
