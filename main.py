import tkinter as tk
from tkinter import messagebox
import chess

# ============================================================
# PYTHON CHESS GAME - PART 2
# Member 2: PIECE SELECTION + MOVES
# Includes all previous parts.
# NEXT: Add check, checkmate, stalemate and insufficient material status.
# ============================================================

class ChessGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Chess Game")
        self.root.geometry("760x760")
        self.root.minsize(650, 680)
        self.root.configure(bg="#17202A")

        self.board = chess.Board()
        self.buttons = []
        self.selected = None  # square chosen by the player

        tk.Label(
            root, text="PYTHON CHESS",
            font=("Arial", 25, "bold"),
            bg="#17202A", fg="white"
        ).pack(pady=(16, 5))

        self.status = tk.Label(
            root, text="White to move",
            font=("Arial", 13, "bold"),
            bg="#17202A", fg="#58D68D"
        )
        self.status.pack(pady=5)

        self.board_frame = tk.Frame(root, bg="#17202A")
        self.board_frame.pack(padx=15, pady=15)

        for row in range(8):
            button_row = []
            for col in range(8):
                button = tk.Button(
                    self.board_frame,
                    font=("DejaVu Sans", 31),
                    width=2, height=1,
                    relief="flat", bd=0,
                    bg="#EEEED2" if (row + col) % 2 == 0 else "#769656",
                    activebackground="#F7EC59",
                    command=lambda r=row, c=col: self.on_square_click(r, c)
                )
                button.grid(row=row, column=col, sticky="nsew")
                button_row.append(button)
            self.buttons.append(button_row)

        for i in range(8):
            self.board_frame.grid_rowconfigure(i, weight=1)
            self.board_frame.grid_columnconfigure(i, weight=1)

        self.render_board()

    def on_square_click(self, row, col):
        square = chess.square(col, 7 - row)
        moves = [m for m in self.board.legal_moves
                 if m.from_square == self.selected and m.to_square == square]
        if moves:
            move = moves[0]  # promotion: the first legal move is a queen
            self.board.push(move)  # this also switches the turn
            self.selected = None
        else:
            piece = self.board.piece_at(square)
            own = piece is not None and piece.color == self.board.turn
            self.selected = square if own else None
        self.render_board()

    def render_board(self):
        targets = {m.to_square for m in self.board.legal_moves
                   if m.from_square == self.selected}
        for row in range(8):
            for col in range(8):
                square = chess.square(col, 7 - row)
                piece = self.board.piece_at(square)
                symbol = piece.unicode_symbol() if piece else ""
                color = "#EEEED2" if (row + col) % 2 == 0 else "#769656"
                if square in targets:
                    color = "#E67E73" if piece else "#85C1E9"
                if square == self.selected:
                    color = "#F7EC59"
                self.buttons[row][col].config(text=symbol, bg=color)
        turn = "White" if self.board.turn == chess.WHITE else "Black"
        self.status.config(text=f"{turn} to move")


if __name__ == "__main__":
    window = tk.Tk()
    app = ChessGame(window)
    window.mainloop()

