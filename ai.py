import random
import time

class AI:
    def __init__(self, board):
        self.board = board

    def computer_easy(self):
        return random.choice(self.board.legal_moves())

    def evaluate(self):
        flat = [cell for row in self.board.grid for cell in row]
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

        for a, b, c, d in self.board.windows:
            va, vb, vc, vd = flat[a], flat[b], flat[c], flat[d]
            o_cnt = (va == "O") + (vb == "O") + (vc == "O") + (vd == "O")
            x_cnt = (va == "X") + (vb == "X") + (vc == "X") + (vd == "X")
            if o_cnt and not x_cnt:
                if o_cnt == 3:
                    emp = a if va == "*" else (b if vb == "*" else (c if vc == "*" else d))
                    r = emp // 7
                    score += 15 + (7 if r % 2 == 0 else 0) + (12 if emp in playable_set else 0)
                    o_threats.add(emp)
                elif o_cnt == 2:
                    score += 3 + (4 if va == "*" and vd == "*" else 0)
                    for idx, val in ((a, va), (b, vb), (c, vc), (d, vd)):
                        if val == "*":
                            o_pivots[idx] = o_pivots.get(idx, 0) + 1
            elif x_cnt and not o_cnt:
                if x_cnt == 3:
                    emp = a if va == "*" else (b if vb == "*" else (c if vc == "*" else d))
                    r = emp // 7
                    score -= 17 + (7 if r % 2 == 1 else 0) + (14 if emp in playable_set else 0)
                    x_threats.add(emp)
                elif x_cnt == 2:
                    score -= 3 + (4 if va == "*" and vd == "*" else 0)
                    for idx, val in ((a, va), (b, vb), (c, vc), (d, vd)):
                        if val == "*":
                            x_pivots[idx] = x_pivots.get(idx, 0) + 1

        o_live = len(o_threats & playable_set)
        x_live = len(x_threats & playable_set)
        if o_live >= 2:
            score += 120 * (o_live - 1)
        elif o_live == 1 and len(o_threats) >= 2:
            score += 45
        elif len(o_threats) >= 2:
            score += 24 * (len(o_threats) - 1)

        if x_live >= 2:
            score -= 130 * (x_live - 1)
        elif x_live == 1 and len(x_threats) >= 2:
            score -= 50
        elif len(x_threats) >= 2:
            score -= 26 * (len(x_threats) - 1)

        for idx in o_threats:
            if idx >= 7 and (idx - 7) in o_threats:
                score += 85 if idx in playable_set else 50
            if idx <= 34 and (idx + 7) in o_pivots:
                score += 25
            for x_idx in x_threats:
                if idx % 7 == x_idx % 7 and idx > x_idx:
                    score += 28
        for idx in x_threats:
            if idx >= 7 and (idx - 7) in x_threats:
                score -= 95 if idx in playable_set else 55
            if idx <= 34 and (idx + 7) in x_pivots:
                score -= 25
            for o_idx in o_threats:
                if idx % 7 == o_idx % 7 and idx > o_idx:
                    score -= 28

        for idx, cnt in o_pivots.items():
            if cnt >= 2:
                score += (20 if idx in playable_set else 12) * (cnt - 1)
        for idx, cnt in x_pivots.items():
            if cnt >= 2:
                score -= (22 if idx in playable_set else 13) * (cnt - 1)

        return score

    def minimax(self, depth, alpha, beta, maximizing, tt, deadline):
        state = (tuple(tuple(r) for r in self.board.grid), maximizing)
        if state in tt:
            d, val, flag, best_c = tt[state]
            if d >= depth:
                if flag == 0:
                    return val, best_c
                elif flag == -1 and val <= alpha:
                    return val, best_c
                elif flag == 1 and val >= beta:
                    return val, best_c
        else:
            best_c = None

        order = [3, 2, 4, 1, 5, 0, 6]
        if best_c is not None and best_c in order:
            order.remove(best_c)
            order.insert(0, best_c)
        valid_cols = [c for c in order if self.board.grid[0][c] == "*"]
        if not valid_cols:
            return 0, None
        if depth == 0 or time.time() > deadline:
            return self.evaluate(), valid_cols[0]

        moves = []
        piece = "O" if maximizing else "X"
        for col in valid_cols:
            for row in range(5, -1, -1):
                if self.board.grid[row][col] == "*":
                    self.board.grid[row][col] = piece
                    if self.board.is_win(row, col):
                        self.board.grid[row][col] = "*"
                        return (100000 + depth if maximizing else -100000 - depth), col
                    self.board.grid[row][col] = "*"
                    moves.append((row, col))
                    break

        orig_alpha = alpha
        chosen_col = moves[0][1]
        if maximizing:
            value = -10**9
            for row, col in moves:
                self.board.grid[row][col] = "O"
                score, _ = self.minimax(depth - 1, alpha, beta, False, tt, deadline)
                self.board.grid[row][col] = "*"
                if score > value:
                    value = score
                    chosen_col = col
                if value > alpha:
                    alpha = value
                if alpha >= beta:
                    break
        else:
            value = 10**9
            for row, col in moves:
                self.board.grid[row][col] = "X"
                score, _ = self.minimax(depth - 1, alpha, beta, True, tt, deadline)
                self.board.grid[row][col] = "*"
                if score < value:
                    value = score
                    chosen_col = col
                if value < beta:
                    beta = value
                if alpha >= beta:
                    break

        if time.time() <= deadline:
            flag = 0 if orig_alpha < value < beta else (-1 if value <= orig_alpha else 1)
            tt[state] = (depth, value, flag, chosen_col)
        return value, chosen_col

    def computer_move(self, piece="O"):
        opponent_piece = "X" if piece == "O" else "O"
        winning_col = self.board.winning_move(piece)
        if winning_col is not None:
            return winning_col
        blocking_col = self.board.winning_move(opponent_piece)
        if blocking_col is not None:
            return blocking_col

        tt = {}
        deadline = time.time() + 0.4
        empty_cells = sum(row.count("*") for row in self.board.grid)
        best_col = [c for c in (3, 2, 4, 1, 5, 0, 6) if not self.board.is_full(c)][0]
        is_maximizing = (piece == "O")
        for depth in range(2, empty_cells + 1):
            val, col = self.minimax(depth, -10**9, 10**9, is_maximizing, tt, deadline)
            if time.time() > deadline and depth > 4:
                break
            if col is not None:
                best_col = col
            if abs(val) >= 100000:
                break
        return best_col + 1