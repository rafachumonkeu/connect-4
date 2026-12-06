from board import Board
from ai import AI

def save_history(history, board, opponent, outcome):
    pieces = ["X", "O"]
    with open("history.txt", "a") as f:
        f.write(f"=== Game ({opponent}) ===\n")
        for move_num, (row, col, turn) in enumerate(history, start=1):
            f.write(f"Move {move_num}: Player {pieces[turn]} -> Column {col + 1} (Row {row + 1})\n")
        f.write(f"Result: {outcome}\n")
        f.write("Final Board:\n")
        f.write(str(board) + "\n\n")

def review_game():
    try:
        with open("history.txt", "r") as f:
            content = f.read().strip()
    except FileNotFoundError:
        print("No history.txt file found.")
        return

    if not content:
        print("No saved games found.")
        return

    raw_games = content.split("=== Game ")
    games = []
    for entry in raw_games[1:]:
        lines = entry.strip().splitlines()
        header = "=== Game " + lines[0]
        moves_list = []
        result_line = ""
        for line in lines[1:]:
            if line.startswith("Move "):
                parts = line.split()
                piece = parts[3]
                col = int(parts[6]) - 1
                moves_list.append((piece, col))
            elif line.startswith("Result:"):
                result_line = line
        games.append((header, moves_list, result_line))

    if not games:
        print("No saved games found.")
        return

    print("\nSaved Games:")
    for i, (header, moves_list, result_line) in enumerate(games, start=1):
        print(f"{i}. {header} | {len(moves_list)} moves | {result_line}")

    choice = input("\nEnter the game number to review: ").strip()
    try:
        idx = int(choice) - 1
        if idx < 0 or idx >= len(games):
            print("Invalid game number.")
            return
    except ValueError:
        print("Please enter a valid number.")
        return

    header, moves_list, result_line = games[idx]
    board = Board()
    print(f"\nReviewing: {header}")
    print(board)

    for move_num, (piece, col) in enumerate(moves_list, start=1):
        input("\nPress Enter for next move...")
        board.drop(col, piece)
        print(f"Move {move_num}: Player {piece} -> Column {col + 1}")
        print(board)

    print(f"\n{result_line}")

def game():
    opponent = input("play against computer, player, ai (AI vs AI), or review old game? ").lower().strip()

    if opponent == "review":
        review_game()
        Answer = input("\ndo you want to play or review again? yes or no ").lower().strip()
        if Answer == "yes":
            print("restarting")
            game()
        return

    board = Board()
    ai = AI(board)
    s = ["X", "O"]
    turn = 0
    moves = 0
    history = []
    game_not_over = True

    difficulties = ["smart", "smart"]
    if opponent == "computer":
        difficulties[1] = input("easy or smart AI? ").lower().strip()
    elif opponent == "ai":
        difficulties[0] = input("AI 1 (X) - easy or smart? ").lower().strip()
        difficulties[1] = input("AI 2 (O) - easy or smart? ").lower().strip()

    print(board)
    outcome = "Incomplete"
    while moves < 42 and game_not_over:
        is_ai_turn = (opponent == "computer" and turn == 1) or (opponent == "ai")

        if is_ai_turn:
            if opponent == "ai":
                input("Press Enter for next AI move...")

            if difficulties[turn] == "easy":
                col = ai.computer_easy() - 1
            else:
                col = ai.computer_move(s[turn]) - 1
            print(f"AI ({s[turn]}) chooses column {col + 1}")

        else:
            choice = input("player " + s[turn] + ", choose a column (1-7) or 'u' to undo: ").lower().strip()

            if choice == "u":
                if opponent == "computer":
                    if not any(m[2] == 0 for m in history):
                        print("nothing to undo")
                        continue

                    while history:
                        last_row, last_col, last_turn = history.pop()
                        board.undo(last_row, last_col)
                        moves -= 1
                        if last_turn == 0:
                            turn = 0
                            break
                else:
                    if not history:
                        print("nothing to undo")
                        continue
                    last_row, last_col, last_turn = history.pop()
                    board.undo(last_row, last_col)
                    moves -= 1
                    turn = last_turn

                print("undid back to your turn!")
                print(board)
                continue

            try:
                col = int(choice) - 1
                if col < 0 or col > 6:
                    print("choose a number from 1 to 7")
                    continue
            except ValueError:
                print("please enter an actual number or 'u'")
                continue

        if board.drop(col, s[turn]):
            moves += 1
            for row in range(6):
                if board.grid[row][col] == s[turn]:
                    break
            history.append((row, col, turn))
            print(board)
            if board.is_win(row, col):
                outcome = s[turn] + " wins"
                print(outcome)
                game_not_over = False
            elif moves == 42:
                outcome = "game is a draw"
                print(outcome)
            else:
                turn = 1 - turn
        else:
            print("full column, choose a different one ")

    save_history(history, board, opponent, outcome)
    Answer = input("do you want to play again? yes or no ").lower().strip()
    if Answer == "yes":
        print("restarting")
        game()

game()
print("good bye")