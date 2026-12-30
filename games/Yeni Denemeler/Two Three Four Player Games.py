"""A pixel-art party game hub with local multiplayer mini games.

Made with pygame-ce. New games and settings live in party_features.py.
"""

import math
import os
import random
import sys
from pathlib import Path

import pygame
sys.path.insert(0, str(Path(__file__).resolve().parent))
from party_features import (COLORS, COSTUMES, THEMES, THEME_TINTS, EXTRA_GAMES,
                            DIRECTIONS, ExtraRound, FeatureMenu, PartyAudio, PartySettings)


pygame.init()

WIDTH = 1180
HEIGHT = 740
FPS = 60
TITLE = "Two Three Four Player Games"

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)
clock = pygame.time.Clock()

FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "assets", "MinecraftSeven.ttf")
FONT = pygame.font.Font(FONT_PATH, 22)
SMALL = pygame.font.Font(FONT_PATH, 16)
MEDIUM = pygame.font.Font(FONT_PATH, 30)
BIG = pygame.font.Font(FONT_PATH, 56)
HUGE = pygame.font.Font(FONT_PATH, 72)

BG_TOP = (14, 20, 48)
BG_BOTTOM = (29, 20, 59)
WHITE = (244, 246, 255)
MUTED = (160, 171, 207)
PINK = (255, 93, 153)
CYAN = (67, 222, 231)
YELLOW = (255, 211, 93)
PURPLE = (165, 112, 255)
GREEN = (92, 230, 158)

MINI_GAMES = [
    ("Yilan", "YL", CYAN),
    ("Tanklar", "TK", PINK),
    ("Tavuk Yarisi", "TY", YELLOW),
    ("Akvaryum Baligi", "AB", CYAN),
    ("Ralli Yarislari", "RY", GREEN),
    ("Sumo", "SU", PINK),
    ("Mikro Hiz Yarisi", "MH", YELLOW),
    ("Kaykay Yarisi", "KY", PURPLE),
    ("Guvercin Besleme", "GB", GREEN),
    ("Uzayli Tenis", "UT", PURPLE),
    ("Futbol", "FB", GREEN),
] + list(EXTRA_GAMES)

# Supported player counts are tracked per game, so the selector never has to
# assume that every future game works in every mode.
GAME_PLAYER_COUNTS = {index: (2, 3, 4) for index in range(len(MINI_GAMES))}

# Each player has a separate keyboard zone. Movement games use the full zone;
# timing games use that player's action key.
PLAYER_KEYS = (
    {"up": pygame.K_w, "left": pygame.K_a, "down": pygame.K_s,
     "right": pygame.K_d, "move_label": "WASD"},
    {"up": pygame.K_UP, "left": pygame.K_LEFT, "down": pygame.K_DOWN,
     "right": pygame.K_RIGHT, "move_label": "OKLAR"},
    {"up": pygame.K_i, "left": pygame.K_j, "down": pygame.K_k,
     "right": pygame.K_l, "move_label": "IJKL"},
    {"up": pygame.K_t, "left": pygame.K_f, "down": pygame.K_g,
     "right": pygame.K_h, "move_label": "TFGH"},
)

# Action keys differ for every minigame and player. The shared directional
# clusters remain familiar for movement based games.
GAME_ACTION_KEYS = {
    1: (pygame.K_SPACE, pygame.K_RETURN, pygame.K_u, pygame.K_1),
    2: (pygame.K_q, pygame.K_RCTRL, pygame.K_o, pygame.K_2),
    3: (pygame.K_e, pygame.K_RSHIFT, pygame.K_p, pygame.K_3),
    4: (pygame.K_z, pygame.K_BACKSPACE, pygame.K_v, pygame.K_4),
    5: (pygame.K_x, pygame.K_RALT, pygame.K_b, pygame.K_5),
    7: (pygame.K_c, pygame.K_TAB, pygame.K_n, pygame.K_6),
    8: (pygame.K_v, pygame.K_MINUS, pygame.K_c, pygame.K_7),
    9: (pygame.K_b, pygame.K_EQUALS, pygame.K_z, pygame.K_8),
    10: (pygame.K_n, pygame.K_LEFTBRACKET, pygame.K_x, pygame.K_9),
    13: (pygame.K_SPACE, pygame.K_RETURN, pygame.K_u, pygame.K_1),
    14: (pygame.K_q, pygame.K_RCTRL, pygame.K_o, pygame.K_2),
}

DEFAULT_DIRECTIONS = tuple(dict(keys) for keys in PLAYER_KEYS)
DEFAULT_ACTIONS = dict(GAME_ACTION_KEYS)
save_path = os.environ.get("PARTY_SAVE_PATH", str(Path(__file__).with_name("party_save.json")))
settings = PartySettings(save_path)
feature_menu = FeatureMenu()
audio = None if os.environ.get("PARTY_NO_AUDIO") else PartyAudio(settings)
if (not all(isinstance(i, int) for i in settings.data["order"])
        or sorted(settings.data["order"]) != list(range(len(MINI_GAMES)))):
    settings.data["order"] = list(range(len(MINI_GAMES)))

TANK_BLOCKS = [
    pygame.Rect(548, 292, 78, 20),
    pygame.Rect(548, 390, 78, 20),
    pygame.Rect(446, 345, 20, 56),
    pygame.Rect(708, 345, 20, 56),
]

page = "home"
player_count = 2
selected_game = None
notice_until = 0
movement_pulses = {}
round_delay = 0.0
menu_page = 0
favorites_only = False
extra_round = None
tournament_state = None
result_recorded = False
fullscreen = False
GAME_MENU_RECT = pygame.Rect(1000, 42, 120, 44)
REPLAY_RECT = pygame.Rect(422, 422, 158, 48)
RESULT_MENU_RECT = pygame.Rect(600, 422, 158, 48)


def available_game_indices():
    """Return games that support the currently selected player count."""
    return [index for index in settings.data["order"]
            if player_count in GAME_PLAYER_COUNTS.get(index, ())
            and (not favorites_only or index in settings.data["favorites"])]


def visible_game_indices():
    return available_game_indices()[menu_page * 12:menu_page * 12 + 12]


TOOLBAR = {
    "previous": pygame.Rect(62, 652, 64, 42),
    "next": pygame.Rect(210, 652, 64, 42),
    "favorites": pygame.Rect(320, 652, 175, 42),
    "random": pygame.Rect(510, 652, 175, 42),
    "tournament": pygame.Rect(700, 652, 190, 42),
    "features": pygame.Rect(905, 652, 215, 42),
}


def favorite_rect(card):
    return pygame.Rect(card.right - 38, card.bottom - 36, 28, 28)


def game_card_rect(position):
    start_x, start_y = 60, 190
    card_w, card_h = 342, 91
    gap_x, gap_y = 24, 16
    col = position % 3
    row = position // 3
    return pygame.Rect(start_x + col * (card_w + gap_x),
                       start_y + row * (card_h + gap_y), card_w, card_h)


def control_label(game_index, player_index):
    keys = PLAYER_KEYS[player_index]
    player = settings.name(player_index)
    if game_index in (0, 11, 12, 15, 16, 17):
        return "%s %s" % (player, keys["move_label"])
    if game_index == 6:
        return "%s %s/%s" % (player, pygame.key.name(keys["left"]).upper(),
                              pygame.key.name(keys["right"]).upper())
    action = pygame.key.name(GAME_ACTION_KEYS[game_index][player_index]).upper()
    if game_index in (1, 5):
        return "%s %s + %s" % (player, keys["move_label"], action)
    if game_index == 4:
        return "%s %s" % (player, action)
    return "%s %s" % (player, action)


def control_hint(game_index):
    hints = {
        0: "Yon vermek icin kendi yon tuslarini kullan.",
        1: "Hareket: yon tuslari   |   Atis: oyuncunun aksiyon tusu",
        2: "Aksiyon tusuyla yercekimi tarafini degistir; platform bosluklarindan kac.",
        3: "Balik gorunur gorunmez kendi aksiyon tusuna bas.",
        4: "Viraj zamanlamasi icin aksiyon tusuna bas.",
        5: "Yon tuslariyla hareket et; aksiyon tusuyla rakibi it.",
        6: "Sol/sag tuslariyla serit degistir ve engellerden kac.",
        7: "Aksiyon tusuna hizli hizli basarak kaykayi hizlandir.",
        8: "Guvercinin agzi acikken aksiyon tusuna basip atis yap.",
        9: "Top sana yaklasinca kendi aksiyon tusuna bas.",
        10: "Kalecinin boslugunu bulunca aksiyon tusuna bas.",
    }
    return hints.get(game_index, "Her oyuncu kendi tuslariyla oynar.")


def make_background():
    """Create a crisp, block-built night-sky backdrop."""
    surface = pygame.Surface((WIDTH, HEIGHT))
    surface.fill((18, 25, 57))

    # Broad, flat color bands keep the art crisp at the full window size.
    pygame.draw.rect(surface, (20, 29, 66), (0, 180, WIDTH, 270))
    pygame.draw.rect(surface, (23, 30, 65), (0, 450, WIDTH, 150))
    pygame.draw.rect(surface, (29, 35, 69), (0, 600, WIDTH, 140))

    # Pixel stars are small square clusters, not blurred dots.
    random.seed(234)
    for unused in range(95):
        x = random.randrange(0, WIDTH // 8) * 8
        y = random.randrange(0, 67) * 8
        size = random.choice((4, 4, 8))
        color = random.choice(((111, 148, 211), (132, 145, 197), (79, 112, 175)))
        pygame.draw.rect(surface, color, (x, y, size, size))

    # A distant blocky skyline gives the screens a little depth.
    skyline = [132, 116, 148, 104, 128, 92, 142, 110, 126, 98,
               154, 118, 138, 100, 130, 108, 148, 96, 124, 112,
               142, 102, 130, 116, 150]
    for index, top in enumerate(skyline):
        x = index * 48
        pygame.draw.rect(surface, (35, 43, 78), (x, HEIGHT - top, 48, top))
        pygame.draw.rect(surface, (47, 55, 91), (x, HEIGHT - top, 48, 8))

    return surface


BACKGROUND = make_background()
BASE_BACKGROUND = BACKGROUND
PARTICLES = []
for unused in range(55):
    PARTICLES.append(
        [random.randrange(WIDTH), random.randrange(HEIGHT),
         random.uniform(0.25, 1.0), random.randrange(1, 3)]
    )


def draw_text(text, font, color, x, y, center=False):
    image = font.render(text, False, color)
    rect = image.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(image, rect)
    return rect


def draw_particles(delta):
    for particle in PARTICLES:
        particle[1] -= particle[2] * delta * 22
        if particle[1] < -5:
            particle[0] = random.randrange(WIDTH)
            particle[1] = HEIGHT + 5
        size = 4 if particle[3] == 1 else 8
        x = int(particle[0] // 4) * 4
        y = int(particle[1] // 4) * 4
        pygame.draw.rect(screen, (125, 150, 207), (x, y, size, size))


def draw_panel(rect, fill=(28, 35, 73, 235), border=(93, 111, 171, 90), radius=4):
    panel = pygame.Surface((rect.width + 12, rect.height + 12), pygame.SRCALPHA)
    pygame.draw.rect(panel, (0, 0, 0, 58), (6, 7, rect.width, rect.height), border_radius=radius)
    pygame.draw.rect(panel, fill, (6, 2, rect.width, rect.height), border_radius=radius)
    pygame.draw.rect(panel, border, (6, 2, rect.width, rect.height), width=1, border_radius=radius)
    screen.blit(panel, (rect.x - 6, rect.y - 2))


def draw_button(rect, label, color, mouse_pos, font=FONT, subtitle=None):
    hovered = rect.collidepoint(mouse_pos)
    lift = 3 if hovered else 0
    fill = tuple(min(255, int(channel * (1.12 if hovered else 1.0))) for channel in color)
    shadow = pygame.Rect(rect.x, rect.y + 6 - lift, rect.width, rect.height)
    pygame.draw.rect(screen, (9, 13, 33), shadow, border_radius=4)
    button_rect = rect.move(0, -lift)
    pygame.draw.rect(screen, fill, button_rect, border_radius=4)
    pygame.draw.rect(screen, (255, 255, 255, 90), button_rect, width=2, border_radius=4)
    if subtitle:
        draw_text(label, font, WHITE, button_rect.centerx, button_rect.centery - 8, center=True)
        draw_text(subtitle, SMALL, (235, 238, 255), button_rect.centerx, button_rect.centery + 16, center=True)
    else:
        draw_text(label, font, WHITE, button_rect.centerx, button_rect.centery, center=True)
    return rect


def draw_brand_mark(x, y, size=64):
    """Four pixel tiles make the original four-player logo."""
    unit = max(6, size // 8)
    start_x = x - unit * 4
    start_y = y - unit * 4
    spots = [(0, 0, CYAN), (4, 0, PINK), (0, 4, YELLOW), (4, 4, GREEN)]
    for grid_x, grid_y, color in spots:
        tile = pygame.Rect(start_x + grid_x * unit, start_y + grid_y * unit,
                           unit * 4, unit * 4)
        pygame.draw.rect(screen, (12, 18, 42), tile.move(0, unit))
        pygame.draw.rect(screen, color, tile)
        pygame.draw.rect(screen, WHITE, tile, width=2)
        pygame.draw.rect(screen, tuple(max(0, channel - 55) for channel in color),
                         (tile.x, tile.bottom - unit, tile.width, unit))


def draw_pixel_avatar(center_x, top_y, shirt_color):
    """Draw a tiny block character from individual square pixels."""
    unit = 6
    outline = (12, 17, 38)
    shade = tuple(max(0, channel - 55) for channel in shirt_color)
    skin = (245, 190, 130)
    hair = (60, 43, 47)
    x = center_x - unit * 3
    y = int(top_y)

    # Hair and face.
    pygame.draw.rect(screen, outline, (x + unit, y, unit * 4, unit * 4))
    pygame.draw.rect(screen, hair, (x + unit, y, unit * 4, unit * 2))
    pygame.draw.rect(screen, skin, (x + unit, y + unit * 2, unit * 4, unit * 2))
    pygame.draw.rect(screen, outline, (x + unit * 2, y + unit * 3, unit, unit))
    pygame.draw.rect(screen, outline, (x + unit * 4, y + unit * 3, unit, unit))

    # Square torso, arms, trousers and shoes.
    pygame.draw.rect(screen, outline, (x, y + unit * 4, unit * 6, unit * 3))
    pygame.draw.rect(screen, shirt_color, (x + unit, y + unit * 4, unit * 4, unit * 2))
    pygame.draw.rect(screen, shade, (x + unit, y + unit * 5, unit * 4, unit))
    pygame.draw.rect(screen, shirt_color, (x, y + unit * 4, unit, unit * 2))
    pygame.draw.rect(screen, shirt_color, (x + unit * 5, y + unit * 4, unit, unit * 2))
    pygame.draw.rect(screen, (63, 79, 132), (x + unit, y + unit * 6, unit * 4, unit))
    step = int(pygame.time.get_ticks() / 180) % 2
    pygame.draw.rect(screen, outline, (x + unit, y + unit * 7, unit * 2, unit - step * 2))
    pygame.draw.rect(screen, outline, (x + unit * 3, y + unit * 7, unit * 2, unit - (1 - step) * 2))
    if shirt_color in SNAKE_COLORS:
        costume = settings.costume(SNAKE_COLORS.index(shirt_color))
        if costume == 1:
            pygame.draw.rect(screen, shade, (x + unit, y - unit, unit * 4, unit * 2))
            pygame.draw.rect(screen, shirt_color, (x, y + unit, unit * 6, unit))
        elif costume == 2:
            pygame.draw.rect(screen, (255, 215, 85), (x + unit, y - unit, unit * 4, unit * 2))
            for crown_x in (1, 2, 4):
                pygame.draw.rect(screen, (255, 231, 125), (x + unit * crown_x, y - unit * 2, unit, unit))
        elif costume == 3:
            pygame.draw.rect(screen, shirt_color, (x, y + unit, unit, unit * 3))
            pygame.draw.rect(screen, shirt_color, (x + unit * 5, y + unit, unit, unit * 3))


def draw_home(mouse_pos):
    draw_brand_mark(WIDTH // 2, 156, 88)
    draw_text("TWO THREE FOUR", MEDIUM, CYAN, WIDTH // 2, 231, center=True)
    draw_text("PLAYER GAMES", HUGE, WHITE, WIDTH // 2, 292, center=True)
    draw_text("Arkadaslarla ayni klavyede mini oyun gecesi", FONT, MUTED,
              WIDTH // 2, 350, center=True)

    play_rect = pygame.Rect(WIDTH // 2 - 155, 421, 310, 70)
    draw_button(play_rect, "OYUNLARA GOZ AT", (90, 85, 235), mouse_pos, MEDIUM)

    # Four small pixel people introduce the local multiplayer idea.
    for index, color in enumerate(SNAKE_COLORS):
        x = WIDTH // 2 - 114 + index * 76
        bob = math.sin(pygame.time.get_ticks() / 360.0 + index) * 5
        snapped_y = int((515 + bob) // 6) * 6
        draw_pixel_avatar(x, snapped_y, color)

    draw_text("BASLAMAK ICIN BUTONA TIKLA", SMALL, MUTED, WIDTH // 2, 632, center=True)
    return [play_rect]


def draw_game_selection(mouse_pos):
    draw_brand_mark(72, 61, 48)
    draw_text("MINI OYUNLAR", MEDIUM, WHITE, 115, 45)
    draw_text("Oyuncu sayisini sec; liste bu sayida oynanabilen oyunlari gosterir.",
              SMALL, MUTED, 115, 78)

    back_rect = pygame.Rect(1000, 43, 120, 44)
    draw_button(back_rect, "GERI", (61, 70, 116), mouse_pos, SMALL)

    draw_text("OYUNCU SAYISI", SMALL, MUTED, 62, 137)
    player_rects = []
    for index, count in enumerate((2, 3, 4)):
        rect = pygame.Rect(190 + index * 74, 124, 58, 45)
        active = player_count == count
        color = (92, 91, 232) if active else (49, 56, 99)
        draw_button(rect, str(count), color, mouse_pos, FONT)
        player_rects.append((rect, count))
    visible_games = available_game_indices()
    draw_text("AYNI KLAVYE  |  %d OYUN" % len(available_game_indices()), SMALL,
              (132, 147, 187), 445, 138)
    visible_games = visible_game_indices()

    start_x = 60
    start_y = 190
    card_w = 342
    card_h = 91
    gap_x = 24
    gap_y = 16
    game_rects = []

    for position, index in enumerate(visible_games):
        name, code, accent = MINI_GAMES[index]
        rect = game_card_rect(position)
        hovered = rect.collidepoint(mouse_pos)
        selected = selected_game == index
        panel_fill = (39, 47, 93, 245) if hovered or selected else (27, 34, 69, 235)
        border = accent + (145,) if selected else (94, 108, 157, 90)
        draw_panel(rect, panel_fill, border, 17)

        icon_rect = pygame.Rect(rect.x + 17, rect.y + 17, 56, 56)
        pygame.draw.rect(screen, (13, 18, 42), icon_rect.move(0, 4))
        pygame.draw.rect(screen, accent, icon_rect)
        pygame.draw.rect(screen, WHITE, icon_rect, width=2)
        draw_text(code, SMALL, (20, 26, 53), icon_rect.centerx, icon_rect.centery, center=True)
        draw_text(name, FONT, WHITE, rect.x + 88, rect.y + 19)
        badge_rect = pygame.Rect(rect.x + 88, rect.y + 52, 117, 22)
        pygame.draw.rect(screen, (45, 56, 100), badge_rect)
        draw_text("%d OYUNCU" % player_count, SMALL, (200, 209, 239),
                  badge_rect.centerx, badge_rect.centery, center=True)
        star = favorite_rect(rect)
        favorite = index in settings.data["favorites"]
        pygame.draw.rect(screen, (79, 65, 105) if favorite else (45, 56, 100), star)
        draw_text("*" if favorite else "+", FONT, YELLOW if favorite else MUTED,
                  star.centerx, star.centery, center=True)
        game_rects.append((rect, index))

    total_pages = max(1, math.ceil(len(available_game_indices()) / 12))
    for name, label in (("previous", "<"), ("next", ">"),
                        ("favorites", "Favoriler: " + ("Acik" if favorites_only else "Kapali")),
                        ("random", "Rastgele"), ("tournament", "Turnuva"),
                        ("features", "Ayarlar ve ozellikler")):
        draw_button(TOOLBAR[name], label, (61, 70, 116), mouse_pos, SMALL)
    draw_text("%d/%d" % (menu_page + 1, total_pages), SMALL, WHITE, 168, 673, center=True)
    draw_text("KART: OYNA   +: FAVORI   |   ESC: GERI", SMALL, MUTED, 62, 711)
    return [back_rect], player_rects, game_rects


def draw_game_detail(mouse_pos):
    if selected_game is None:
        return draw_game_selection(mouse_pos)

    name, code, accent = MINI_GAMES[selected_game]
    draw_brand_mark(72, 61, 48)
    draw_text("OYUN DETAYI", MEDIUM, WHITE, 115, 45)
    draw_text("Secim ekranina donmek icin geri tusuna bas.", SMALL, MUTED, 115, 78)

    back_rect = pygame.Rect(1000, 43, 120, 44)
    draw_button(back_rect, "GERI", (61, 70, 116), mouse_pos, SMALL)

    card = pygame.Rect(210, 172, 760, 405)
    draw_panel(card, (28, 36, 76, 244), accent + (120,), 2)
    icon = pygame.Rect(WIDTH // 2 - 36, 246, 72, 72)
    pygame.draw.rect(screen, (11, 16, 38), icon.move(0, 6))
    pygame.draw.rect(screen, accent, icon)
    pygame.draw.rect(screen, WHITE, icon, width=3)
    draw_text(code, MEDIUM, (20, 26, 53), icon.centerx, icon.centery, center=True)
    draw_text(name.upper(), BIG, WHITE, WIDTH // 2, 382, center=True)
    draw_text("OYUNCU SAYISI: %d" % player_count, FONT, accent,
              WIDTH // 2, 429, center=True)
    draw_text("Bu mini oyunun oynanabilir surumunu sonraki adimda ekleyecegiz.",
              SMALL, MUTED, WIDTH // 2, 493, center=True)

    add_rect = pygame.Rect(WIDTH // 2 - 143, 603, 286, 54)
    draw_button(add_rect, "TAMAM, DEVAM EDELIM", (83, 78, 210), mouse_pos, SMALL)
    return [back_rect, add_rect]


SNAKE_CELL = 22
SNAKE_COLS = 34
SNAKE_ROWS = 19
SNAKE_BOARD = pygame.Rect(216, 158, SNAKE_COLS * SNAKE_CELL, SNAKE_ROWS * SNAKE_CELL)
SNAKE_COLORS = [settings.color(i) for i in range(4)]
snakes = []
snake_food = (0, 0)
snake_accumulator = 0.0
snake_over = False
snake_winner = None

arcade_state = {}
current_game = 0


def reset_snake_game():
    """Start a fresh round with the chosen number of players."""
    global snakes, snake_food, snake_accumulator, snake_over, snake_winner, round_delay
    round_delay = 2.0
    middle_x = SNAKE_COLS // 2
    middle_y = SNAKE_ROWS // 2
    starts = [
        ((4, middle_y), (1, 0)),
        ((SNAKE_COLS - 5, middle_y), (-1, 0)),
        ((middle_x, 4), (0, 1)),
        ((middle_x, SNAKE_ROWS - 5), (0, -1)),
    ]
    snakes = []
    for index in range(player_count):
        head, direction = starts[index]
        body = [head]
        for segment in range(1, 3):
            body.append((head[0] - direction[0] * segment,
                         head[1] - direction[1] * segment))
        snakes.append({"body": body, "direction": direction,
                       "pending_direction": None, "alive": True})
    snake_food = place_snake_food()
    snake_accumulator = 0.0
    snake_over = False
    snake_winner = None


def place_snake_food():
    occupied = set()
    for snake in snakes:
        occupied.update(snake["body"])
    empty = [(x, y) for y in range(SNAKE_ROWS) for x in range(SNAKE_COLS)
             if (x, y) not in occupied]
    return random.choice(empty) if empty else None


def queue_snake_direction(key):
    for index, keys in enumerate(PLAYER_KEYS[:player_count]):
        directions = {keys["up"]: (0, -1), keys["left"]: (-1, 0),
                      keys["down"]: (0, 1), keys["right"]: (1, 0)}
        snake = snakes[index]
        if key not in directions or not snake["alive"]:
            continue
        direction = directions[key]
        dx, dy = snake["direction"]
        if (snake["pending_direction"] is None and direction != (-dx, -dy)
                and direction != (dx, dy)):
            snake["pending_direction"] = direction
        return


def update_snake_round(delta):
    global snake_accumulator, snake_food, snake_over, snake_winner
    if snake_over:
        return

    snake_accumulator += delta
    step_time = 0.14
    while snake_accumulator >= step_time and not snake_over:
        snake_accumulator -= step_time
        next_heads = {}
        eating = set()
        for index, snake in enumerate(snakes):
            if not snake["alive"]:
                continue
            if snake["pending_direction"] is not None:
                snake["direction"] = snake["pending_direction"]
                snake["pending_direction"] = None
            dx, dy = snake["direction"]
            head = snake["body"][0]
            next_head = (head[0] + dx, head[1] + dy)
            next_heads[index] = next_head
            if next_head == snake_food:
                eating.add(index)

        knocked_out = set()
        for index, head in next_heads.items():
            if not (0 <= head[0] < SNAKE_COLS and 0 <= head[1] < SNAKE_ROWS):
                knocked_out.add(index)
                continue

            for other_index, other in enumerate(snakes):
                if not other["alive"]:
                    continue
                body_to_check = other["body"]
                if other_index not in eating:
                    body_to_check = body_to_check[:-1]
                if head in body_to_check:
                    knocked_out.add(index)
                    break

        for first in next_heads:
            for second in next_heads:
                if first < second and next_heads[first] == next_heads[second]:
                    knocked_out.add(first)
                    knocked_out.add(second)
                elif first < second and next_heads[first] == snakes[second]["body"][0] \
                        and next_heads[second] == snakes[first]["body"][0]:
                    knocked_out.add(first)
                    knocked_out.add(second)

        for index, snake in enumerate(snakes):
            if not snake["alive"]:
                continue
            if index in knocked_out:
                snake["alive"] = False
                continue
            snake["body"].insert(0, next_heads[index])
            if index not in eating:
                snake["body"].pop()
        if any(index not in knocked_out for index in eating):
            snake_food = place_snake_food()

        living = [index for index, snake in enumerate(snakes) if snake["alive"]]
        if len(living) <= 1:
            snake_over = True
            snake_winner = living[0] if living else None


def draw_pixel_snake(snake, index):
    color = SNAKE_COLORS[index]
    body = snake["body"]
    for segment_index, (grid_x, grid_y) in enumerate(body):
        x = SNAKE_BOARD.x + grid_x * SNAKE_CELL
        y = SNAKE_BOARD.y + grid_y * SNAKE_CELL
        inset = 2 if segment_index else 1
        rect = pygame.Rect(x + inset, y + inset,
                           SNAKE_CELL - inset * 2, SNAKE_CELL - inset * 2)
        pygame.draw.rect(screen, color, rect)
        highlight = tuple(min(255, component + 45) for component in color)
        pygame.draw.rect(screen, highlight,
                         (rect.x + 2, rect.y + 2, max(2, rect.width - 4), 3))

    # Two tiny square eyes make the head direction easy to read.
    head_x = SNAKE_BOARD.x + body[0][0] * SNAKE_CELL
    head_y = SNAKE_BOARD.y + body[0][1] * SNAKE_CELL
    dx, dy = snake["direction"]
    if dx:
        eye_x = head_x + (SNAKE_CELL - 7 if dx > 0 else 3)
        eyes = [(eye_x, head_y + 5), (eye_x, head_y + 13)]
    else:
        eye_y = head_y + (SNAKE_CELL - 7 if dy > 0 else 3)
        eyes = [(head_x + 5, eye_y), (head_x + 13, eye_y)]
    for eye in eyes:
        pygame.draw.rect(screen, (18, 24, 52), (eye[0], eye[1], 4, 4))


def draw_snake_game(mouse_pos):
    draw_text("YILAN ARENASI", MEDIUM, WHITE, 60, 38)
    draw_text("Son hayatta kalan kazanir!", SMALL, MUTED, 62, 74)
    back_rect = pygame.Rect(1000, 42, 120, 44)
    draw_button(back_rect, "MENU", (61, 70, 116), mouse_pos, SMALL)

    # The selected two, three, or four player layout is shown above the arena.
    for index, snake in enumerate(snakes):
        x = 60 + index * 276
        panel = pygame.Rect(x, 103, 254, 40)
        color = SNAKE_COLORS[index]
        fill = (35, 43, 79, 235) if snake["alive"] else (31, 33, 49, 200)
        draw_panel(panel, fill, color + (150,), 3)
        pygame.draw.rect(screen, color if snake["alive"] else (88, 91, 112),
                         (x + 10, 116, 14, 14))
        status = control_label(0, index) if snake["alive"] else "P%d ELENDI" % (index + 1)
        draw_text(status, SMALL,
                  WHITE if snake["alive"] else MUTED, x + 34, 112)

    board_shadow = SNAKE_BOARD.move(0, 6)
    pygame.draw.rect(screen, (8, 12, 29), board_shadow)
    pygame.draw.rect(screen, (22, 32, 61), SNAKE_BOARD)
    pygame.draw.rect(screen, (89, 107, 157), SNAKE_BOARD, 3)

    for grid_y in range(SNAKE_ROWS):
        for grid_x in range(SNAKE_COLS):
            if (grid_x + grid_y) % 2 == 0:
                pygame.draw.rect(screen, (25, 37, 67),
                                 (SNAKE_BOARD.x + grid_x * SNAKE_CELL,
                                  SNAKE_BOARD.y + grid_y * SNAKE_CELL,
                                  SNAKE_CELL, SNAKE_CELL))

    if snake_food is not None:
        food_x = SNAKE_BOARD.x + snake_food[0] * SNAKE_CELL
        food_y = SNAKE_BOARD.y + snake_food[1] * SNAKE_CELL
        star_pattern = [
            "...#...",
            "...#...",
            "..###..",
            "#######",
            ".#####.",
            "..###..",
            ".#...#.",
        ]
        for row, line in enumerate(star_pattern):
            for column, pixel in enumerate(line):
                if pixel == "#":
                    star_color = (255, 231, 111) if row < 3 else (255, 184, 48)
                    pygame.draw.rect(screen, star_color,
                                     (food_x + 1 + column * 3,
                                      food_y + 1 + row * 3, 3, 3))

    for index, snake in enumerate(snakes):
        if snake["alive"] and snake["body"]:
            draw_pixel_snake(snake, index)

    draw_arena_theme(SNAKE_BOARD)
    draw_text("Yildizlari topla; duvara veya rakip yilanlara carpma.",
              SMALL, MUTED, 60, 605)
    draw_text("ESC: MENU", SMALL, (126, 140, 181), WIDTH - 160, 605)

    if snake_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 22, 190))
        screen.blit(overlay, (0, 0))
        draw_win_particles()
        if snake_winner is None:
            result = "BERABERE!"
            result_color = WHITE
        else:
            result = settings.name(snake_winner) + " KAZANDI!"
            result_color = SNAKE_COLORS[snake_winner]
        draw_text(result, BIG, result_color, WIDTH // 2, 300, center=True)
        draw_result_caption()
        draw_button(REPLAY_RECT, result_label(), (57, 112, 139), mouse_pos, SMALL)
        draw_button(RESULT_MENU_RECT, "MENU", (61, 70, 116), mouse_pos, SMALL)


def show_message():
    global notice_until
    if pygame.time.get_ticks() < notice_until:
        draw_text("Mini oyunu birlikte ekleyecegiz!", SMALL, YELLOW,
                  WIDTH // 2, HEIGHT - 22, center=True)


FEATURE_PAGES = ("features", "profiles", "controls", "audio", "stats", "order",
                 "tournament_setup", "tournament_end")


def apply_runtime_settings():
    global PLAYER_KEYS, BACKGROUND
    directions = [dict(k) for k in DEFAULT_DIRECTIONS]
    actions = dict(DEFAULT_ACTIONS)
    for i in range(4):
        saved = settings.data["directions"].get(str(i), {})
        if isinstance(saved, dict):
            for direction in DIRECTIONS:
                if isinstance(saved.get(direction), int):
                    directions[i][direction] = saved[direction]
        if any(directions[i][d] != DEFAULT_DIRECTIONS[i][d] for d in DIRECTIONS):
            directions[i]["move_label"] = "/".join(
                pygame.key.name(directions[i][d]).upper() for d in DIRECTIONS)
    for game, default in DEFAULT_ACTIONS.items():
        saved = settings.data["actions"].get(str(game))
        if isinstance(saved, list) and len(saved) == 4 and all(isinstance(k, int) for k in saved):
            actions[game] = tuple(saved)
    PLAYER_KEYS = tuple(directions)
    GAME_ACTION_KEYS.clear()
    GAME_ACTION_KEYS.update(actions)
    SNAKE_COLORS[:] = [settings.color(i) for i in range(4)]
    BACKGROUND = BASE_BACKGROUND.copy()
    tint = THEME_TINTS[settings.data["theme"]]
    BACKGROUND.fill(tint, special_flags=pygame.BLEND_RGB_MULT)


def toggle_fullscreen():
    global screen, fullscreen
    try:
        target = not fullscreen
        flags = pygame.SCALED | pygame.FULLSCREEN if target else 0
        screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
        fullscreen = target
    except pygame.error:
        feature_menu.message = "Tam ekran acilamadi."


def result_label():
    return "SONRAKI" if tournament_state is not None else "TEKRAR"


def leave_game():
    global page, tournament_state
    page = "games"
    tournament_state = None
    movement_pulses.clear()


def start_tournament(rounds):
    global tournament_state
    pool = [i for i in settings.data["order"] if player_count in GAME_PLAYER_COUNTS[i]]
    games = random.sample(pool, min(rounds, len(pool)))
    if not games:
        return
    tournament_state = {"games": games, "round": 0, "scores": [0] * player_count}
    start_minigame(games[0])


def continue_round():
    global page
    if tournament_state is None:
        if page == "snake":
            reset_snake_game()
            mark_new_round()
        else:
            start_minigame(current_game)
        return
    tournament_state["round"] += 1
    if tournament_state["round"] >= len(tournament_state["games"]):
        page = "tournament_end"
    else:
        start_minigame(tournament_state["games"][tournament_state["round"]])


def mark_new_round():
    global result_recorded
    result_recorded = False


def record_finished_round():
    global result_recorded
    if result_recorded or page not in ("snake", "arcade", "extra"):
        return
    if page == "snake":
        over, winner = snake_over, snake_winner
    elif page == "arcade":
        over, winner = arcade_state["over"], arcade_state["winner"]
    else:
        over, winner = extra_round.over, extra_round.winner
    if not over:
        return
    result_recorded = True
    settings.record(current_game, player_count, winner)
    if tournament_state is not None and winner is not None:
        tournament_state["scores"][winner] += 1
    if audio:
        audio.play("win")


def bind_key(field, key):
    i = feature_menu.player
    action_game = sorted(GAME_ACTION_KEYS)[feature_menu.action_index % len(GAME_ACTION_KEYS)]
    if key in (pygame.K_ESCAPE, pygame.K_F11) or not pygame.key.name(key):
        return False
    if field == "action":
        used = [keys[d] for keys in PLAYER_KEYS for d in DIRECTIONS]
        used += [k for j, k in enumerate(GAME_ACTION_KEYS[action_game]) if j != i]
    else:
        used = [keys[d] for j, keys in enumerate(PLAYER_KEYS) for d in DIRECTIONS
                if (j, d) != (i, field)]
        used += [k for values in GAME_ACTION_KEYS.values() for k in values]
    if key in used:
        return False
    if field == "action":
        values = list(GAME_ACTION_KEYS[action_game])
        values[i] = key
        settings.data["actions"][str(action_game)] = values
    else:
        settings.data["directions"].setdefault(str(i), {})[field] = key
    settings.save()
    apply_runtime_settings()
    return True


def feature_keydown(event):
    menu = feature_menu
    if menu.binding:
        if event.key == pygame.K_ESCAPE:
            menu.binding = None
            menu.message = ""
        elif bind_key(menu.binding, event.key):
            menu.binding = None
            menu.message = "Tus kaydedildi."
        else:
            menu.message = "Tus kullaniliyor veya ayrilmis. Baska tus sec."
        return True
    if menu.editing:
        if event.key == pygame.K_ESCAPE:
            menu.editing = False
        elif event.key == pygame.K_RETURN:
            save_profile_name()
        elif event.key == pygame.K_BACKSPACE:
            menu.message = menu.message[:-1]
        else:
            char = getattr(event, "unicode", "")
            if char and char.isascii() and (char.isalnum() or char == " ") and len(menu.message) < 8:
                menu.message += char.upper()
        return True
    return False


def save_profile_name():
    name = feature_menu.message.strip()
    if name:
        settings.data["profiles"][feature_menu.player]["name"] = name[:8]
        settings.save()
    feature_menu.editing = False
    feature_menu.message = ""


def handle_feature_command(command):
    global page, menu_page, favorites_only
    menu = feature_menu
    kind, *args = command
    if kind == "back":
        menu.editing, menu.binding, menu.message = False, None, ""
        if page == "tournament_end":
            tournament_state_clear()
        page = "games" if page in ("features", "tournament_setup", "tournament_end") else "features"
    elif kind == "page":
        page = args[0]
        menu.editing, menu.binding, menu.message = False, None, ""
    elif kind == "player":
        menu.player = args[0]
        menu.editing, menu.binding, menu.message = False, None, ""
    elif kind == "name":
        menu.editing, menu.message = True, settings.name(menu.player)
    elif kind == "name_save":
        save_profile_name()
    elif kind == "color":
        settings.cycle_color(menu.player)
        apply_runtime_settings()
    elif kind == "costume":
        p = settings.data["profiles"][menu.player]
        p["costume"] = (p["costume"] + 1) % len(COSTUMES)
        settings.save()
    elif kind == "action_game":
        menu.action_index = (menu.action_index + args[0]) % len(GAME_ACTION_KEYS)
        menu.binding, menu.message = None, ""
    elif kind == "bind":
        menu.binding, menu.message = args[0], ""
    elif kind == "reset_keys":
        settings.data["directions"], settings.data["actions"] = {}, {}
        settings.save()
        apply_runtime_settings()
        menu.binding, menu.message = None, "Tuslar sifirlandi."
    elif kind == "setting":
        settings.data[args[0]] = not settings.data[args[0]]
        settings.save()
        if audio:
            audio.sync()
    elif kind == "volume":
        settings.data["volume"] = max(0, min(100, settings.data["volume"] + args[0]))
        settings.save()
        if audio:
            audio.sync()
    elif kind == "theme":
        settings.data["theme"] = (settings.data["theme"] + 1) % len(THEMES)
        settings.save()
        apply_runtime_settings()
    elif kind == "fullscreen":
        toggle_fullscreen()
    elif kind == "order_move":
        order = settings.data["order"]
        pos = order.index(args[0])
        target = max(0, min(len(order) - 1, pos + args[1]))
        order[pos], order[target] = order[target], order[pos]
        menu.order_page = target // 8
        settings.save()
        menu_page = 0
    elif kind == "order_page":
        menu.order_page = max(0, min(math.ceil(len(MINI_GAMES) / 8) - 1,
                                     menu.order_page + args[0]))
    elif kind == "reset_order":
        settings.data["order"] = list(range(len(MINI_GAMES)))
        settings.save()
        menu.order_page = menu_page = 0
    elif kind == "tournament":
        start_tournament(args[0])


def start_minigame(game_index):
    global current_game, page, arcade_state, selected_game, round_delay, extra_round
    mark_new_round()
    round_delay = 2.0
    movement_pulses.clear()
    current_game = game_index
    selected_game = game_index
    if game_index >= 11:
        extra_round = ExtraRound(game_index, player_count)
        page = "extra"
        return
    if game_index == 0:
        reset_snake_game()
        page = "snake"
        return

    players = []
    for index in range(player_count):
        players.append({"alive": True, "score": 0, "progress": 0.0,
                        "lane": 1, "gravity": 1,
                        "x": 0.0, "y": 0.0})

    state = {"time": 0.0, "over": False, "winner": None, "players": players,
             "bullets": [], "obstacles": [], "next_spawn": 0.8,
             "phase": "wait", "ready_at": random.uniform(1.7, 3.0),
             "next_round": 0.0, "message": "", "message_until": 0.0,
             "ball_y": [], "last_hit": None, "ball": [590.0, 370.0],
             "ball_v": [260.0, 175.0], "keeper": 0.0, "bread": [],
             "fish_x": 590}

    tank_spots = [(282, 260), (910, 260), (282, 500), (910, 500)]
    sumo_spots = [(360, 290), (820, 290), (360, 500), (820, 500)]
    tank_facing = [(1, 0), (-1, 0), (1, 0), (-1, 0)]
    for index, player in enumerate(players):
        player["x"], player["y"] = tank_spots[index]
        player["facing"] = tank_facing[index]
        player["sx"], player["sy"] = sumo_spots[index]

    if game_index == 3:
        state["phase"] = "wait"
    elif game_index == 8:
        state["ready_at"] = random.uniform(1.5, 2.5)
    elif game_index == 9:
        state["ball"] = [590.0, 370.0]
        state["ball_v"] = tennis_serve()
    elif game_index == 10:
        state["ball_y"] = [550.0 for unused in players]
        state["keeper"] = 0.0

    arcade_state = state
    page = "arcade"


def tournament_state_clear():
    global tournament_state
    tournament_state = None


def handle_games_click(pos):
    global page, player_count, menu_page, favorites_only
    if pygame.Rect(1000, 43, 120, 44).collidepoint(pos):
        page = "home"
        return
    for i, count in enumerate((2, 3, 4)):
        if pygame.Rect(190 + i * 74, 124, 58, 45).collidepoint(pos):
            player_count, menu_page = count, 0
            return
    pages = max(1, math.ceil(len(available_game_indices()) / 12))
    for name, rect in TOOLBAR.items():
        if not rect.collidepoint(pos):
            continue
        if name == "previous":
            menu_page = max(0, menu_page - 1)
        elif name == "next":
            menu_page = min(pages - 1, menu_page + 1)
        elif name == "favorites":
            favorites_only, menu_page = not favorites_only, 0
        elif name == "random":
            pool = available_game_indices()
            if pool:
                tournament_state_clear()
                start_minigame(random.choice(pool))
        else:
            page = "tournament_setup" if name == "tournament" else "features"
            feature_menu.message = ""
        return
    for pos_index, index in enumerate(visible_game_indices()):
        rect = game_card_rect(pos_index)
        if favorite_rect(rect).collidepoint(pos):
            settings.toggle_favorite(index)
            menu_page = min(menu_page, max(0, math.ceil(len(available_game_indices()) / 12) - 1))
            return
        if rect.collidepoint(pos):
            tournament_state_clear()
            start_minigame(index)
            return


def finish_arcade(winner):
    arcade_state["over"] = True
    arcade_state["winner"] = winner


def arcade_press(player_index):
    state = arcade_state
    players = state["players"]
    if state["over"] or not players[player_index]["alive"]:
        return

    player = players[player_index]
    if current_game == 1:  # Tank Battle: fire in the direction the tank faces.
        facing_x, facing_y = player["facing"]
        state["bullets"].append([
            player_index,
            player["x"] + facing_x * 25,
            player["y"] + facing_y * 25,
            facing_x * 430.0,
            facing_y * 430.0,
        ])

    elif current_game == 2:  # Chicken Run: switch gravity to use the other platform.
        player["gravity"] *= -1

    elif current_game == 3:  # Grab the Fish: reaction round, first to three.
        if state["phase"] == "go":
            player["score"] += 1
            state["phase"] = "point"
            state["message"] = "P%d YAKALADI!" % (player_index + 1)
            state["next_round"] = state["time"] + 1.05
            if player["score"] >= 3:
                finish_arcade(player_index)
        elif state["phase"] == "wait":
            state["message"] = "ERKEN!"
            state["message_until"] = state["time"] + 0.7

    elif current_game == 4:  # Rally Drifters: time a drift on a corner.
        lap_position = player["progress"] % 1.0
        if 0.18 <= lap_position <= 0.34 or 0.68 <= lap_position <= 0.84:
            player["boost_until"] = state["time"] + 0.65

    elif current_game == 5:  # Sumo: push the nearest rival toward the edge.
        rivals = [(other_index, other) for other_index, other in enumerate(players)
                  if other_index != player_index and other["alive"]]
        if rivals:
            target_index, target = min(
                rivals,
                key=lambda item: (item[1]["sx"] - player["sx"]) ** 2
                                 + (item[1]["sy"] - player["sy"]) ** 2)
            dx = target["sx"] - player["sx"]
            dy = target["sy"] - player["sy"]
            distance = math.sqrt(dx * dx + dy * dy)
            if 0 < distance <= 62:
                target["sx"] += dx / distance * 66
                target["sy"] += dy / distance * 66

    elif current_game == 6:  # Micro Speed Racers: switch to the next lane.
        player["lane"] = (player["lane"] + 1) % 3

    elif current_game == 7:  # Skateboard Racing: tap rapidly to accelerate.
        player["progress"] += 3.2
        if player["progress"] >= 100:
            finish_arcade(player_index)

    elif current_game == 8:  # Feed the Pigeon: land the crumb in the open beak.
        if state["phase"] == "go":
            if not any(crumb[0] == player_index for crumb in state["bread"]):
                state["bread"].append([player_index, 0.0])
        else:
            state["message"] = "HEDEF ACILINCA BAS!"
            state["message_until"] = state["time"] + 0.65

    elif current_game == 9:
        side = tennis_sides()[player_index]
        if tennis_hit_available(side, state["ball"], state["ball_v"]):
            x, y = state["ball"]
            vx, vy = state["ball_v"]
            if side == "left":
                x, vx = 284, abs(vx) * 1.08
            elif side == "right":
                x, vx = 896, -abs(vx) * 1.08
            elif side == "top":
                y, vy = 216, abs(vy) * 1.08
            else:
                y, vy = 504, -abs(vy) * 1.08
            speed = math.hypot(vx, vy)
            if speed > 520:
                vx, vy = vx * 520 / speed, vy * 520 / speed
            state["ball"] = [x, y]
            state["ball_v"] = [vx, vy]
            state["last_hit"] = player_index
            player["score"] += 1
            if player["score"] >= 5:
                finish_arcade(player_index)

    elif current_game == 10:  # Soccer Challenge: shoot through the moving keeper's gap.
        ball_y = state["ball_y"][player_index]
        if 205 <= ball_y <= 355:
            keeper_lane = int(state["keeper"] * len(players))
            if keeper_lane != player_index:
                player["score"] += 1
                state["message"] = "GOL! P%d" % (player_index + 1)
                if player["score"] >= 3:
                    finish_arcade(player_index)
            else:
                state["message"] = "KALECI KURTARDI!"
            state["message_until"] = state["time"] + 0.7
            state["ball_y"][player_index] = 550.0


def tennis_sides():
    return {2: ("left", "right"), 3: ("left", "top", "right"),
            4: ("left", "top", "right", "bottom")}[player_count]


def tennis_serve():
    """Aim each serve toward an occupied paddle so every rally is playable."""
    side = random.choice(tennis_sides())
    if side in ("left", "right"):
        return [260.0 * (-1 if side == "left" else 1), random.uniform(-24, 24)]
    return [random.uniform(-30, 30), 220.0 * (-1 if side == "top" else 1)]


def tennis_hit_available(side, ball, velocity):
    x, y = ball
    vx, vy = velocity
    return {
        "left": vx < 0 and 254 <= x <= 320 and 310 <= y <= 420,
        "right": vx > 0 and 858 <= x <= 926 and 310 <= y <= 420,
        "top": vy < 0 and 188 <= y <= 244 and 535 <= x <= 645,
        "bottom": vy > 0 and 476 <= y <= 532 and 535 <= x <= 645,
    }[side]


def tank_rect_at(x, y):
    return pygame.Rect(int(x) - 18, int(y) - 16, 36, 32)


def tank_position_is_clear(player_index, x, y):
    board = pygame.Rect(216, 158, 748, 418)
    rect = tank_rect_at(x, y)
    if not board.contains(rect):
        return False
    if any(rect.colliderect(block) for block in TANK_BLOCKS):
        return False
    for other_index, other in enumerate(arcade_state["players"]):
        if other_index != player_index and other["alive"]:
            if rect.colliderect(tank_rect_at(other["x"], other["y"])):
                return False
    return True


def movement_keys():
    held = pygame.key.get_pressed()
    return lambda key: bool(held[key] or movement_pulses.get(key, 0) > 0)


def decay_movement_pulses(delta):
    for key in list(movement_pulses):
        movement_pulses[key] -= delta
        if movement_pulses[key] <= 0:
            del movement_pulses[key]


def move_tanks(delta):
    pressed = movement_keys()
    players = arcade_state["players"]
    speed = 230.0
    for index, player in enumerate(players):
        if not player["alive"]:
            continue
        keys = PLAYER_KEYS[index]
        dx = int(pressed(keys["right"])) - int(pressed(keys["left"]))
        dy = int(pressed(keys["down"])) - int(pressed(keys["up"]))
        if not dx and not dy:
            continue

        length = math.sqrt(dx * dx + dy * dy)
        dx, dy = dx / length, dy / length
        if abs(dx) >= abs(dy):
            player["facing"] = (1 if dx > 0 else -1, 0)
        else:
            player["facing"] = (0, 1 if dy > 0 else -1)

        next_x = max(238, min(942, player["x"] + dx * speed * delta))
        if tank_position_is_clear(index, next_x, player["y"]):
            player["x"] = next_x
        next_y = max(174, min(560, player["y"] + dy * speed * delta))
        if tank_position_is_clear(index, player["x"], next_y):
            player["y"] = next_y


def move_sumos(delta):
    pressed = movement_keys()
    speed = 210.0
    for index, player in enumerate(arcade_state["players"]):
        if not player["alive"]:
            continue
        keys = PLAYER_KEYS[index]
        dx = int(pressed(keys["right"])) - int(pressed(keys["left"]))
        dy = int(pressed(keys["down"])) - int(pressed(keys["up"]))
        if dx or dy:
            distance = math.sqrt(dx * dx + dy * dy)
            player["sx"] += dx / distance * speed * delta
            player["sy"] += dy / distance * speed * delta


def handle_arcade_keydown(key):
    """Route action keys; movement games read held direction keys each frame."""
    if arcade_state["over"]:
        return
    for index in range(player_count):
        if not arcade_state["players"][index]["alive"]:
            continue
        keys = PLAYER_KEYS[index]
        if current_game == 6:
            if key == keys["left"]:
                arcade_state["players"][index]["lane"] = max(
                    0, arcade_state["players"][index]["lane"] - 1)
                return
            if key == keys["right"]:
                arcade_state["players"][index]["lane"] = min(
                    2, arcade_state["players"][index]["lane"] + 1)
                return
            continue
        if current_game in GAME_ACTION_KEYS and key == GAME_ACTION_KEYS[current_game][index]:
            arcade_press(index)
            return


def update_arcade(delta):
    state = arcade_state
    if not state or state["over"]:
        return
    state["time"] += delta
    players = state["players"]

    if current_game == 1:
        move_tanks(delta)
        decay_movement_pulses(delta)
        bullets = state["bullets"]
        for bullet in bullets[:]:
            bullet[1] += bullet[3] * delta
            bullet[2] += bullet[4] * delta
            if not (216 <= bullet[1] <= 964 and 158 <= bullet[2] <= 576):
                bullets.remove(bullet)
                continue
            bullet_rect = pygame.Rect(int(bullet[1]) - 4, int(bullet[2]) - 4, 8, 8)
            if any(bullet_rect.colliderect(block) for block in TANK_BLOCKS):
                bullets.remove(bullet)
                continue
            for target_index, target in enumerate(players):
                if target_index != bullet[0] and target["alive"]:
                    if abs(target["x"] - bullet[1]) < 27 and abs(target["y"] - bullet[2]) < 27:
                        target["alive"] = False
                        if bullet in bullets:
                            bullets.remove(bullet)
                        break
        living = [i for i, player in enumerate(players) if player["alive"]]
        if len(living) <= 1:
            finish_arcade(living[0] if living else None)

    elif current_game == 2:
        state["next_spawn"] -= delta
        if state["next_spawn"] <= 0:
            lane = random.randrange(len(players))
            gap_side = random.choice((-1, 1))
            state["obstacles"].append([lane, float(WIDTH + 20), gap_side])
            state["next_spawn"] = random.uniform(0.8, 1.3)
        for obstacle in state["obstacles"][:]:
            old_x = obstacle[1]
            obstacle[1] -= 290 * delta
            lane, x, gap_side = obstacle
            if (old_x >= 266 and x <= 346 and players[lane]["alive"]
                    and players[lane]["gravity"] == gap_side):
                players[lane]["alive"] = False
            if x < 210:
                state["obstacles"].remove(obstacle)
        living = [i for i, player in enumerate(players) if player["alive"]]
        if len(living) <= 1:
            finish_arcade(living[0] if living else None)

    elif current_game == 3:
        if state["phase"] == "wait" and state["time"] >= state["ready_at"]:
            state["phase"] = "go"
            state["fish_x"] = random.choice((472, 590, 708))
        elif state["phase"] == "point" and state["time"] >= state["next_round"]:
            state["phase"] = "wait"
            state["ready_at"] = state["time"] + random.uniform(1.5, 2.8)

    elif current_game == 4:
        for player in players:
            speed = 0.24 if state["time"] < player.get("boost_until", 0) else 0.16
            player["progress"] += speed * delta
        winners = [i for i, player in enumerate(players) if player["progress"] >= 3.0]
        if winners:
            best = max(players[i]["progress"] for i in winners)
            leaders = [i for i in winners if abs(players[i]["progress"] - best) < 0.000001]
            finish_arcade(leaders[0] if len(leaders) == 1 else None)

    elif current_game == 5:
        move_sumos(delta)
        decay_movement_pulses(delta)
        alive = []
        for index, player in enumerate(players):
            if not player["alive"]:
                continue
            if not (300 <= player["sx"] <= 880 and 209 <= player["sy"] <= 527):
                player["alive"] = False
            else:
                alive.append(index)
        alive = [i for i, player in enumerate(players) if player["alive"]]
        if len(alive) <= 1:
            finish_arcade(alive[0] if alive else None)

    elif current_game == 6:
        state["next_spawn"] -= delta
        if state["next_spawn"] <= 0:
            lane = random.randrange(3)
            state["obstacles"].append([lane, 100.0])
            state["next_spawn"] = random.uniform(0.8, 1.2)
        finishers = []
        for player_index, player in enumerate(players):
            if not player["alive"]:
                continue
            previous = player["progress"]
            player["progress"] += 12.0 * delta
            for obstacle in state["obstacles"]:
                old_gap = obstacle[1] - previous
                new_gap = obstacle[1] - 12.0 * delta - player["progress"]
                if obstacle[0] == player["lane"] and old_gap >= -1.4 and new_gap <= 1.4:
                    player["alive"] = False
                    break
            if player["alive"] and player["progress"] >= 100:
                finishers.append(player_index)
        for obstacle in state["obstacles"]:
            obstacle[1] -= 12.0 * delta
        state["obstacles"] = [obstacle for obstacle in state["obstacles"] if obstacle[1] > -2]
        living = [i for i, player in enumerate(players) if player["alive"]]
        if finishers:
            finish_arcade(finishers[0] if len(finishers) == 1 else None)
        elif len(living) <= 1:
            finish_arcade(living[0] if living else None)

    elif current_game == 8:
        if state["phase"] == "wait" and state["time"] >= state["ready_at"]:
            state["phase"] = "go"
            state["next_round"] = state["time"] + 1.4
        elif state["phase"] == "go" and state["time"] >= state["next_round"]:
            state["phase"] = "wait"
            state["ready_at"] = state["time"] + random.uniform(1.2, 2.2)
        elif state["phase"] == "point" and state["time"] >= state["next_round"]:
            state["phase"] = "wait"
            state["ready_at"] = state["time"] + random.uniform(1.2, 2.2)
        for crumb in state["bread"][:]:
            if state["over"]:
                break
            crumb[1] += delta / 0.72
            progress = crumb[1]
            crumb_x = 405 + progress * 430
            crumb_y = 387 - progress * 85 - math.sin(progress * math.pi) * 10
            if (state["phase"] == "go" and 0.88 <= progress <= 1.0
                    and abs(crumb_x - 812) <= 20 and abs(crumb_y - 306) <= 22):
                player_index = crumb[0]
                players[player_index]["score"] += 1
                state["phase"] = "point"
                state["message"] = "P%d ISABET!" % (player_index + 1)
                state["message_until"] = state["time"] + 0.7
                state["next_round"] = state["time"] + 0.65
                if players[player_index]["score"] >= 3:
                    finish_arcade(player_index)
                state["bread"].remove(crumb)
            elif progress >= 1.0:
                state["message"] = "ISKA!"
                state["message_until"] = state["time"] + 0.55
                state["bread"].remove(crumb)

    elif current_game == 9:
        x, y = state["ball"]
        vx, vy = state["ball_v"]
        if state.get("serve_at", 0) > state["time"]:
            return
        x += vx * delta
        y += vy * delta
        sides = tennis_sides()
        crossed = []
        if x < 254:
            crossed.append("left")
        elif x > 926:
            crossed.append("right")
        if y < 188:
            crossed.append("top")
        elif y > 532:
            crossed.append("bottom")
        if any(side in sides for side in crossed):
            state["ball"] = [590.0, 370.0]
            state["ball_v"] = tennis_serve()
            state["serve_at"] = state["time"] + 0.8
            state["message"] = "KACIRDI! YENI SERVIS"
            state["message_until"] = state["serve_at"]
        else:
            if "left" in crossed or "right" in crossed:
                vx = -vx
            if "top" in crossed or "bottom" in crossed:
                vy = -vy
            state["ball_v"] = [vx, vy]
            state["ball"] = [max(254, min(926, x)), max(188, min(532, y))]

    elif current_game == 10:
        state["keeper"] = (state["time"] * 0.22) % 1.0
        for index in range(len(players)):
            state["ball_y"][index] -= 125 * delta
            if state["ball_y"][index] < 180:
                state["ball_y"][index] = 550.0


def draw_pixel_chicken(x, y, color):
    pygame.draw.rect(screen, (15, 20, 43), (x + 4, y + 19, 38, 8))
    pygame.draw.rect(screen, color, (x + 8, y + 4, 25, 23))
    pygame.draw.rect(screen, (245, 206, 115), (x + 25, y - 5, 17, 15))
    pygame.draw.rect(screen, (250, 129, 65), (x + 39, y, 10, 6))
    pygame.draw.rect(screen, (20, 24, 42), (x + 35, y - 2, 4, 4))
    pygame.draw.rect(screen, (235, 118, 79), (x + 13, y + 27, 5, 10))
    pygame.draw.rect(screen, (235, 118, 79), (x + 27, y + 27, 5, 10))


def draw_arcade(mouse_pos):
    state = arcade_state
    players = state["players"]
    title = MINI_GAMES[current_game][0].upper()
    draw_text(title, MEDIUM, WHITE, 60, 38)
    draw_text(control_hint(current_game), SMALL, MUTED, 62, 74)
    back_rect = pygame.Rect(1000, 42, 120, 44)
    draw_button(back_rect, "MENU", (61, 70, 116), mouse_pos, SMALL)

    for index in range(player_count):
        x = 60 + index * 276
        panel = pygame.Rect(x, 103, 254, 40)
        color = SNAKE_COLORS[index]
        alive = players[index]["alive"]
        panel_fill = (35, 43, 79, 235) if alive else (28, 31, 47, 210)
        draw_panel(panel, panel_fill, color + (150,), 3)
        pygame.draw.rect(screen, color if alive else (90, 93, 111), (x + 10, 116, 14, 14))
        label = control_label(current_game, index) if alive else "P%d ELENDI" % (index + 1)
        draw_text(label, SMALL,
                  WHITE if alive else MUTED, x + 34, 112)

    board = pygame.Rect(216, 158, 748, 418)
    pygame.draw.rect(screen, (9, 14, 34), board.move(0, 6))
    pygame.draw.rect(screen, (24, 33, 66), board)
    frame_color = ((103, 118, 164), (111, 192, 224), (91, 174, 123),
                   (220, 142, 109))[settings.data["theme"]]
    pygame.draw.rect(screen, frame_color, board, 4)

    if current_game == 1:
        for block in TANK_BLOCKS:
            pygame.draw.rect(screen, (77, 90, 127), block)
        for index, player in enumerate(players):
            if not player["alive"]:
                continue
            x, y = int(player["x"]), int(player["y"])
            color = SNAKE_COLORS[index]
            facing_x, facing_y = player["facing"]
            barrel_end = (x + int(facing_x * 25), y + int(facing_y * 25))
            pygame.draw.line(screen, (12, 17, 38), (x, y), barrel_end, 12)
            pygame.draw.line(screen, color, (x, y), barrel_end, 7)
            pygame.draw.rect(screen, (12, 17, 38), (x - 20, y - 18, 44, 42))
            pygame.draw.rect(screen, color, (x - 18, y - 16, 40, 36))
            pygame.draw.rect(screen, (235, 240, 255), (x - 6, y - 5, 16, 14))
            pygame.draw.rect(screen, (18, 24, 48), (x - 1, y - 2, 6, 6))
            draw_text(str(index + 1), SMALL, WHITE, x + 1, y + 32, center=True)
        for bullet in state["bullets"]:
            pygame.draw.rect(screen, (255, 218, 94), (int(bullet[1]), int(bullet[2]), 10, 10))
        draw_text("BAS: MERMI AT", SMALL, MUTED, 430, 600)

    elif current_game == 2:
        for index, player in enumerate(players):
            lane_y = 208 + index * (300 // max(1, player_count - 1)) if player_count > 1 else 370
            platform_rows = {-1: lane_y - 22, 1: lane_y + 38}
            for side, platform_y in platform_rows.items():
                pygame.draw.rect(screen, (54, 66, 101), (240, platform_y, 700, 7))
                for obstacle in state["obstacles"]:
                    if obstacle[0] == index and obstacle[2] == side:
                        gap_x = int(obstacle[1])
                        pygame.draw.rect(screen, (24, 33, 66),
                                         (gap_x, platform_y - 4, 34, 16))
                        pygame.draw.rect(screen, (188, 91, 86),
                                         (gap_x, platform_y + 8, 34, 4))
            if player["alive"]:
                chicken_y = lane_y - 60 if player["gravity"] < 0 else lane_y
                draw_pixel_chicken(300, chicken_y, SNAKE_COLORS[index])
                side_name = "TAVAN" if player["gravity"] < 0 else "ZEMIN"
                draw_text("P%d %s" % (index + 1, side_name), SMALL,
                          SNAKE_COLORS[index], 246, lane_y + 48)
        draw_text("TUSLA YERCEKIMINI DEGISTIR; BOSLUKTA KALMA", SMALL,
                  MUTED, 365, 600)

    elif current_game == 3:
        pygame.draw.rect(screen, (22, 71, 107), (232, 180, 716, 350))
        for y in range(205, 530, 40):
            pygame.draw.rect(screen, (39, 104, 137), (235, y, 710, 4))
        for index, player in enumerate(players):
            x = 300 + index * (570 // max(1, player_count - 1)) if player_count > 1 else 590
            pygame.draw.rect(screen, SNAKE_COLORS[index], (x, 420, 36, 36))
            draw_text(str(player["score"]), MEDIUM, WHITE, x + 18, 465, center=True)
        if state["phase"] == "go":
            fish_x = state["fish_x"]
            pygame.draw.rect(screen, (255, 194, 63), (fish_x - 28, 315, 48, 28))
            pygame.draw.rect(screen, (255, 229, 142), (fish_x - 8, 320, 8, 8))
            pygame.draw.rect(screen, (255, 155, 57), (fish_x + 16, 321, 14, 14))
            draw_text("YAKALA!", MEDIUM, YELLOW, WIDTH // 2, 270, center=True)
        elif state["phase"] == "wait":
            draw_text("BALIGI BEKLE...", MEDIUM, WHITE, WIDTH // 2, 330, center=True)
        else:
            draw_text(state["message"], MEDIUM, YELLOW, WIDTH // 2, 330, center=True)
        draw_text("3 BALIK YAKALAYAN KAZANIR", SMALL, MUTED, 420, 600)

    elif current_game == 4:
        for index, player in enumerate(players):
            y = 205 + index * (330 // max(1, player_count - 1)) if player_count > 1 else 370
            pygame.draw.rect(screen, (82, 76, 61), (260, y, 650, 46))
            for start, end in ((0.18, 0.34), (0.68, 0.84)):
                pygame.draw.rect(screen, (133, 92, 61),
                                 (275 + int(start * 590), y + 3,
                                  int((end - start) * 590), 39))
            for stripe_x in range(280, 900, 80):
                pygame.draw.rect(screen, (220, 194, 132), (stripe_x, y + 20, 34, 5))
            progress = min(1.0, (player["progress"] % 1.0))
            car_x = 275 + int(progress * 590)
            pygame.draw.rect(screen, SNAKE_COLORS[index], (car_x, y + 5, 36, 25))
            pygame.draw.rect(screen, (17, 22, 39), (car_x + 7, y, 18, 10))
            draw_text("P%d  TUR %d/3" % (index + 1, min(3, int(player["progress"]) + 1)),
                      SMALL, WHITE, 278, y - 23)
        draw_text("VIRAJDA TUSUNA BAS: HIZ KAZAN", SMALL, MUTED, 395, 600)

    elif current_game == 5:
        ring = pygame.Rect(284, 193, 612, 350)
        pygame.draw.rect(screen, (37, 90, 79), ring)
        pygame.draw.rect(screen, (232, 211, 148), ring, 14)
        pygame.draw.rect(screen, (17, 50, 52), ring.inflate(-55, -55), 4)
        for index, player in enumerate(players):
            if player["alive"]:
                draw_pixel_avatar(int(player["sx"]), int(player["sy"]) - 28,
                                  SNAKE_COLORS[index])
                pygame.draw.rect(screen, SNAKE_COLORS[index],
                                 (int(player["sx"]) - 16, int(player["sy"]) + 22, 32, 14))
        draw_text("RAKIBE YAKLAS VE TUSUNA BASARAK IT", SMALL, WHITE,
                  WIDTH // 2, 600, center=True)

    elif current_game == 6:
        for index, player in enumerate(players):
            row_y = 183 + index * (370 // player_count)
            pygame.draw.rect(screen, (54, 64, 91), (244, row_y, 700, 92))
            for divider in (470, 700):
                pygame.draw.rect(screen, (119, 132, 160), (divider, row_y, 5, 92))
            lane_x = 360 + player["lane"] * 230
            pygame.draw.rect(screen, SNAKE_COLORS[index], (lane_x, row_y + 53, 40, 25))
            pygame.draw.rect(screen, (18, 23, 42), (lane_x + 7, row_y + 48, 24, 10))
            draw_text("P%d" % (index + 1), SMALL, WHITE, 255, row_y + 7)
            for obstacle in state["obstacles"]:
                gap = obstacle[1] - player["progress"]
                if -2 <= gap <= 24:
                    obs_x = 370 + obstacle[0] * 230
                    obs_y = row_y + 8 + int((1 - max(0, gap) / 24) * 35)
                    pygame.draw.rect(screen, (240, 124, 84), (obs_x, obs_y, 28, 28))
            draw_text("FINIS", SMALL, YELLOW, 875, row_y + 8)
        draw_text("TUS: SERIT DEGISTIR", SMALL, MUTED, 452, 600)

    elif current_game == 7:
        for index, player in enumerate(players):
            y = 205 + index * (330 // max(1, player_count - 1)) if player_count > 1 else 370
            pygame.draw.rect(screen, (54, 66, 101), (260, y, 650, 52))
            for stripe_x in range(280, 900, 80):
                pygame.draw.rect(screen, (130, 146, 182), (stripe_x, y + 22, 36, 5))
            pygame.draw.rect(screen, (255, 226, 123), (875, y - 7, 12, 66))
            board_x = 270 + int(min(1.0, player["progress"] / 100.0) * 580)
            draw_pixel_avatar(board_x, y - 20, SNAKE_COLORS[index])
            draw_text("P%d  %d%%" % (index + 1, int(min(100, player["progress"]))),
                      SMALL, WHITE, 270, y - 23)
        draw_text("KAYKAYI HIZLANDIRMAK ICIN HIZLI BAS", SMALL, MUTED, 390, 600)

    elif current_game == 8:
        pygame.draw.rect(screen, (41, 72, 67), (232, 180, 716, 350))
        # Pixel slingshot and flying bread crumbs.
        pygame.draw.rect(screen, (127, 78, 51), (380, 395, 12, 95))
        pygame.draw.rect(screen, (127, 78, 51), (365, 390, 12, 40))
        pygame.draw.rect(screen, (127, 78, 51), (395, 390, 12, 40))
        pygame.draw.rect(screen, (213, 224, 193), (372, 382, 29, 6))
        bird_color = (255, 210, 86) if state["phase"] == "go" else (181, 191, 202)
        pygame.draw.rect(screen, bird_color, (700, 310, 90, 48))
        pygame.draw.rect(screen, bird_color, (760, 285, 48, 38))
        pygame.draw.rect(screen, (240, 150, 65), (800, 300, 26, 12))
        pygame.draw.rect(screen, (15, 21, 41), (790, 295, 6, 6))
        for crumb in state["bread"]:
            px = 405 + crumb[1] * 430
            py = 387 - crumb[1] * 85 - math.sin(crumb[1] * math.pi) * 10
            pygame.draw.rect(screen, SNAKE_COLORS[crumb[0]], (int(px), int(py), 12, 12))
        if state["phase"] == "go":
            draw_text("AGIZ ACILDI! ATIS YAP", MEDIUM, YELLOW, 590, 240, center=True)
        else:
            draw_text("GUVERCINI BESLE", MEDIUM, WHITE, 590, 240, center=True)
        for index, player in enumerate(players):
            draw_text("P%d  %d/3" % (index + 1, player["score"]), SMALL,
                      SNAKE_COLORS[index], 280 + index * 155, 488)

    elif current_game == 9:
        court = pygame.Rect(246, 180, 688, 360)
        pygame.draw.rect(screen, (24, 90, 111), court)
        pygame.draw.rect(screen, (116, 185, 188), court, 4)
        pygame.draw.rect(screen, (116, 185, 188), (590, 180, 4, 360))
        x, y = state["ball"]
        pygame.draw.rect(screen, (240, 238, 194), (int(x) - 10, int(y) - 10, 20, 20))
        side_map = tennis_sides()
        for index, side in enumerate(side_map):
            color = SNAKE_COLORS[index]
            if side == "left":
                paddle = pygame.Rect(255, 320, 18, 90)
            elif side == "right":
                paddle = pygame.Rect(907, 320, 18, 90)
            elif side == "top":
                paddle = pygame.Rect(545, 187, 90, 18)
            else:
                paddle = pygame.Rect(545, 515, 90, 18)
            pygame.draw.rect(screen, color, paddle)
            label_pos = {"left": (302, 365), "right": (876, 365),
                         "top": (590, 228), "bottom": (590, 492)}[side]
            draw_text("P%d:%d" % (index + 1, players[index]["score"]), SMALL,
                      WHITE, *label_pos, center=True)
        draw_text("TOP SANA YAKLASINCA TUSUNA BAS", SMALL, WHITE, 420, 600)

    elif current_game == 10:
        for index, player in enumerate(players):
            lane_x = 294 + index * (590 // max(1, player_count - 1)) if player_count > 1 else 590
            pygame.draw.rect(screen, (46, 106, 70), (lane_x - 70, 190, 140, 345))
            for stripe_y in range(210, 530, 48):
                pygame.draw.rect(screen, (74, 139, 89), (lane_x - 68, stripe_y, 136, 3))
            ball_y = int(state["ball_y"][index])
            pygame.draw.rect(screen, (247, 242, 217), (lane_x - 14, ball_y, 28, 28))
            pygame.draw.rect(screen, (35, 51, 58), (lane_x - 4, ball_y + 8, 8, 8))
            draw_text("P%d  %d" % (index + 1, player["score"]), SMALL,
                      SNAKE_COLORS[index], lane_x, 555, center=True)
        keeper_lane = int(state["keeper"] * len(players))
        keeper_x = 294 + keeper_lane * (590 // max(1, player_count - 1)) if player_count > 1 else 590
        pygame.draw.rect(screen, (249, 213, 91), (keeper_x - 34, 188, 68, 22))
        draw_text("TUSUNU TOP CEZA ALANINDAYKEN BAS", SMALL, MUTED, 390, 600)

    draw_arena_theme(board)
    if state["message"] and state["time"] < state["message_until"]:
        draw_text(state["message"], FONT, YELLOW, WIDTH // 2, 625, center=True)

    if state["over"]:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 22, 195))
        screen.blit(overlay, (0, 0))
        draw_win_particles()
        winner = state["winner"]
        if winner is None:
            result = "BERABERE!"
            result_color = WHITE
        else:
            result = settings.name(winner) + " KAZANDI!"
            result_color = SNAKE_COLORS[winner]
        draw_text(result, BIG, result_color, WIDTH // 2, 300, center=True)
        draw_result_caption()
        draw_button(REPLAY_RECT, result_label(), (57, 112, 139), mouse_pos, SMALL)
        draw_button(RESULT_MENU_RECT, "MENU", (61, 70, 116), mouse_pos, SMALL)


def draw_arena_theme(rect):
    theme = settings.data["theme"]
    if not theme:
        return
    colors = ((0, 0, 0), (91, 180, 235), (80, 170, 105), (235, 138, 88))
    tint = pygame.Surface(rect.size, pygame.SRCALPHA)
    tint.fill((*colors[theme], 15))
    screen.blit(tint, rect.topleft)
    accent = colors[theme]
    for x, y in ((rect.left + 5, rect.top + 5), (rect.right - 17, rect.top + 5),
                 (rect.left + 5, rect.bottom - 17), (rect.right - 17, rect.bottom - 17)):
        pygame.draw.rect(screen, accent, (x, y, 12, 4))
        pygame.draw.rect(screen, accent, (x, y, 4, 12))


def draw_win_particles():
    tick = pygame.time.get_ticks() / 1000.0
    for i in range(45):
        x = (i * 137 + 41) % WIDTH
        y = int((i * 83 + tick * (35 + i % 5 * 9)) % HEIGHT)
        pygame.draw.rect(screen, SNAKE_COLORS[i % 4], (x, y, 5 + i % 3 * 2, 5 + i % 3 * 2))


def draw_result_caption():
    if tournament_state:
        label = "Turnuva %d/%d  |  R / SPACE: sonraki" % (
            tournament_state["round"] + 1, len(tournament_state["games"]))
    else:
        label = "Yeniden oyna: R / SPACE   |   Menu: ESC"
    draw_text(label, FONT, WHITE, WIDTH // 2, 364, center=True)


def draw_extra(mouse_pos):
    ui = {"text": draw_text, "button": draw_button, "avatar": draw_pixel_avatar,
          "small": SMALL, "medium": MEDIUM, "big": BIG}
    extra_round.draw(screen, ui, settings, PLAYER_KEYS, GAME_ACTION_KEYS, mouse_pos)
    draw_arena_theme(pygame.Rect(216, 158, 748, 418))
    if extra_round.over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 22, 195))
        screen.blit(overlay, (0, 0))
        draw_win_particles()
        winner = extra_round.winner
        label = "BERABERE!" if winner is None else settings.name(winner) + " KAZANDI!"
        draw_text(label, BIG, WHITE if winner is None else SNAKE_COLORS[winner],
                  WIDTH // 2, 300, center=True)
        draw_result_caption()
        draw_button(REPLAY_RECT, result_label(), (57, 112, 139), mouse_pos, SMALL)
        draw_button(RESULT_MENU_RECT, "MENU", (61, 70, 116), mouse_pos, SMALL)


def score_signature():
    if page == "snake":
        return tuple(len(s["body"]) for s in snakes)
    if page == "arcade":
        return tuple(p["score"] for p in arcade_state["players"])
    if page == "extra":
        return tuple(p["score"] for p in extra_round.players)
    return ()


def main():
    global page, player_count, selected_game, notice_until, round_delay
    last_page = None
    transition = 0.0

    running = True
    while running:
        delta = clock.tick(FPS) / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if page in FEATURE_PAGES and feature_keydown(event):
                    continue
                if event.key == pygame.K_F11:
                    toggle_fullscreen()
                elif event.key == pygame.K_ESCAPE:
                    if page in ("snake", "arcade", "extra"):
                        leave_game()
                    elif page in FEATURE_PAGES:
                        handle_feature_command(("back",))
                    elif page == "games":
                        page = "home"
                    elif page == "detail":
                        page = "games"
                    else:
                        running = False
                elif page == "arcade":
                    if arcade_state["over"] and event.key in (pygame.K_r, pygame.K_SPACE):
                        continue_round()
                    elif round_delay <= 0:
                        if current_game in (1, 5):
                            if any(event.key == keys[direction]
                                   for keys in PLAYER_KEYS[:player_count]
                                   for direction in ("up", "down", "left", "right")):
                                movement_pulses[event.key] = 0.075
                        handle_arcade_keydown(event.key)
                elif page == "snake":
                    if snake_over and event.key in (pygame.K_r, pygame.K_SPACE):
                        continue_round()
                    elif not snake_over:
                        queue_snake_direction(event.key)
                elif page == "extra":
                    if extra_round.over and event.key in (pygame.K_r, pygame.K_SPACE):
                        continue_round()
                    elif round_delay <= 0:
                        if current_game in (11, 12, 14, 17):
                            if any(event.key == keys[d] for keys in PLAYER_KEYS[:player_count]
                                   for d in DIRECTIONS):
                                movement_pulses[event.key] = 0.075
                        extra_round.keydown(event.key, PLAYER_KEYS, GAME_ACTION_KEYS)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if audio:
                    audio.play("click")
                if page in ("snake", "arcade", "extra"):
                    is_over = (snake_over if page == "snake" else arcade_state["over"]
                               if page == "arcade" else extra_round.over)
                    if is_over and REPLAY_RECT.collidepoint(event.pos):
                        continue_round()
                    elif GAME_MENU_RECT.collidepoint(event.pos) or (
                            is_over and RESULT_MENU_RECT.collidepoint(event.pos)):
                        leave_game()
                elif page == "home":
                    play_rect = pygame.Rect(WIDTH // 2 - 155, 421, 310, 70)
                    if play_rect.collidepoint(event.pos):
                        page = "games"

                elif page == "games":
                    handle_games_click(event.pos)
                elif page in FEATURE_PAGES:
                    for rect, _, command in feature_menu.buttons(
                            page, settings, MINI_GAMES, PLAYER_KEYS, GAME_ACTION_KEYS,
                            tournament_state):
                        if rect.collidepoint(event.pos):
                            handle_feature_command(command)
                            break

                elif page == "detail":
                    back_rect = pygame.Rect(1000, 43, 120, 44)
                    add_rect = pygame.Rect(WIDTH // 2 - 143, 603, 286, 54)
                    if back_rect.collidepoint(event.pos):
                        page = "games"
                    elif add_rect.collidepoint(event.pos):
                        notice_until = pygame.time.get_ticks() + 2100

        scores_before = score_signature()
        screen.blit(BACKGROUND, (0, 0))
        if page == "snake":
            if round_delay <= 0:
                update_snake_round(delta)
            draw_snake_game(mouse_pos)
        elif page == "arcade":
            if round_delay <= 0:
                update_arcade(delta)
            draw_arcade(mouse_pos)
        elif page == "extra":
            if round_delay <= 0:
                extra_round.update(delta, PLAYER_KEYS, movement_keys())
                decay_movement_pulses(delta)
            draw_extra(mouse_pos)
        else:
            draw_particles(delta)

        if page == "home":
            draw_home(mouse_pos)
        elif page == "games":
            draw_game_selection(mouse_pos)
        elif page == "detail":
            draw_game_detail(mouse_pos)
        elif page in FEATURE_PAGES:
            ui = {"text": draw_text, "button": draw_button, "small": SMALL,
                  "medium": MEDIUM, "big": BIG}
            feature_menu.draw(page, screen, ui, settings, MINI_GAMES, PLAYER_KEYS,
                              GAME_ACTION_KEYS, tournament_state, mouse_pos)

        scores_after = score_signature()
        if audio and scores_before and any(a > b for a, b in zip(scores_after, scores_before)):
            audio.play("point")
        record_finished_round()
        if page in ("snake", "arcade", "extra") and round_delay > 0:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((5, 8, 22, 140))
            screen.blit(overlay, (0, 0))
            draw_text("HAZIR %d" % math.ceil(round_delay), BIG, YELLOW,
                      WIDTH // 2, 310, center=True)
            round_delay = max(0.0, round_delay - delta)
        if page != last_page:
            last_page, transition = page, 0.16
        if transition > 0:
            fade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fade.fill((12, 18, 42, int(90 * transition / 0.16)))
            screen.blit(fade, (0, 0))
            transition = max(0.0, transition - delta)
        show_message()
        pygame.display.flip()

    pygame.quit()
    sys.exit()


apply_runtime_settings()

if __name__ == "__main__":
    main()
