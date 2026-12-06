import random
import time

class AI:
    def __init__(self, board):
        self.board = board

    def computer_easy(self):
        return random.choice(self.board.legal_moves())

    def evaluate(self):
        flat_board = [cell for row in self.board.grid for cell in row]
        score = 0
        # Find the lowest slot in the column (where the piece would land)
        playable_slots = set()
        for col in range(7):
            for row in range(5, -1, -1):
                if flat_board[row * 7 + col] == "*":
                    playable_slots.add(row * 7 + col)
                    break

        # Reward controlling the center column
        for row in range(6):
            if flat_board[row * 7 + 3] == "O":
                score += 4
            elif flat_board[row * 7 + 3] == "X":
                score -= 4

        ai_threats = set()
        player_threats = set()
        ai_setup_slots = {}
        player_setup_slots = {}

        for idx1, idx2, idx3, idx4 in self.board.windows:
            cell1, cell2, cell3, cell4 = (
                flat_board[idx1],
                flat_board[idx2],
                flat_board[idx3],
                flat_board[idx4],
            )
            ai_count = (cell1 == "O") + (cell2 == "O") + (cell3 == "O") + (cell4 == "O")
            player_count = (cell1 == "X") + (cell2 == "X") + (cell3 == "X") + (cell4 == "X")

            if ai_count and not player_count:
                if ai_count == 3:
                    empty_slot = (
                        idx1 if cell1 == "*" else (idx2 if cell2 == "*" else (idx3 if cell3 == "*" else idx4))
                    )
                    row = empty_slot // 7
                    score += 15 + (7 if row % 2 == 0 else 0) + (12 if empty_slot in playable_slots else 0)
                    ai_threats.add(empty_slot)
                elif ai_count == 2:
                    score += 3 + (4 if cell1 == "*" and cell4 == "*" else 0)
                    for slot_idx, cell_val in ((idx1, cell1), (idx2, cell2), (idx3, cell3), (idx4, cell4)):
                        if cell_val == "*":
                            ai_setup_slots[slot_idx] = ai_setup_slots.get(slot_idx, 0) + 1

            elif player_count and not ai_count:
                if player_count == 3:
                    empty_slot = (
                        idx1 if cell1 == "*" else (idx2 if cell2 == "*" else (idx3 if cell3 == "*" else idx4))
                    )
                    row = empty_slot // 7
                    score -= 17 + (7 if row % 2 == 1 else 0) + (14 if empty_slot in playable_slots else 0)
                    player_threats.add(empty_slot)
                elif player_count == 2:
                    score -= 3 + (4 if cell1 == "*" and cell4 == "*" else 0)
                    for slot_idx, cell_val in ((idx1, cell1), (idx2, cell2), (idx3, cell3), (idx4, cell4)):
                        if cell_val == "*":
                            player_setup_slots[slot_idx] = player_setup_slots.get(slot_idx, 0) + 1

        ai_immediate_threats = len(ai_threats & playable_slots)
        player_immediate_threats = len(player_threats & playable_slots)

        if ai_immediate_threats >= 2:
            score += 120 * (ai_immediate_threats - 1)
        elif ai_immediate_threats == 1 and len(ai_threats) >= 2:
            score += 45
        elif len(ai_threats) >= 2:
            score += 24 * (len(ai_threats) - 1)

        if player_immediate_threats >= 2:
            score -= 130 * (player_immediate_threats - 1)
        elif player_immediate_threats == 1 and len(player_threats) >= 2:
            score -= 50
        elif len(player_threats) >= 2:
            score -= 26 * (len(player_threats) - 1)

        # check vertical threat possibilites
        for slot_idx in ai_threats:
            if slot_idx >= 7 and (slot_idx - 7) in ai_threats:
                score += 85 if slot_idx in playable_slots else 50
            if slot_idx <= 34 and (slot_idx + 7) in ai_setup_slots:
                score += 25
            for opp_slot_idx in player_threats:
                if slot_idx % 7 == opp_slot_idx % 7 and slot_idx > opp_slot_idx:
                    score += 28

        for slot_idx in player_threats:
            if slot_idx >= 7 and (slot_idx - 7) in player_threats:
                score -= 95 if slot_idx in playable_slots else 55
            if slot_idx <= 34 and (slot_idx + 7) in player_setup_slots:
                score -= 25
            for ai_slot_idx in ai_threats:
                if slot_idx % 7 == ai_slot_idx % 7 and slot_idx > ai_slot_idx:
                    score -= 28

        # Reward overlapping two-in-a-row setups
        for slot_idx, overlap_count in ai_setup_slots.items():
            if overlap_count >= 2:
                score += (20 if slot_idx in playable_slots else 12) * (overlap_count - 1)

        for slot_idx, overlap_count in player_setup_slots.items():
            if overlap_count >= 2:
                score -= (22 if slot_idx in playable_slots else 13) * (overlap_count - 1)

        return score

    def minimax(self, depth, alpha, beta, is_maximizing, seen_boards, deadline):
        board_key = (tuple(tuple(row) for row in self.board.grid), is_maximizing)
        if board_key in seen_boards:
            cached_depth, cached_score, bound_type, cached_best_col = seen_boards[board_key]
            if cached_depth >= depth:
                if bound_type == 0:
                    return cached_score, cached_best_col
                elif bound_type == -1 and cached_score <= alpha:
                    return cached_score, cached_best_col
                elif bound_type == 1 and cached_score >= beta:
                    return cached_score, cached_best_col
        else:
            cached_best_col = None

        col_order = [3, 2, 4, 1, 5, 0, 6]
        if cached_best_col is not None and cached_best_col in col_order:
            col_order.remove(cached_best_col)
            col_order.insert(0, cached_best_col)

        open_cols = [col for col in col_order if self.board.grid[0][col] == "*"]
        if not open_cols:
            return 0, None
        if depth == 0 or time.time() > deadline:
            return self.evaluate(), open_cols[0]

        candidate_moves = []
        current_piece = "O" if is_maximizing else "X"
        for col in open_cols:
            for row in range(5, -1, -1):
                if self.board.grid[row][col] == "*":
                    self.board.grid[row][col] = current_piece
                    if self.board.is_win(row, col):
                        self.board.grid[row][col] = "*"
                        return (100000 + depth if is_maximizing else -100000 - depth), col
                    self.board.grid[row][col] = "*"
                    candidate_moves.append((row, col))
                    break

        initial_alpha = alpha
        best_col = candidate_moves[0][1]

        if is_maximizing:
            best_score = -10**9
            for row, col in candidate_moves:
                self.board.grid[row][col] = "O"
                move_score, _ = self.minimax(depth - 1, alpha, beta, False, seen_boards, deadline)
                self.board.grid[row][col] = "*"
                if move_score > best_score:
                    best_score = move_score
                    best_col = col
                if best_score > alpha:
                    alpha = best_score
                if alpha >= beta:
                    break
        else:
            best_score = 10**9
            for row, col in candidate_moves:
                self.board.grid[row][col] = "X"
                move_score, _ = self.minimax(depth - 1, alpha, beta, True, seen_boards, deadline)
                self.board.grid[row][col] = "*"
                if move_score < best_score:
                    best_score = move_score
                    best_col = col
                if best_score < beta:
                    beta = best_score
                if alpha >= beta:
                    break

        if time.time() <= deadline:
            bound_type = 0 if initial_alpha < best_score < beta else (-1 if best_score <= initial_alpha else 1)
            seen_boards[board_key] = (depth, best_score, bound_type, best_col)

        return best_score, best_col

    def computer_move(self, piece="O"):
        opponent_piece = "X" if piece == "O" else "O"
        winning_col = self.board.winning_move(piece)
        if winning_col is not None:
            return winning_col
        blocking_col = self.board.winning_move(opponent_piece)
        if blocking_col is not None:
            return blocking_col

        seen_boards = {}
        deadline = time.time() + 0.4
        empty_slots = sum(row.count("*") for row in self.board.grid)
        best_col = [col for col in (3, 2, 4, 1, 5, 0, 6) if not self.board.is_full(col)][0]
        is_maximizing = piece == "O"

        for depth in range(2, empty_slots + 1):
            score, col = self.minimax(depth, -10**9, 10**9, is_maximizing, seen_boards, deadline)
            if time.time() > deadline and depth > 4:
                break
            if col is not None:
                best_col = col
            if abs(score) >= 100000:
                break
        return best_col + 1