from board import Board


def save_history(history, board, opponent, outcome):
    pieces = ["X", "O"]
    with open("history.txt", "a") as f:
        f.write(f"=== Game ({opponent}) ===\n")
        for move_num, (row, col, turn) in enumerate(history, start=1):
            f.write(f"Move {move_num}: Player {pieces[turn]} -> Column {col + 1} (Row {row + 1})\n")
        f.write(f"Result: {outcome}\n")
        f.write("Final Board:\n")
        f.write(str(board) + "\n\n")


def game():
    board = Board()
    s = ["X", "O"]
    turn = 0
    moves = 0
    history = []
    game_not_over = True

    opponent = input("play against computer, player, or ai (AI vs AI)? ").lower().strip()

    difficulties = ["smart", "smart"]
    if opponent == "computer":
        difficulties[1] = input("easy or smart AI? ").lower().strip()
    elif opponent == "ai":
        difficulties[0] = input("AI 1 (X) - easy or smart? ").lower().strip()
        difficulties[1] = input("AI 2 (O) - easy or smart? ").lower().strip()

    print(board)
    while moves < 42 and game_not_over:
        is_ai_turn = (opponent == "computer" and turn == 1) or (opponent == "ai")

        if is_ai_turn:
            if opponent == "ai":
                input("Press enter to continue. ")

            if difficulties[turn] == "easy":
                col = board.computer_easy() - 1
            else:
                col = board.computer_move() - 1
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
                print(s[turn] + " wins")
                game_not_over = False
            elif moves == 42:
                print("game is a draw")
            else:
                turn = 1 - turn
        else:
            print("full column, choose a different one ")

    Answer = input("do you want to play again? yes or no ").lower().strip()
    if Answer == "yes":
        print("restarting")
        game()

game()
print("good bye")