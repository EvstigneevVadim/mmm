import tkinter as tk
from tkinter import messagebox
import random


class BattleshipGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Морской бой")
        self.root.configure(bg='#1e3a5f')

        self.colors = {
            'bg': '#1e3a5f',
            'grid': '#4a7abc',
            'ship': '#2c4c7a',
            'hit': '#ff6b6b',
            'miss': '#a0c1f9',
            'text': '#ffffff',
            'win': '#4cd964',
            'lose': '#ff3b30',
            'button_bg': '#4a7abc',
            'button_hover': '#5a8acc',
            'canvas_bg': '#0a1f3a'
        }

        self.board_size = 10
        self.cell_size = 35

        self.setup_game()
        self.create_widgets()
        self.place_ships()

    def setup_game(self):
        self.player_board = [[0 for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.bot_board = [[0 for _ in range(self.board_size)] for _ in range(self.board_size)]

        self.player_shots = [[False for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.bot_shots = [[False for _ in range(self.board_size)] for _ in range(self.board_size)]

        self.ships = [4, 3, 3, 2, 2, 2, 1, 1, 1, 1]

        self.last_hit = None
        self.hit_direction = None
        self.potential_targets = []
        self.hit_cells = []

        self.player_turn = True
        self.game_over = False

    def create_widgets(self):
        title_label = tk.Label(
            self.root,
            text="МОРСКОЙ БОЙ",
            font=('Arial', 20, 'bold'),
            fg=self.colors['text'],
            bg=self.colors['bg']
        )
        title_label.pack(pady=10)

        self.result_frame = tk.Frame(self.root, bg=self.colors['bg'])
        self.result_label = tk.Label(
            self.result_frame,
            text="",
            font=('Arial', 16, 'bold'),
            bg=self.colors['bg']
        )
        self.result_label.pack()

        self.boards_frame = tk.Frame(self.root, bg=self.colors['bg'])
        self.boards_frame.pack(pady=10)

        player_frame = tk.Frame(self.boards_frame, bg=self.colors['bg'])
        player_frame.grid(row=0, column=0, padx=20)

        tk.Label(
            player_frame,
            text="Ваше поле",
            font=('Arial', 12, 'bold'),
            fg=self.colors['text'],
            bg=self.colors['bg']
        ).pack()

        self.player_canvas = tk.Canvas(
            player_frame,
            width=self.board_size * self.cell_size,
            height=self.board_size * self.cell_size,
            bg=self.colors['canvas_bg'],
            highlightthickness=2,
            highlightbackground=self.colors['grid']
        )
        self.player_canvas.pack(pady=5)

        bot_frame = tk.Frame(self.boards_frame, bg=self.colors['bg'])
        bot_frame.grid(row=0, column=1, padx=20)

        tk.Label(
            bot_frame,
            text="Поле противника",
            font=('Arial', 12, 'bold'),
            fg=self.colors['text'],
            bg=self.colors['bg']
        ).pack()

        self.bot_canvas = tk.Canvas(
            bot_frame,
            width=self.board_size * self.cell_size,
            height=self.board_size * self.cell_size,
            bg=self.colors['canvas_bg'],
            highlightthickness=2,
            highlightbackground=self.colors['grid']
        )
        self.bot_canvas.pack(pady=5)
        self.bot_canvas.bind('<Button-1>', self.player_shot)

        self.status_label = tk.Label(
            self.root,
            text="Ваш ход!",
            font=('Arial', 12),
            fg=self.colors['text'],
            bg=self.colors['bg']
        )
        self.status_label.pack(pady=10)

        buttons_frame = tk.Frame(self.root, bg=self.colors['bg'])
        buttons_frame.pack(pady=5)

        restart_btn = tk.Button(
            buttons_frame,
            text="Новая игра",
            command=self.restart_game,
            font=('Arial', 10, 'bold'),
            bg=self.colors['button_bg'],
            fg='white',
            relief='raised',
            width=12,
            cursor='hand2'
        )
        restart_btn.grid(row=0, column=0, padx=10)

        # Добавляем эффект наведения для кнопок
        def on_enter(e):
            e.widget['bg'] = self.colors['button_hover']

        def on_leave(e):
            e.widget['bg'] = self.colors['button_bg']

        restart_btn.bind("<Enter>", on_enter)
        restart_btn.bind("<Leave>", on_leave)

        exit_btn = tk.Button(
            buttons_frame,
            text="Выход",
            command=self.root.quit,
            font=('Arial', 10, 'bold'),
            bg=self.colors['lose'],
            fg='white',
            relief='raised',
            width=12,
            cursor='hand2'
        )
        exit_btn.grid(row=0, column=1, padx=10)

        exit_btn.bind("<Enter>", on_enter)
        exit_btn.bind("<Leave>", lambda e: exit_btn.config(bg=self.colors['lose']))

        self.draw_boards()

    def show_game_result(self, message, color):
        self.result_label.config(text=message, fg=color)
        self.result_frame.pack(before=self.boards_frame, pady=10)
        self.bot_canvas.unbind('<Button-1>')

    def hide_game_result(self):
        self.result_frame.pack_forget()

    def draw_boards(self):
        self.player_canvas.delete("all")
        self.bot_canvas.delete("all")

        for canvas, board, shots in [
            (self.player_canvas, self.player_board, self.bot_shots),
            (self.bot_canvas, self.bot_board, self.player_shots)
        ]:

            for i in range(self.board_size + 1):
                canvas.create_line(
                    0, i * self.cell_size,
                       self.board_size * self.cell_size, i * self.cell_size,
                    fill=self.colors['grid'], width=1
                )
                canvas.create_line(
                    i * self.cell_size, 0,
                    i * self.cell_size, self.board_size * self.cell_size,
                    fill=self.colors['grid'], width=1
                )

            for row in range(self.board_size):
                for col in range(self.board_size):
                    x1 = col * self.cell_size
                    y1 = row * self.cell_size
                    x2 = x1 + self.cell_size
                    y2 = y1 + self.cell_size

                    if canvas == self.player_canvas and board[row][col] == 1:
                        canvas.create_rectangle(
                            x1 + 2, y1 + 2, x2 - 2, y2 - 2,
                            fill=self.colors['ship'], outline=''
                        )

                    if shots[row][col]:
                        if board[row][col] == 1:
                            canvas.create_oval(
                                x1 + 5, y1 + 5, x2 - 5, y2 - 5,
                                fill=self.colors['hit'], outline=''
                            )
                        else:
                            canvas.create_oval(
                                x1 + 5, y1 + 5, x2 - 5, y2 - 5,
                                fill=self.colors['miss'], outline=''
                            )

    def place_ships(self):
        for ship_size in self.ships:
            placed = False
            while not placed:
                horizontal = random.choice([True, False])
                if horizontal:
                    row = random.randint(0, self.board_size - 1)
                    col = random.randint(0, self.board_size - ship_size)
                else:
                    row = random.randint(0, self.board_size - ship_size)
                    col = random.randint(0, self.board_size - 1)

                if self.can_place_ship(self.player_board, row, col, ship_size, horizontal):
                    self.place_ship_on_board(self.player_board, row, col, ship_size, horizontal)
                    placed = True

        for ship_size in self.ships:
            placed = False
            while not placed:
                horizontal = random.choice([True, False])
                if horizontal:
                    row = random.randint(0, self.board_size - 1)
                    col = random.randint(0, self.board_size - ship_size)
                else:
                    row = random.randint(0, self.board_size - ship_size)
                    col = random.randint(0, self.board_size - 1)
                if self.can_place_ship(self.bot_board, row, col, ship_size, horizontal):
                    self.place_ship_on_board(self.bot_board, row, col, ship_size, horizontal)
                    placed = True

        self.draw_boards()

    def can_place_ship(self, board, row, col, size, horizontal):
        for i in range(size):
            if horizontal:
                check_col = col + i
                check_row = row
            else:
                check_col = col
                check_row = row + i

            if check_row >= self.board_size or check_col >= self.board_size:
                return False

            for r in range(max(0, check_row - 1), min(self.board_size, check_row + 2)):
                for c in range(max(0, check_col - 1), min(self.board_size, check_col + 2)):
                    if board[r][c] == 1:
                        return False
        return True

    def place_ship_on_board(self, board, row, col, size, horizontal):
        for i in range(size):
            if horizontal:
                board[row][col + i] = 1
            else:
                board[row + i][col] = 1

    def player_shot(self, event):
        if not self.player_turn or self.game_over:
            return

        col = event.x // self.cell_size
        row = event.y // self.cell_size

        if 0 <= row < self.board_size and 0 <= col < self.board_size:
            if not self.player_shots[row][col]:
                self.player_shots[row][col] = True
                hit = self.bot_board[row][col] == 1

                if hit:
                    self.status_label.config(text="Попадание! Стреляйте снова!")
                    if self.is_ship_sunk(self.bot_board, self.player_shots, row, col):
                        self.status_label.config(text="Корабль потоплен! Стреляйте снова!")
                else:
                    self.status_label.config(text="Промах! Ход противника.")
                    self.player_turn = False
                    self.root.after(1000, self.bot_turn)  # Задержка перед ходом бота
                self.draw_boards()
                self.check_game_over()

    def bot_turn(self):
        if self.game_over:
            return

        row, col = self.get_bot_shot()
        self.bot_shots[row][col] = True
        hit = self.player_board[row][col] == 1

        if hit:
            self.hit_cells.append((row, col))
            self.last_hit = (row, col)
            self.status_label.config(text="Противник попал!")

            if self.is_ship_sunk(self.player_board, self.bot_shots, row, col):
                self.status_label.config(text="Противник потопил ваш корабль!")
                self.last_hit = None
                self.hit_direction = None
                self.potential_targets = []
                self.hit_cells = []
            else:
                self.generate_potential_targets()
            self.root.after(1000, self.bot_turn)
        else:
            self.status_label.config(text="Противник промахнулся! Ваш ход.")
            self.player_turn = True

        self.draw_boards()
        self.check_game_over()

    def generate_potential_targets(self):
        self.potential_targets = []

        if len(self.hit_cells) >= 2:
            rows = [r for r, _ in self.hit_cells]
            cols = [c for _, c in self.hit_cells]
            if len(set(rows)) == 1:
                row = rows[0]
                min_col, max_col = min(cols), max(cols)
                if min_col > 0 and not self.bot_shots[row][min_col - 1]:
                    self.potential_targets.append((row, min_col - 1))
                if max_col < self.board_size - 1 and not self.bot_shots[row][max_col + 1]:
                    self.potential_targets.append((row, max_col + 1))
            elif len(set(cols)) == 1:
                col = cols[0]
                min_row, max_row = min(rows), max(rows)
                if min_row > 0 and not self.bot_shots[min_row - 1][col]:
                    self.potential_targets.append((min_row - 1, col))
                if max_row < self.board_size - 1 and not self.bot_shots[max_row + 1][col]:
                    self.potential_targets.append((max_row + 1, col))
        else:
            directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
            for hit_row, hit_col in self.hit_cells:
                for dr, dc in directions:
                    new_row, new_col = hit_row + dr, hit_col + dc
                    if (0 <= new_row < self.board_size and
                            0 <= new_col < self.board_size and
                            not self.bot_shots[new_row][new_col] and
                            (new_row, new_col) not in self.potential_targets):
                        self.potential_targets.append((new_row, new_col))
        random.shuffle(self.potential_targets)

    def get_bot_shot(self):
        if self.potential_targets:
            self.potential_targets = [(r, c) for r, c in self.potential_targets if not self.bot_shots[r][c]]
            if self.potential_targets:
                return self.potential_targets.pop()

        if self.hit_cells:
            self.generate_potential_targets()
            if self.potential_targets:
                return self.potential_targets.pop()

        available_cells = []
        for row in range(self.board_size):
            for col in range(self.board_size):
                if not self.bot_shots[row][col]:
                    distance_from_center = abs(row - self.board_size // 2) + abs(col - self.board_size // 2)
                    priority = 10 - distance_from_center
                    available_cells.extend([(row, col)] * priority)
        return random.choice(available_cells)

    def get_random_shot(self):
        available_cells = []
        for row in range(self.board_size):
            for col in range(self.board_size):
                if not self.bot_shots[row][col]:
                    available_cells.append((row, col))
        return random.choice(available_cells) if available_cells else (0, 0)

    def is_ship_sunk(self, board, shots, row, col):
        if board[row][col] == 0:
            return False

        ship_cells = []
        visited = set()
        stack = [(row, col)]

        while stack:
            r, c = stack.pop()
            if (r, c) in visited:
                continue
            visited.add((r, c))

            if board[r][c] == 1:
                ship_cells.append((r, c))
                for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < self.board_size and 0 <= nc < self.board_size and
                            (nr, nc) not in visited):
                        stack.append((nr, nc))
        return all(shots[r][c] for r, c in ship_cells)

    def check_game_over(self):
        player_wins = all(
            self.bot_board[row][col] == 0 or self.player_shots[row][col]
            for row in range(self.board_size)
            for col in range(self.board_size)
        )
        bot_wins = all(
            self.player_board[row][col] == 0 or self.bot_shots[row][col]
            for row in range(self.board_size)
            for col in range(self.board_size)
        )
        if player_wins and not self.game_over:
            self.game_over = True
            self.show_game_result("ПОЗДРАВЛЯЕМ! ВЫ ВЫИГРАЛИ!", self.colors['win'])
        elif bot_wins and not self.game_over:
            self.game_over = True
            self.show_game_result("ПРОТИВНИК ВЫИГРАЛ!", self.colors['lose'])

    def restart_game(self):
        self.hide_game_result()
        self.setup_game()
        self.place_ships()
        self.status_label.config(text="Новая игра! Ваш ход!")
        self.bot_canvas.bind('<Button-1>', self.player_shot)
        self.draw_boards()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    game = BattleshipGame()
    game.run()