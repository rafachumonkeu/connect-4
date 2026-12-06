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

    def undo(self, row, col):
        #clear the specified piece back to '*'
        self.grid[row][col] = "*"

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