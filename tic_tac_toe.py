"""משחק טיק טק טו בין חתול לכלב, עם ממשק גרפי ב-Tkinter."""

import random
import tkinter as tk

WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # שורות
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # עמודות
    (0, 4, 8), (2, 4, 6),             # אלכסונים
)

BG = "#1e1e2e"
CELL_BG = "#313244"
WIN_BG = "#a6e3a1"
TEXT = "#cdd6f4"
COLORS = {"X": "#f38ba8", "O": "#89b4fa"}
# בלוגיקה השחקנים הם "X" ו-"O"; על המסך הם מוצגים כחיות
ICONS = {"X": "🐱", "O": "🐶"}
NAMES = {"X": "החתול", "O": "הכלב"}


def find_winner(board):
    """מחזיר את השורה המנצחת (שלושה אינדקסים), או None."""
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return a, b, c
    return None


def minimax(board, player, me):
    """ניקוד הלוח מנקודת המבט של me, כאשר player הוא הבא בתור."""
    line = find_winner(board)
    if line:
        empty = board.count("")
        # ניצחון מהיר והפסד מאוחר עדיפים
        return 1 + empty if board[line[0]] == me else -1 - empty
    if "" not in board:
        return 0

    other = "O" if player == "X" else "X"
    scores = []
    for i in range(9):
        if not board[i]:
            board[i] = player
            scores.append(minimax(board, other, me))
            board[i] = ""
    return max(scores) if player == me else min(scores)


def best_move(board, me):
    """המהלך הטוב ביותר עבור me (בחירה אקראית בין מהלכים שווים)."""
    other = "O" if me == "X" else "X"
    scores = {}
    for i in range(9):
        if not board[i]:
            board[i] = me
            scores[i] = minimax(board, other, me)
            board[i] = ""
    top = max(scores.values())
    return random.choice([i for i, s in scores.items() if s == top])


class TicTacToe:
    def __init__(self, root):
        self.root = root
        root.title("חתול נגד כלב")
        root.configure(bg=BG, padx=20, pady=20)
        root.resizable(False, False)

        self.mode = tk.StringVar(value="friend")
        self.score = {"X": 0, "O": 0, "draw": 0}
        self.pending = None  # מהלך מחשב שממתין לביצוע

        modes = tk.Frame(root, bg=BG)
        modes.pack(pady=(0, 10))
        for text, value in (("שני שחקנים", "friend"),
                            ("מול מחשב (קל)", "easy"),
                            ("מול מחשב (קשה)", "hard")):
            tk.Radiobutton(
                modes, text=text, value=value, variable=self.mode,
                command=self.change_mode, font=("Arial", 11),
                bg=BG, fg=TEXT, selectcolor=CELL_BG,
                activebackground=BG, activeforeground=TEXT,
            ).pack(side="right", padx=5)

        self.score_label = tk.Label(root, font=("Arial", 12), bg=BG, fg=TEXT)
        self.score_label.pack()
        self.status = tk.Label(root, font=("Arial", 16, "bold"), bg=BG, fg=TEXT)
        self.status.pack(pady=10)

        grid = tk.Frame(root, bg=BG)
        grid.pack()
        self.buttons = []
        for i in range(9):
            button = tk.Button(
                grid, width=4, height=1, font=("Arial", 36, "bold"),
                bg=CELL_BG, activebackground="#45475a", relief="flat",
                command=lambda i=i: self.click(i),
            )
            button.grid(row=i // 3, column=i % 3, padx=3, pady=3)
            self.buttons.append(button)

        actions = tk.Frame(root, bg=BG)
        actions.pack(pady=(15, 0))
        for text, command in (("משחק חדש", self.new_game),
                              ("איפוס ניקוד", self.reset_score)):
            tk.Button(actions, text=text, command=command,
                      font=("Arial", 12), padx=10).pack(side="right", padx=5)

        self.new_game()
        self.update_score()

    def new_game(self):
        if self.pending:
            self.root.after_cancel(self.pending)
            self.pending = None
        self.board = [""] * 9
        self.turn = "X"
        self.over = False
        for button in self.buttons:
            button.config(text="", bg=CELL_BG)
        self.show_turn()

    def show_turn(self):
        self.status.config(text=f"תור: {NAMES[self.turn]} {ICONS[self.turn]}",
                           fg=COLORS[self.turn])

    def change_mode(self):
        self.reset_score()
        self.new_game()

    def reset_score(self):
        self.score = {"X": 0, "O": 0, "draw": 0}
        self.update_score()

    def update_score(self):
        self.score_label.config(
            text=f"{ICONS['X']} {self.score['X']}    "
                 f"{ICONS['O']} {self.score['O']}"
                 f"    תיקו: {self.score['draw']}")

    def click(self, i):
        # מתעלמים מלחיצה כשהמשחק נגמר, התא תפוס או שהמחשב "חושב"
        if self.over or self.board[i] or self.pending:
            return
        self.play(i)
        if not self.over and self.mode.get() != "friend":
            self.pending = self.root.after(400, self.computer_move)

    def computer_move(self):
        self.pending = None
        if self.mode.get() == "easy":
            move = random.choice([i for i, v in enumerate(self.board) if not v])
        else:
            move = best_move(self.board, self.turn)
        self.play(move)

    def play(self, i):
        self.board[i] = self.turn
        color = COLORS[self.turn]
        self.buttons[i].config(text=ICONS[self.turn], fg=color)

        line = find_winner(self.board)
        if line:
            for j in line:
                self.buttons[j].config(bg=WIN_BG, fg=BG)
            self.end_game(self.turn, f"{NAMES[self.turn]} ניצח! {ICONS[self.turn]}", color)
        elif "" not in self.board:
            self.end_game("draw", "תיקו!", TEXT)
        else:
            self.turn = "O" if self.turn == "X" else "X"
            self.show_turn()

    def end_game(self, result, message, color):
        self.over = True
        self.score[result] += 1
        self.update_score()
        self.status.config(text=message, fg=color)


if __name__ == "__main__":
    window = tk.Tk()
    TicTacToe(window)
    window.mainloop()
