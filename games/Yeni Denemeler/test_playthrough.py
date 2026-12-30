"""Oyun döngüsünü sanal klavye ve fare olaylarıyla sınar.

Çalıştırma: python -m unittest -v test_playthrough
Ekran açmadan çizim, giriş ve oyun güncellemelerini çalıştırır.
"""
import importlib.util
import math
import os
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_test_storage = tempfile.TemporaryDirectory()
os.environ["PARTY_SAVE_PATH"] = str(Path(_test_storage.name) / "party_save.json")
os.environ["PARTY_NO_AUDIO"] = "1"

import pygame

spec = importlib.util.spec_from_file_location(
    "party_game", Path(__file__).with_name("Two Three Four Player Games.py"))
game = importlib.util.module_from_spec(spec)
spec.loader.exec_module(game)


class NoKeys:
    def __init__(self):
        self.held = set()

    def __getitem__(self, key):
        return key in self.held


class FixedClock:
    def tick(self, fps):
        return 50


def click(pos):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)


def keydown(key):
    return pygame.event.Event(pygame.KEYDOWN, key=key)


class PlaythroughTests(unittest.TestCase):
    def test_all_modes_through_main_loop(self):
        game.page = "home"
        random.seed(41)
        cases = [(count, index) for count in (2, 3, 4) for index in range(11)]
        results = []
        stage = "home"
        case_number = 0
        frame = 0
        sent = set()
        start = None
        changed = False
        keys = NoKeys()

        def events():
            nonlocal stage, case_number, frame, sent, start, changed
            if stage == "home":
                self.assertEqual(game.page, "home")
                stage = "select"
                return [click((game.WIDTH // 2, 450))]
            if stage == "select":
                self.assertEqual(game.page, "games")
                count, index = cases[case_number]
                stage = "card"
                return [click((219 + (count - 2) * 74, 145))]
            if stage == "card":
                count, index = cases[case_number]
                self.assertEqual(game.player_count, count)
                self.assertIn(index, game.available_game_indices())
                rect = game.game_card_rect(game.available_game_indices().index(index))
                stage = "play"
                frame = 0
                sent = set()
                start = None
                changed = False
                return [click(rect.center)]
            if stage == "returned":
                self.assertEqual(game.page, "games")
                case_number += 1
                if case_number == len(cases):
                    return [pygame.event.Event(pygame.QUIT)]
                stage = "select"
                return []

            count, index = cases[case_number]
            self.assertEqual(game.page, "snake" if index == 0 else "arcade")
            self.assertEqual(game.current_game, index)
            if game.round_delay > 0:
                return []
            if index == 0:
                snapshot = tuple(tuple(s["body"]) for s in game.snakes)
            else:
                snapshot = tuple((p["alive"], p["x"], p["y"], p["progress"], p["lane"],
                                  p["gravity"], p["score"], p["sx"], p["sy"])
                                 for p in game.arcade_state["players"])
                if index == 9:
                    snapshot += (tuple(game.arcade_state["ball"]),)
            if start is None:
                start = snapshot
            elif snapshot != start:
                changed = True

            over = game.snake_over if index == 0 else game.arcade_state["over"]
            if (over and frame > 0) or (index == 1 and frame >= 100):
                self.assertTrue(changed, (count, index, "state did not change"))
                results.append((count, index))
                keys.held.clear()
                stage = "returned"
                return [click(game.GAME_MENU_RECT.center)]
            self.assertLess(frame, 1400, (count, index, "round did not finish"))

            inputs = []
            keys.held.clear()
            if index == 0 and frame == 0:
                for player in range(count):
                    key = game.PLAYER_KEYS[player]["up" if player < 2 else "left"]
                    inputs.append(keydown(key))
            elif index == 1 and frame == 0:
                # Direction input is delivered through the normal event loop.
                for player in range(count):
                    inputs.append(keydown(game.PLAYER_KEYS[player]["right"]))
            elif index == 2:
                player = game.arcade_state["players"][0]
                for lane, x, side in game.arcade_state["obstacles"]:
                    if lane == 0 and 346 < x < 410 and player["gravity"] == side:
                        inputs.append(keydown(game.GAME_ACTION_KEYS[index][0]))
                        break
            elif index == 3 and game.arcade_state["phase"] == "go":
                inputs.extend(keydown(k) for k in game.GAME_ACTION_KEYS[index][:count])
            elif index == 4:
                for player, p in enumerate(game.arcade_state["players"]):
                    corner = int(p["progress"])
                    pos = p["progress"] % 1
                    section = 0 if 0.18 <= pos <= 0.34 else (
                        1 if 0.68 <= pos <= 0.84 else None)
                    if section is not None and (player, corner, section) not in sent:
                        sent.add((player, corner, section))
                        inputs.append(keydown(game.GAME_ACTION_KEYS[index][player]))
            elif index == 5:
                players = game.arcade_state["players"]
                player = players[0]
                rivals = [p for p in players[1:] if p["alive"]]
                if player["alive"] and rivals:
                    rival = min(rivals, key=lambda p: math.hypot(
                        p["sx"] - player["sx"], p["sy"] - player["sy"]))
                    dx, dy = rival["sx"] - player["sx"], rival["sy"] - player["sy"]
                    if math.hypot(dx, dy) <= 60:
                        inputs.append(keydown(game.GAME_ACTION_KEYS[index][0]))
                    elif abs(dx) >= abs(dy):
                        keys.held.add(game.PLAYER_KEYS[0]["right" if dx > 0 else "left"])
                    else:
                        keys.held.add(game.PLAYER_KEYS[0]["down" if dy > 0 else "up"])
            elif index == 6:
                state = game.arcade_state
                player = state["players"][0]
                danger = {lane for lane, pos in state["obstacles"]
                          if 0 <= pos - player["progress"] <= 8}
                if player["lane"] in danger:
                    lane = next((l for l in range(3) if l not in danger), player["lane"])
                    if lane != player["lane"]:
                        direction = "left" if lane < player["lane"] else "right"
                        inputs.append(keydown(game.PLAYER_KEYS[0][direction]))
            elif index == 7 and frame % 2 == 0:
                inputs.extend(keydown(k) for k in game.GAME_ACTION_KEYS[index][:count])
            elif index == 8 and game.arcade_state["phase"] == "go":
                round_id = game.arcade_state["next_round"]
                if round_id not in sent:
                    sent.add(round_id)
                    inputs.append(keydown(game.GAME_ACTION_KEYS[index][0]))
            elif index == 9:
                state = game.arcade_state
                for player, side in enumerate(game.tennis_sides()):
                    if game.tennis_hit_available(side, state["ball"], state["ball_v"]):
                        inputs.append(keydown(game.GAME_ACTION_KEYS[index][player]))
                        break
            elif index == 10:
                state = game.arcade_state
                for player, y in enumerate(state["ball_y"]):
                    if 205 <= y <= 355 and int(state["keeper"] * count) != player:
                        inputs.append(keydown(game.GAME_ACTION_KEYS[index][player]))
            frame += 1
            return inputs

        with patch.object(game, "clock", FixedClock()), \
             patch.object(pygame.event, "get", events), \
             patch.object(pygame.key, "get_pressed", return_value=keys), \
             patch.object(pygame.display, "flip"), patch.object(pygame, "quit"):
            with self.assertRaises(SystemExit):
                game.main()
        self.assertEqual(results, cases)

    def test_snake_cannot_reverse_twice_in_one_step(self):
        game.player_count = 2
        game.start_minigame(0)
        snake = game.snakes[0]
        game.queue_snake_direction(pygame.K_w)
        game.queue_snake_direction(pygame.K_a)
        game.update_snake_round(0.14)
        self.assertEqual(snake["direction"], (0, -1))
        self.assertIsNone(snake["pending_direction"])

    def test_short_movement_at_low_frame_rate(self):
        game.player_count = 2
        game.start_minigame(5)
        player = game.arcade_state["players"][0]
        before = player["sx"]
        game.movement_pulses[pygame.K_d] = 0.075
        with patch.object(pygame.key, "get_pressed", return_value=NoKeys()):
            game.update_arcade(0.1)
        self.assertGreater(player["sx"], before)
        self.assertNotIn(pygame.K_d, game.movement_pulses)

    def test_tennis_serves_reach_an_occupied_paddle(self):
        for count in (2, 3, 4):
            game.player_count = count
            for _ in range(20):
                game.start_minigame(9)
                state = game.arcade_state
                for _ in range(40):
                    game.update_arcade(0.05)
                    if any(game.tennis_hit_available(side, state["ball"], state["ball_v"])
                           for side in game.tennis_sides()):
                        break
                else:
                    self.fail("Servis hiçbir oyuncunun raketine ulaşmadı")

    def test_tennis_miss_restarts_serve(self):
        game.player_count = 2
        game.start_minigame(9)
        state = game.arcade_state
        state["ball"] = [255.0, 365.0]
        state["ball_v"] = [-260.0, 0.0]
        game.update_arcade(0.05)
        self.assertGreater(state["serve_at"], state["time"])
        self.assertEqual(state["ball"], [590.0, 370.0])

    def test_sumo_requires_close_contact(self):
        game.player_count = 2
        game.start_minigame(5)
        target = game.arcade_state["players"][1]
        before = (target["sx"], target["sy"])
        game.arcade_press(0)
        self.assertEqual(before, (target["sx"], target["sy"]))


if __name__ == "__main__":
    unittest.main()
