import random
import time

class Board:
    def __init__(self):
        #create 6*7 grid with '*' as empty space
        self.grid = [["*"] * 7 for _ in range(6)]
        #pre-calculate all possible wins as 1D indices
        self.windows = []
        #horizontal windows
        for r in range(6):
            for c in range(4):
                self.windows.append((r * 7 + c, r * 7 + c + 1, r * 7 + c + 2, r * 7 + c + 3))
                # vertical windows
        for c in range(7):
            for r in range(3):
                self.windows.append((r * 7 + c, (r + 1) * 7 + c, (r + 2) * 7 + c, (r + 3) * 7 + c))
                # diagonal windows
        for r in range(3):
            for c in range(4):
                self.windows.append((r * 7 + c, (r + 1) * 7 + c + 1, (r + 2) * 7 + c + 2, (r + 3) * 7 + c + 3))
                self.windows.append(((r + 3) * 7 + c, (r + 2) * 7 + c + 1, (r + 1) * 7 + c + 2, r * 7 + c + 3))

    def drop(self, col, piece):
        #place the piece in the lowest possible place in the column
        for row in range(5, -1, -1):
            if self.grid[row][col] == "*":
                self.grid[row][col] = piece
                return True
        return False

    def is_full(self, col):
        #a column is full if its top row isn't empty
        return self.grid[0][col] != "*"

    def count_winning_moves(self, piece):
        #count how many columns give an immediate win on the next turn
        count = 0
        for col in range(7):
            if self.is_full(col):
                continue
            for row in range(5, -1, -1):
                if self.grid[row][col] == "*":
                    self.grid[row][col] = piece
                    if self.is_win(row, col):
                        count += 1
                    self.grid[row][col] = "*"
                    break
        return count

    def legal_moves(self):
        #return a list of all columns that are not full aka: legal moves
        legal = []
        for col in range(7):
            if not self.is_full(col):
                legal.append(col + 1)
        return legal

    def winning_move(self, piece):
        #gives the first column that gives an immediate win
        for col in range(7):
            if self.is_full(col):
                continue
            for row in range(5, -1, -1):
                if self.grid[row][col] == "*":
                    self.grid[row][col] = piece
                    win = self.is_win(row, col)
                    self.grid[row][col] = "*"

                    if win:
                        return col + 1
                    break
        return None

    def computer_easy(self):
        return random.choice(self.legal_moves())

    def undo(self, row, col):
        #clear the specified piece back to '*'
        self.grid[row][col] = "*"

    def evaluate(self):
        flat = [cell for row in self.grid for cell in row]
        score = 0
        playable_set = set()
        for c in range(7):
            for r in range(5, -1, -1):
                if flat[r * 7 + c] == "*":
                    playable_set.add(r * 7 + c)
                    break
        for r in range(6):
            if flat[r * 7 + 3] == "O":
                score += 4
            elif flat[r * 7 + 3] == "X":
                score -= 4

        o_threats = set()
        x_threats = set()
        o_pivots = {}
        x_pivots = {}

        for a, b, c, d in self.windows:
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
        state = (tuple(tuple(r) for r in self.grid), maximizing)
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
        valid_cols = [c for c in order if self.grid[0][c] == "*"]
        if not valid_cols:
            return 0, None
        if depth == 0 or time.time() > deadline:
            return self.evaluate(), valid_cols[0]

        moves = []
        piece = "O" if maximizing else "X"
        for col in valid_cols:
            for row in range(5, -1, -1):
                if self.grid[row][col] == "*":
                    self.grid[row][col] = piece
                    if self.is_win(row, col):
                        self.grid[row][col] = "*"
                        return (100000 + depth if maximizing else -100000 - depth), col
                    self.grid[row][col] = "*"
                    moves.append((row, col))
                    break

        orig_alpha = alpha
        chosen_col = moves[0][1]
        if maximizing:
            value = -10**9
            for row, col in moves:
                self.grid[row][col] = "O"
                score, _ = self.minimax(depth - 1, alpha, beta, False, tt, deadline)
                self.grid[row][col] = "*"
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
                self.grid[row][col] = "X"
                score, _ = self.minimax(depth - 1, alpha, beta, True, tt, deadline)
                self.grid[row][col] = "*"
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
        winning_col = self.winning_move(piece)
        if winning_col is not None:
            return winning_col
        blocking_col = self.winning_move(opponent_piece)
        if blocking_col is not None:
            return blocking_col

        tt = {}
        deadline = time.time() + 0.4
        empty_cells = sum(row.count("*") for row in self.grid)
        best_col = [c for c in (3, 2, 4, 1, 5, 0, 6) if not self.is_full(c)][0]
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

    def check_direction(self, row, col, dr, dc, piece):
        r = row + dr
        c = col + dc
        if 0 <= r < 6 and 0 <= c < 7 and self.grid[r][c] == piece:
            return 1 + self.check_direction(r, c, dr, dc, piece)
        return 0

    def is_win(self, row, col):
        #checks if someone has won by checking each direction for 4 or more in a row
        piece = self.grid[row][col]
        directions = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1)
        ]
        for dr, dc in directions:
            count = 1
            count += self.check_direction(row, col, dr, dc, piece)
            count += self.check_direction(row, col, -dr, -dc, piece)
            if count >= 4:
                return True
        return False

    def __str__(self):
        text = ""
        for row in self.grid:
            for cell in row:
                text = text + cell + " "
            text = text + "\n"
        text += "1 2 3 4 5 6 7"
        return text