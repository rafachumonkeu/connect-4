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

    def computer_move(self):
        legal = self.legal_moves()
        winning_col = self.winning_move("O")
        if winning_col is not None:
            return winning_col
        blocking_col = self.winning_move("X")
        if blocking_col is not None:
            return blocking_col
        safe_moves = []
        for col in legal:
            col -= 1
            for row in range(5, -1, -1):
                if self.grid[row][col] == "*":
                    self.grid[row][col] = "O"

                    if self.winning_move("X") is None:
                        safe_moves.append(col + 1)

                    self.grid[row][col] = "*"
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

