"""Headless tests for the GUI model and engine client."""

import os
from pathlib import Path
import unittest

from gui.engine_client import EngineClient, Move, find_engine
from gui.game_model import GameModel


class ModelTests(unittest.TestCase):
    def test_bounds_and_duplicate(self):
        model = GameModel(2, 3)
        move = Move("H", 2, 2)
        self.assertTrue(model.legal(move))
        self.assertFalse(model.legal(Move("V", 2, 0)))
        self.assertFalse(model.legal(Move("X", 0, 0)))
        model.record(move, 1)
        self.assertFalse(model.legal(move))
        with self.assertRaises(ValueError):
            model.record(move, 2)

    def test_double_capture(self):
        model = GameModel(1, 2)
        for move in (Move("H", 0, 0), Move("H", 1, 0), Move("V", 0, 0),
                     Move("H", 0, 1), Move("H", 1, 1), Move("V", 0, 2)):
            model.record(move, 1)
        model.record(Move("V", 0, 1), 2)
        self.assertEqual(model.owners, {(0, 0): 2, (0, 1): 2})


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            executable = find_engine()
        except FileNotFoundError:
            raise unittest.SkipTest("Build the C++ engine or set DOTS_ENGINE.")
        cls.client = EngineClient(executable)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()

    def test_full_games(self):
        for size in (2, 3, 4):
            state = self.client.new_game(size, size)
            model = GameModel(size, size)
            while not state.gameover:
                move = self.client.best_move()
                self.assertTrue(model.legal(move))
                model.record(move, state.turn)
                state = self.client.play(move)
                self.assertEqual(sum(p == 1 for p in model.owners.values()), state.score1)
                self.assertEqual(sum(p == 2 for p in model.owners.values()), state.score2)
            self.assertEqual(state.score1 + state.score2, size * size)

    def test_illegal_move_leaves_state_unchanged(self):
        state = self.client.new_game(2, 2)
        with self.assertRaises(ValueError):
            self.client.play(Move("H", 99, 0))
        self.assertEqual(self.client.state(), state)


if __name__ == "__main__":
    unittest.main()
