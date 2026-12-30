"""Yeni oyunlar, menüler ve kayıt için ekran dışı testler."""
import copy
import math
from collections import deque
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_playthrough import game, pygame, NoKeys, FixedClock, click, keydown
from party_features import PartySettings, VECTORS, DIRECTIONS, PartyAudio


def maze_step(round_, player):
    start = (player["mx"], player["my"])
    queue = deque([(start, None)])
    seen = {start}
    while queue:
        (x, y), first = queue.popleft()
        if (x, y) == (13, 9):
            return first
        for direction, (dx, dy) in enumerate(VECTORS):
            nx, ny = x + dx, y + dy
            if (0 <= nx < 15 and 0 <= ny < 11 and not round_.maze[ny][nx]
                    and (nx, ny) not in seen):
                seen.add((nx, ny))
                queue.append(((nx, ny), direction if first is None else first))
    return None


class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.saved = copy.deepcopy(game.settings.data)
        self.path = game.settings.path
        game.settings.path = self.path.with_name("feature_test_save.json")
        game.favorites_only = False
        game.menu_page = 0
        game.tournament_state_clear()

    def tearDown(self):
        game.settings.data = self.saved
        game.settings.path = self.path
        game.apply_runtime_settings()
        game.favorites_only = False
        game.menu_page = 0
        game.tournament_state_clear()

    def test_new_games_playthrough_all_player_counts(self):
        game.page = "home"
        cases = [(count, index) for count in (2, 3, 4) for index in range(11, 18)]
        case = 0
        stage = "home"
        frames = 0
        keys = NoKeys()
        completed = []

        def events():
            nonlocal case, stage, frames
            if stage == "home":
                stage = "select"
                return [click((590, 450))]
            if stage == "select":
                self.assertEqual(game.page, "games")
                stage = "card"
                count, _ = cases[case]
                return [click((219 + (count - 2) * 74, 145))]
            if stage == "card":
                count, index = cases[case]
                if index not in game.visible_game_indices():
                    return [click(game.TOOLBAR["next"].center)]
                pos = game.visible_game_indices().index(index)
                stage, frames = "play", 0
                return [click(game.game_card_rect(pos).center)]
            if stage == "returned":
                self.assertEqual(game.page, "games")
                case += 1
                if case == len(cases):
                    return [pygame.event.Event(pygame.QUIT)]
                stage = "select"
                return []
            count, index = cases[case]
            self.assertEqual(game.page, "extra")
            self.assertEqual(game.current_game, index)
            r = game.extra_round
            keys.held.clear()
            if game.round_delay > 0:
                return []
            if r.over:
                completed.append((count, index))
                stage = "returned"
                return [click(game.GAME_MENU_RECT.center)]
            self.assertLess(frames, 1600, (count, index, "tur did not finish"))
            frames += 1
            inputs = []
            p = r.players[0]
            if index in (11, 17):
                # Other players head outward; P1 stays near the center.
                for i, other in enumerate(r.players[1:], 1):
                    dx, dy = other["x"] - 590, other["y"] - 365
                    direction = ("right" if dx > 0 else "left") if abs(dx) >= abs(dy) else (
                        "down" if dy > 0 else "up")
                    keys.held.add(game.PLAYER_KEYS[i][direction])
            elif index == 12:
                tx, ty = r.target_pos()
                dx, dy = tx - p["x"], ty - p["y"]
                if abs(dx) >= abs(dy):
                    keys.held.add(game.PLAYER_KEYS[0]["right" if dx > 0 else "left"])
                else:
                    keys.held.add(game.PLAYER_KEYS[0]["down" if dy > 0 else "up"])
            elif index == 13:
                if p["jump"] == 0 and any(48 <= obstacle - p["progress"] <= 60
                                          for obstacle in range(260, 1200, 180)):
                    inputs.append(keydown(game.GAME_ACTION_KEYS[index][0]))
            elif index == 14:
                if p["carrying"]:
                    keys.held.add(game.PLAYER_KEYS[0]["right"])
                elif abs(p["x"] - p["ball_x"]) < 30:
                    inputs.append(keydown(game.GAME_ACTION_KEYS[index][0]))
                else:
                    keys.held.add(game.PLAYER_KEYS[0]["right" if p["x"] < p["ball_x"] else "left"])
            elif index == 15 and p["move_wait"] <= 0:
                direction = maze_step(r, p)
                if direction is not None:
                    inputs.append(keydown(game.PLAYER_KEYS[0][DIRECTIONS[direction]]))
            elif index == 16 and r.memory_phase == "input" and p["memory"] < len(r.sequence):
                direction = DIRECTIONS[r.sequence[p["memory"]]]
                inputs.append(keydown(game.PLAYER_KEYS[0][direction]))
            return inputs

        with patch.object(game, "clock", FixedClock()), \
             patch.object(pygame.event, "get", events), \
             patch.object(pygame.key, "get_pressed", return_value=keys), \
             patch.object(pygame.display, "flip"), patch.object(pygame, "quit"):
            with self.assertRaises(SystemExit):
                game.main()
        self.assertEqual(completed, cases)

    def test_profiles_bindings_favorites_and_order_persist(self):
        game.feature_menu.player = 0
        game.handle_feature_command(("name",))
        game.feature_keydown(SimpleNamespace(key=pygame.K_BACKSPACE, unicode=""))
        game.feature_keydown(SimpleNamespace(key=pygame.K_BACKSPACE, unicode=""))
        game.feature_keydown(SimpleNamespace(key=pygame.K_a, unicode="a"))
        game.handle_feature_command(("name_save",))
        game.handle_feature_command(("color",))
        game.handle_feature_command(("costume",))
        self.assertFalse(game.bind_key("up", pygame.K_LEFT))
        self.assertTrue(game.bind_key("up", pygame.K_y))
        game.settings.toggle_favorite(12)
        game.handle_feature_command(("order_move", 12, -1))
        loaded = PartySettings(game.settings.path)
        self.assertEqual(loaded.name(0), "A")
        self.assertEqual(loaded.costume(0), 1)
        self.assertEqual(loaded.data["directions"]["0"]["up"], pygame.K_y)
        self.assertIn(12, loaded.data["favorites"])
        self.assertEqual(loaded.data["order"].index(12), 11)
        game.favorites_only = True
        self.assertEqual(game.available_game_indices(), [12])

    def test_tournament_records_each_round_and_finishes(self):
        game.player_count = 3
        game.start_tournament(5)
        self.assertEqual(len(set(game.tournament_state["games"])), 5)
        for _ in range(5):
            if game.page == "snake":
                game.snake_over, game.snake_winner = True, 1
            elif game.page == "extra":
                game.extra_round.finish(1)
            else:
                game.finish_arcade(1)
            game.record_finished_round()
            game.record_finished_round()
            game.continue_round()
        self.assertEqual(game.page, "tournament_end")
        self.assertEqual(game.tournament_state["scores"], [0, 5, 0])
        game.handle_feature_command(("back",))
        self.assertEqual(game.page, "games")
        self.assertIsNone(game.tournament_state)

    def test_theme_audio_and_fullscreen_controls(self):
        before = game.settings.data["theme"]
        game.handle_feature_command(("theme",))
        self.assertNotEqual(game.settings.data["theme"], before)
        game.handle_feature_command(("volume", 10))
        game.handle_feature_command(("setting", "sound"))
        with patch.object(pygame.display, "set_mode", return_value=game.screen) as set_mode:
            game.toggle_fullscreen()
            self.assertTrue(game.fullscreen)
            game.toggle_fullscreen()
            self.assertFalse(game.fullscreen)
            self.assertEqual(set_mode.call_count, 2)
        audio = PartyAudio(game.settings)
        audio.sync()
        audio.play("click")


if __name__ == "__main__":
    unittest.main()
