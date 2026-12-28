import unittest

import ChessAI
import ChessEngine


def perft(game_state, depth):
    """Count legal move-tree leaf positions; used as a move-generation check."""
    if depth == 0:
        return 1

    total = 0
    for move in game_state.getValidMoves():
        game_state.makeMove(move)
        total += perft(game_state, depth - 1)
        game_state.undoMove()
    return total


class ChessEngineTests(unittest.TestCase):
    def test_starting_position_perft(self):
        game_state = ChessEngine.GameState()
        self.assertEqual(perft(game_state, 1), 20)
        self.assertEqual(perft(game_state, 2), 400)
        self.assertEqual(perft(game_state, 3), 8902)

    def test_search_does_not_leave_moves_applied(self):
        search_functions = (
            ChessAI.bestMinMaxMove,
            ChessAI.bestnegaMaxMove,
            ChessAI.bestnegaMaxAlphaBetaFixedDepthMove,
        )

        for search_function in search_functions:
            with self.subTest(search=search_function.__name__):
                game_state = ChessEngine.GameState()
                original_board = [row[:] for row in game_state.board]
                original_turn = game_state.WhiteToMove
                original_move_count = len(game_state.moveLog)
                legal_moves = game_state.getValidMoves()

                selected_move = search_function(game_state, legal_moves, 2)

                self.assertIsNotNone(selected_move)
                self.assertEqual(game_state.board, original_board)
                self.assertEqual(game_state.WhiteToMove, original_turn)
                self.assertEqual(len(game_state.moveLog), original_move_count)
                self.assertGreater(ChessAI.nodes, 0)

    def test_initial_position_has_twenty_legal_moves(self):
        game_state = ChessEngine.GameState()
        self.assertEqual(len(game_state.getValidMoves()), 20)

    def test_alpha_beta_visits_fewer_nodes_than_full_width_search(self):
        game_state = ChessEngine.GameState()
        minimax_move = ChessAI.bestMinMaxMove(
            game_state, game_state.getValidMoves(), 3
        )
        minimax_nodes = ChessAI.nodes

        game_state = ChessEngine.GameState()
        negamax_move = ChessAI.bestnegaMaxMove(
            game_state, game_state.getValidMoves(), 3
        )
        negamax_nodes = ChessAI.nodes

        game_state = ChessEngine.GameState()
        alpha_beta_move = ChessAI.bestnegaMaxAlphaBetaFixedDepthMove(
            game_state, game_state.getValidMoves(), 3
        )
        alpha_beta_nodes = ChessAI.nodes

        self.assertEqual(minimax_nodes, negamax_nodes)
        self.assertLess(alpha_beta_nodes, minimax_nodes)
        self.assertEqual(minimax_move.getChessNotation(), negamax_move.getChessNotation())
        self.assertEqual(minimax_move.getChessNotation(), alpha_beta_move.getChessNotation())


if __name__ == "__main__":
    unittest.main()
