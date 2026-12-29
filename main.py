import tkinter as tk
from tkinter import messagebox
import chess

# ============================================================
# PYTHON CHESS GAME - PART 5
# Member 5: FINAL VERSION
# Includes all previous parts.
# NEXT: This is the final version. No further part.
# ============================================================

class ChessGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Chess Game")
        self.root.geometry("1060x760")
        self.root.minsize(1000, 680)
        self.root.configure(bg="#17202A")

        self.board = chess.Board()
        self.buttons = []
        self.selected = None  # square chosen by the player
        self.claimed_draw = False
        self.root.bind("<Control-z>", lambda event: self.undo_move())
        self.root.bind("<Control-n>", lambda event: self.restart_game())
        self.root.report_callback_exception = self.show_error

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
        self.build_panel()

        self.board_frame = tk.Frame(root, bg="#17202A")
        self.board_frame.pack(side="left", anchor="n", padx=15, pady=15)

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

    def build_panel(self):
        """History and game controls on the right side."""
        panel = tk.Frame(self.root, bg="#17202A")
        panel.pack(side="right", fill="y", padx=(0, 15), pady=15)
        tk.Label(panel, text="Move History", font=("Arial", 13, "bold"),
                 bg="#17202A", fg="white").pack(anchor="w")
        self.history = tk.Listbox(panel, width=24, height=18, font=("Consolas", 11))
        self.history.pack(pady=(5, 10))
        self.undo_button = self.make_button(panel, "Undo Move (Ctrl+Z)", "#2874A6", self.undo_move)
        self.draw_button = self.make_button(panel, "Claim Draw", "#B9770E", self.claim_draw)
        self.make_button(panel, "New Game (Ctrl+N)", "#1E8449", self.restart_game)

    def make_button(self, parent, text, color, command):
        button = tk.Button(parent, text=text, command=command, bg=color, fg="white",
                           activebackground="#566573", activeforeground="white",
                           font=("Arial", 11, "bold"), relief="flat",
                           cursor="hand2", pady=7)
        button.pack(fill="x", pady=4)
        return button

    def is_over(self):
        return self.claimed_draw or self.board.is_game_over()

    def status_text(self):
        side = "White" if self.board.turn == chess.WHITE else "Black"
        if self.board.is_checkmate():
            winner = "Black" if side == "White" else "White"
            return f"GAME OVER - Checkmate! {winner} wins"
        if self.board.is_stalemate():
            return "GAME OVER - Draw by stalemate"
        if self.board.is_insufficient_material():
            return "GAME OVER - Draw: insufficient material"
        if self.board.is_seventyfive_moves():
            return "GAME OVER - Draw: 75-move rule"
        if self.board.is_fivefold_repetition():
            return "GAME OVER - Draw: fivefold repetition"
        if self.claimed_draw:
            return "GAME OVER - Draw claimed"
        if self.board.is_check():
            return f"{side} to move - CHECK!"
        return f"{side} to move"

    def on_square_click(self, row, col):
        if self.is_over():
            return
        square = chess.square(col, 7 - row)
        moves = [m for m in self.board.legal_moves
                 if m.from_square == self.selected and m.to_square == square]
        if moves:
            move = moves[0]  # promotion: the first legal move is a queen
            if move.promotion:
                choice = self.ask_promotion()
                if choice is None:
                    return
                move = chess.Move(move.from_square, move.to_square, promotion=choice)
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
                if self.board.move_stack:
                    last = self.board.peek()
                    if square in (last.from_square, last.to_square):
                        color = "#BACA44"
                if square in targets:
                    color = "#E67E73" if piece else "#85C1E9"
                if square == self.selected:
                    color = "#F7EC59"
                if self.board.is_check() and square == self.board.king(self.board.turn):
                    color = "#E74C3C"
                self.buttons[row][col].config(text=symbol, bg=color)
        alert = self.is_over() or self.board.is_check()
        self.status.config(text=self.status_text(),
                           fg="#F5B041" if alert else "#58D68D")
        self.update_history()

    def update_history(self):
        replay = self.board.root()  # starting position
        names = [replay.san_and_push(m) for m in self.board.move_stack]
        self.history.delete(0, tk.END)
        for i in range(0, len(names), 2):
            self.history.insert(tk.END, f"{i // 2 + 1}. {'   '.join(names[i:i + 2])}")
        self.history.see(tk.END)
        self.undo_button.config(state="normal" if names else "disabled")
        can_claim = not self.is_over() and self.claim_available()
        self.draw_button.config(state="normal" if can_claim else "disabled")

    def ask_promotion(self):
        """Return the chosen piece type, or None if the window is closed."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Pawn Promotion")
        dialog.transient(self.root)
        result = []
        for kind in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT):
            def pick(selected=kind):
                result.append(selected)
                dialog.destroy()
            tk.Button(dialog, text=chess.piece_name(kind).title(), width=8,
                      font=("Arial", 12), command=pick).pack(side="left", padx=4, pady=10)
        dialog.wait_visibility()
        dialog.grab_set()
        self.root.wait_window(dialog)
        return result[0] if result else None

    def undo_move(self):
        if self.board.move_stack:
            self.board.pop()
            self.selected = None
            self.claimed_draw = False
            self.render_board()

    def restart_game(self):
        if self.board.move_stack and not messagebox.askyesno(
                "Restart", "Start a new game?"):
            return
        self.board.reset()
        self.selected = None
        self.claimed_draw = False
        self.render_board()

    def claim_available(self):
        """50-move rule or threefold repetition in the current position."""
        return self.board.is_fifty_moves() or self.board.is_repetition(3)

    def claim_draw(self):
        if not self.is_over() and self.claim_available():
            self.claimed_draw = True
            self.selected = None
            self.render_board()

    def show_error(self, error_type, error, traceback):
        messagebox.showerror("Error", f"Something went wrong:\n{error}")


if __name__ == "__main__":
    window = tk.Tk()
    app = ChessGame(window)
    window.mainloop()

