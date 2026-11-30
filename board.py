import random
class Board:
    def __init__(self):
        self.grid = [["*"] * 7 for _ in range(6)]
    def drop(self, col, piece):
        for row in range(5, -1, -1):
            if self.grid[row][col] == "*":
                self.grid[row][col] = piece
                return True
        return False


    def is_full(self, col):
        return self.grid[0][col] != "*"

    def count_winning_moves(self, piece):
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
        legal = []
        for col in range(7):
            if not self.is_full(col):
                legal.append(col + 1)
        return legal

    def winning_move(self, piece):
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

        options = safe_moves if safe_moves else legal

        for col in options:
            c = col - 1
            for row in range(5, -1, -1):
                if self.grid[row][c] == "*":
                    self.grid[row][c] = "X"
                    threats = 0
                    for next_col in range(7):
                        if not self.is_full(next_col):
                            for next_row in range(5, -1, -1):
                                if self.grid[next_row][next_col] == "*":
                                    self.grid[next_row][next_col] = "X"
                                    if self.is_win(next_row, next_col):
                                        threats += 1
                                    self.grid[next_row][next_col] = "*"
                                    break

                    self.grid[row][c] = "*"
                    if threats >= 2:
                        return col
                    break

        weights = {4: 4, 3: 3, 5: 3, 2: 2, 6: 2, 1: 1, 7: 1}
        options = safe_moves if safe_moves else legal
        choices = [c for c in options for _ in range(weights[c])]
        return random.choice(choices)

    def check_direction(self, row, col, dr, dc, piece):
        r = row + dr
        c = col + dc
        if 0 <= r < 6 and 0 <= c < 7 and self.grid[r][c] == piece:
            return 1 + self.check_direction(r, c, dr, dc, piece)
        return 0

    def is_win(self, row, col):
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

