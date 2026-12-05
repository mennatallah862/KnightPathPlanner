# ==========================================================
# Project: Knight's Shortest Path Planner
# File: main.py
# Description: Interactive Tkinter GUI with live BFS / DFS
# Frontier -> Executing -> Children -> Expanded
# ==========================================================

import tkinter as tk
from tkinter import ttk, messagebox

from board import get_valid_moves
from algorithms import bfs, dfs, bfs_steps, dfs_steps


class KnightPathPlannerApp:

    CELL_SIZE = 80
    BOARD_SIZE = 8
    BOARD_PIXELS = CELL_SIZE * BOARD_SIZE

    def __init__(self, root):

        self.root = root
        self.root.title("Knight's Shortest Path Planner")
        self.root.geometry("1500x950")
        self.root.minsize(1200, 800)

        # --------------------------------------------------
        # Board configuration
        # --------------------------------------------------

        self.start = (0, 0)
        self.goal = (7, 7)
        self.obstacles = set()

        self.mode = tk.StringVar(value="preview")

        self.preview_position = None
        self.preview_moves = set()

        # --------------------------------------------------
        # Search results
        # --------------------------------------------------

        self.active_result = None
        self.active_algorithm = None

        self.comparison_results = {}
        self.comparison_report = ""

        # --------------------------------------------------
        # Live search state
        # --------------------------------------------------

        self.live_generator = None
        self.live_after_id = None

        self.live_search_running = False
        self.live_paused = False

        self.live_algorithm = None

        self.live_current = None
        self.live_discovered = set()
        self.live_expanded = []
        self.live_order = {}

        self.live_frontier = []
        self.live_children = []
        self.live_parent_edges = []

        self.live_event_type = ""
        self.live_step_no = 0

        # --------------------------------------------------
        # Speed and path animation
        # --------------------------------------------------

        self.speed_var = tk.IntVar(value=250)

        self.current_step = 0
        self.current_position = self.start

        self.path_after_id = None
        self.path_playing = False

        # --------------------------------------------------
        # GUI variables
        # --------------------------------------------------

        self.metrics_var = tk.StringVar(
            value="Run BFS or DFS to see the results."
        )

        self.path_progress_var = tk.StringVar(
            value="Path step: 0 / 0"
        )

        self.search_progress_var = tk.StringVar(
            value="Search: Not started"
        )

        self.status_var = tk.StringVar(
            value="Preview mode: select a square to see legal moves."
        )

        # --------------------------------------------------
        # Colors (high contrast, easy to tell apart)
        # --------------------------------------------------

        self.colors = {
            "light": "#F4F1E8",
            "dark": "#CDBBA0",
            "start": "#2E8B57",
            "goal": "#D62828",
            "obstacle": "#2B2B2B",
            "explored": "#4A6FA5",
            "path": "#FFD400",
            "traveled": "#2ECC71",
            "current": "#8E44AD",
            "legal": "#A3E4D7",
            "frontier": "#00B4D8",
            "children": "#FF8C00",
            "edge": "#333333",
            "card_bg": "#FFFFFF",
            "card_border": "#B0B8C4",
            "card_title": "#1F2A44",
            "card_text": "#333333",
            "card_path_bg": "#F3F6FA",
            "card_path": "#0B6E4F"
        }

        # Backgrounds that need white text
        self.dark_fills = {
            self.colors["start"],
            self.colors["goal"],
            self.colors["obstacle"],
            self.colors["explored"],
            self.colors["current"]
        }

        # --------------------------------------------------
        # Build application
        # --------------------------------------------------

        self.build_scrollable_window()
        self.build_interface()
        self.draw_board()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

    # ======================================================
    # Scrollable Window
    # ======================================================

    def build_scrollable_window(self):

        container = ttk.Frame(self.root)
        container.pack(fill="both", expand=True)

        self.scroll_canvas = tk.Canvas(
            container,
            highlightthickness=0,
            borderwidth=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.scroll_canvas.yview
        )

        self.scroll_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")

        self.scroll_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.main_frame = ttk.Frame(
            self.scroll_canvas,
            padding=15
        )

        self.canvas_window = self.scroll_canvas.create_window(
            (0, 0),
            window=self.main_frame,
            anchor="nw"
        )

        self.main_frame.bind(
            "<Configure>",
            self.update_scroll_region
        )

        self.scroll_canvas.bind(
            "<Configure>",
            self.resize_scroll_frame
        )

        self.root.bind_all(
            "<MouseWheel>",
            self.on_mousewheel
        )

    def update_scroll_region(self, event=None):

        self.scroll_canvas.configure(
            scrollregion=self.scroll_canvas.bbox("all")
        )

    def resize_scroll_frame(self, event):

        self.scroll_canvas.itemconfigure(
            self.canvas_window,
            width=event.width
        )

    def on_mousewheel(self, event):

        self.scroll_canvas.yview_scroll(
            int(-event.delta / 120),
            "units"
        )

    # ======================================================
    # Build Interface
    # ======================================================

    def build_interface(self):

        ttk.Label(
            self.main_frame,
            text="Knight's Shortest Path Planner",
            font=("Segoe UI", 22, "bold")
        ).pack(pady=(0, 5))

        ttk.Label(
            self.main_frame,
            text="Live Pathfinding Visualization using BFS and DFS",
            font=("Segoe UI", 11)
        ).pack(pady=(0, 15))

        content = ttk.Frame(self.main_frame)

        content.pack(
            fill="x",
            expand=False
        )

        # ==================================================
        # LEFT SIDE: CHESSBOARD
        # ==================================================

        board_frame = ttk.LabelFrame(
            content,
            text="Chessboard (8 x 8)",
            padding=10
        )

        board_frame.pack(
            side="left",
            fill="both",
            expand=False
        )

        ttk.Label(
            board_frame,
            text="Select a mode, then click a square."
        ).pack(pady=(0, 8))

        self.board_canvas = tk.Canvas(
            board_frame,
            width=self.BOARD_PIXELS + 30,
            height=self.BOARD_PIXELS + 30,
            background="white",
            highlightthickness=1,
            highlightbackground="#777777"
        )

        self.board_canvas.pack(
            pady=5
        )

        self.board_canvas.bind(
            "<Button-1>",
            self.on_board_click
        )

        # ---------------- Board Legend ----------------

        legend_frame = ttk.LabelFrame(
            board_frame,
            text="Board Legend",
            padding=8
        )

        legend_frame.pack(
            fill="x",
            pady=(10, 0)
        )

        legend_items = [
            (self.colors["start"], "Start"),
            (self.colors["goal"], "Goal"),
            (self.colors["obstacle"], "Obstacle"),
            (self.colors["legal"], "Legal Move"),
            (self.colors["frontier"], "Frontier"),
            (self.colors["explored"], "Expanded"),
            (self.colors["current"], "Executing"),
            (self.colors["children"], "New Children"),
            (self.colors["path"], "Final Path")
        ]

        for index, (color, label) in enumerate(legend_items):

            item = ttk.Frame(legend_frame)

            item.grid(
                row=index // 3,
                column=index % 3,
                padx=6,
                pady=4,
                sticky="w"
            )

            tk.Label(
                item,
                text="   ",
                bg=color,
                relief="solid",
                borderwidth=1
            ).pack(side="left")

            ttk.Label(
                item,
                text=label
            ).pack(side="left", padx=4)

        self.build_result_card(board_frame)

        # ==================================================
        # RIGHT SIDE: CONTROLS
        # ==================================================

        control_frame = ttk.Frame(content)

        control_frame.pack(
            side="right",
            fill="y",
            padx=(15, 0)
        )

        # ---------------- Selection Mode ----------------

        mode_frame = ttk.LabelFrame(
            control_frame,
            text="Square Selection",
            padding=10
        )

        mode_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        modes = [
            ("Set Start", "start"),
            ("Set Goal", "goal"),
            ("Add / Remove Obstacle", "obstacle"),
            ("Preview Knight Moves", "preview")
        ]

        for label, value in modes:

            ttk.Radiobutton(
                mode_frame,
                text=label,
                variable=self.mode,
                value=value,
                command=self.update_mode_status
            ).pack(
                anchor="w",
                pady=3
            )

        # ---------------- Search Algorithms ----------------

        search_frame = ttk.LabelFrame(
            control_frame,
            text="Search Algorithms",
            padding=10
        )

        search_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        ttk.Button(
            search_frame,
            text="Start Live BFS",
            command=lambda: self.run_live_search("BFS")
        ).pack(fill="x", pady=3)

        ttk.Button(
            search_frame,
            text="Start Live DFS",
            command=lambda: self.run_live_search("DFS")
        ).pack(fill="x", pady=3)

        ttk.Button(
            search_frame,
            text="Compare BFS vs DFS",
            command=self.compare_algorithms
        ).pack(fill="x", pady=3)

        # ---------------- Comparison Paths ----------------

        compare_frame = ttk.LabelFrame(
            control_frame,
            text="Display Compared Path",
            padding=10
        )

        compare_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        self.show_bfs_button = ttk.Button(
            compare_frame,
            text="Show BFS Path",
            command=lambda: self.show_comparison_path("BFS"),
            state="disabled"
        )

        self.show_bfs_button.pack(fill="x", pady=3)

        self.show_dfs_button = ttk.Button(
            compare_frame,
            text="Show DFS Path",
            command=lambda: self.show_comparison_path("DFS"),
            state="disabled"
        )

        self.show_dfs_button.pack(fill="x", pady=3)

        # ---------------- Live Search Controls ----------------

        live_frame = ttk.LabelFrame(
            control_frame,
            text="Live Search Controls",
            padding=10
        )

        live_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        ttk.Label(
            live_frame,
            textvariable=self.search_progress_var,
            wraplength=330
        ).pack(
            anchor="w",
            pady=(0, 6)
        )

        ttk.Button(
            live_frame,
            text="Pause Search",
            command=self.pause_live_search
        ).pack(fill="x", pady=3)

        ttk.Button(
            live_frame,
            text="Resume Search",
            command=self.resume_live_search
        ).pack(fill="x", pady=3)

        ttk.Button(
            live_frame,
            text="Next Search Event",
            command=self.next_search_event
        ).pack(fill="x", pady=3)

        ttk.Button(
            live_frame,
            text="Stop Search",
            command=self.stop_live_search
        ).pack(fill="x", pady=3)

        ttk.Label(
            live_frame,
            text="Delay between events (milliseconds)"
        ).pack(
            anchor="w",
            pady=(8, 0)
        )

        tk.Scale(
            live_frame,
            variable=self.speed_var,
            from_=50,
            to=1000,
            resolution=50,
            orient="horizontal",
            length=260
        ).pack(fill="x")

        # ---------------- Path Visualization ----------------

        path_frame = ttk.LabelFrame(
            control_frame,
            text="Path Visualization",
            padding=10
        )

        path_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        ttk.Label(
            path_frame,
            textvariable=self.path_progress_var
        ).pack(pady=5)

        ttk.Button(
            path_frame,
            text="Step Forward",
            command=self.step_forward
        ).pack(fill="x", pady=3)

        ttk.Button(
            path_frame,
            text="Auto Play Path",
            command=self.start_auto_play
        ).pack(fill="x", pady=3)

        ttk.Button(
            path_frame,
            text="Stop Path Animation",
            command=self.stop_auto_play
        ).pack(fill="x", pady=3)

        # ---------------- Board Controls ----------------

        board_controls = ttk.LabelFrame(
            control_frame,
            text="Board Controls",
            padding=10
        )

        board_controls.pack(
            fill="x",
            pady=(0, 10)
        )

        ttk.Button(
            board_controls,
            text="Clear Obstacles",
            command=self.clear_obstacles
        ).pack(fill="x", pady=3)

        ttk.Button(
            board_controls,
            text="Reset Board",
            command=self.reset_board
        ).pack(fill="x", pady=3)

        # ---------------- Results ----------------

        results_frame = ttk.LabelFrame(
            control_frame,
            text="Results and Statistics",
            padding=10
        )

        results_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        tk.Label(
            results_frame,
            textvariable=self.metrics_var,
            justify="left",
            anchor="nw",
            bg="#F3F4F6",
            fg="#222222",
            padx=10,
            pady=10,
            font=("Segoe UI", 9),
            wraplength=330
        ).pack(
            fill="both",
            expand=True
        )

        # ==================================================
        # BOTTOM: SEARCH TRACE TABLE (all tried steps)
        # ==================================================

        table_frame = ttk.LabelFrame(
            self.main_frame,
            text="Search Trace (every step the algorithm tried)",
            padding=8
        )

        table_frame.pack(
            fill="x",
            pady=(12, 0)
        )

        columns = (
            "step",
            "event",
            "node",
            "children",
            "frontier",
            "expanded"
        )

        headings = {
            "step": "#",
            "event": "Event",
            "node": "Node",
            "children": "New Children",
            "frontier": "Frontier",
            "expanded": "Expanded"
        }

        widths = {
            "step": 50,
            "event": 100,
            "node": 70,
            "children": 330,
            "frontier": 420,
            "expanded": 420
        }

        self.trace_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8
        )

        for column in columns:

            self.trace_table.heading(
                column,
                text=headings[column],
                anchor="w"
            )

            self.trace_table.column(
                column,
                width=widths[column],
                anchor="w",
                stretch=False
            )

        trace_scroll_y = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.trace_table.yview
        )

        trace_scroll_x = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.trace_table.xview
        )

        self.trace_table.configure(
            yscrollcommand=trace_scroll_y.set,
            xscrollcommand=trace_scroll_x.set
        )

        self.trace_table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        trace_scroll_y.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        trace_scroll_x.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.columnconfigure(0, weight=1)

        # ---------------- Status Bar ----------------

        tk.Label(
            self.main_frame,
            textvariable=self.status_var,
            anchor="w",
            font=("Segoe UI", 10),
            padx=10,
            pady=9,
            bg="#E8EDF2",
            fg="#263445"
        ).pack(
            fill="x",
            pady=(12, 0)
        )

    # ======================================================
    # Coordinate Formatting
    # ======================================================

    @staticmethod
    def format_position(position):

        if position is None:
            return "None"

        row, col = position

        return f"{chr(ord('A') + col)}{8 - row}"

    @classmethod
    def format_positions(cls, positions, limit=18):

        positions = list(positions)

        if not positions:
            return "None"

        displayed = [
            cls.format_position(position)
            for position in positions[:limit]
        ]

        result = ", ".join(displayed)

        if len(positions) > limit:
            result += f", ... (+{len(positions) - limit})"

        return result

    # ======================================================
    # Canvas Coordinate Helpers
    # ======================================================

    def square_center(self, position):

        row, col = position

        x = col * self.CELL_SIZE + self.CELL_SIZE / 2
        y = row * self.CELL_SIZE + self.CELL_SIZE / 2

        return x, y

    def on_board_click(self, event):

        col = int(event.x // self.CELL_SIZE)
        row = int(event.y // self.CELL_SIZE)

        if not (0 <= row < 8 and 0 <= col < 8):
            return

        self.on_square_click((row, col))

    # ======================================================
    # Draw Board
    # ======================================================

    def draw_board(self):

        canvas = self.board_canvas
        canvas.delete("all")

        path = []

        if self.active_result and self.active_result.get("found"):
            path = self.active_result.get("path", [])

        path_set = set(path)

        traveled = (
            set(path[:self.current_step + 1])
            if path and self.current_step > 0
            else set()
        )

        expanded_set = set(self.live_expanded)
        frontier_set = set(self.live_frontier)
        children_set = set(self.live_children)

        show_knight_on_path = (
            bool(path)
            and self.current_step > 0
        )

        # --------------------------------------------------
        # Search tree edges (under the squares)
        # --------------------------------------------------

        for edge in self.live_parent_edges:

            try:
                parent, child = edge
            except (TypeError, ValueError):
                continue

            if parent is None or child is None:
                continue

            x1, y1 = self.square_center(parent)
            x2, y2 = self.square_center(child)

            canvas.create_line(
                x1, y1, x2, y2,
                fill=self.colors["edge"],
                width=2,
                dash=(3, 2)
            )

        # --------------------------------------------------
        # Squares
        # --------------------------------------------------

        for row in range(8):

            for col in range(8):

                position = (row, col)

                x1 = col * self.CELL_SIZE
                y1 = row * self.CELL_SIZE
                x2 = x1 + self.CELL_SIZE
                y2 = y1 + self.CELL_SIZE

                background, label = self._square_style(
                    position,
                    path_set,
                    traveled,
                    expanded_set,
                    frontier_set,
                    children_set,
                    show_knight_on_path
                )

                if background in self.dark_fills:
                    foreground = "white"
                else:
                    foreground = "#111111"

                canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=background,
                    outline="#555555",
                    width=1
                )

                if label:

                    canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text=label,
                        fill=foreground,
                        font=("Segoe UI Symbol", 18, "bold"),
                        justify="center"
                    )

                # Exploration order badge (corner only)

                if (
                    position in self.live_order
                    and position != self.live_current
                    and position not in self.obstacles
                ):

                    canvas.create_text(
                        x2 - 6,
                        y1 + 6,
                        text=str(self.live_order[position]),
                        fill="#111111",
                        font=("Segoe UI", 10, "bold"),
                        anchor="ne"
                    )

        # --------------------------------------------------
        # Final path line (after squares, so it stays visible)
        # Shows steps up to the current animation step
        # --------------------------------------------------

        if len(path) > 1:

            if self.current_step > 0:
                visible_steps = min(
                    self.current_step,
                    len(path) - 1
                )
            else:
                visible_steps = len(path) - 1

            for index in range(visible_steps):

                x1, y1 = self.square_center(path[index])
                x2, y2 = self.square_center(path[index + 1])

                canvas.create_line(
                    x1, y1, x2, y2,
                    fill="#B8860B",
                    width=5,
                    arrow=tk.LAST,
                    arrowshape=(14, 17, 6)
                )

        # --------------------------------------------------
        # Result card (BFS / DFS summary under the board)
        # --------------------------------------------------

        self.update_result_card()

        # --------------------------------------------------
        # Coordinate labels
        # --------------------------------------------------

        for col, letter in enumerate("ABCDEFGH"):

            canvas.create_text(
                col * self.CELL_SIZE + self.CELL_SIZE / 2,
                self.BOARD_PIXELS + 15,
                text=letter,
                font=("Segoe UI", 11, "bold")
            )

        for row in range(8):

            canvas.create_text(
                self.BOARD_PIXELS + 15,
                row * self.CELL_SIZE + self.CELL_SIZE / 2,
                text=str(8 - row),
                font=("Segoe UI", 11, "bold")
            )

    # ======================================================
    # Square Style (returns background and label)
    # ======================================================

    def _square_style(
        self,
        position,
        path_set,
        traveled,
        expanded_set,
        frontier_set,
        children_set,
        show_knight_on_path
    ):

        row, col = position

        if (row + col) % 2 == 0:
            background = self.colors["light"]
        else:
            background = self.colors["dark"]

        marker = ""

        if position == self.start:
            marker = "S"
        elif position == self.goal:
            marker = "G"

        # 1. Obstacle

        if position in self.obstacles:
            return self.colors["obstacle"], "■"

        # 2. Currently executing

        if position == self.live_current:

            label = "♞" + (f"\n{marker}" if marker else "")

            return self.colors["current"], label

        # 3. Knight during path animation

        if show_knight_on_path and position == self.current_position:

            label = "♞" + (f"\n{marker}" if marker else "")

            return self.colors["current"], label

        # 4. Start and Goal

        if position == self.start:
            return self.colors["start"], "S"

        if position == self.goal:
            return self.colors["goal"], "G"

        # 5. Final path

        if position in path_set:

            if position in traveled:
                background = self.colors["traveled"]
            else:
                background = self.colors["path"]

            return background, marker

        # 6. New children

        if position in children_set:

            return self.colors["children"], marker or "+"

        # 7. Expanded

        if position in expanded_set:

            return self.colors["explored"], marker

        # 8. Frontier

        if position in frontier_set:

            return self.colors["frontier"], marker or "•"

        # 9. Preview mode

        if self.mode.get() == "preview":

            if position == self.preview_position:

                label = "♞" + (f"\n{marker}" if marker else "")

                return self.colors["current"], label

            if position in self.preview_moves:

                return self.colors["legal"], marker or "•"

        # 10. Default

        return background, marker

    # ======================================================
    # Result Card (under the board)
    # ======================================================

    def build_result_card(self, parent):

        bg = self.colors["card_bg"]

        self.result_card = tk.Frame(
            parent,
            bg=bg,
            highlightbackground=self.colors["card_border"],
            highlightthickness=1,
            padx=16,
            pady=12
        )

        self.result_card.pack(fill="x", pady=(12, 0))

        self.card_title = tk.Label(
            self.result_card, bg=bg,
            fg=self.colors["card_title"],
            font=("Segoe UI", 12, "bold"),
            anchor="e", justify="right"
        )
        self.card_title.pack(fill="x")

        self.card_moves = tk.Label(
            self.result_card, bg=bg,
            fg=self.colors["card_text"],
            font=("Segoe UI", 10),
            anchor="e", justify="right"
        )
        self.card_moves.pack(fill="x", pady=(4, 0))

        self.card_expanded = tk.Label(
            self.result_card, bg=bg,
            fg=self.colors["card_text"],
            font=("Segoe UI", 10),
            anchor="e", justify="right"
        )
        self.card_expanded.pack(fill="x")

        self.card_step = tk.Label(
            self.result_card, bg=bg,
            fg=self.colors["card_text"],
            font=("Segoe UI", 10),
            anchor="e", justify="right"
        )
        self.card_step.pack(fill="x", pady=(4, 0))

        self.card_path = tk.Label(
            self.result_card,
            bg=self.colors["card_path_bg"],
            fg=self.colors["card_path"],
            font=("Segoe UI", 11, "bold"),
            wraplength=560,
            justify="center",
            padx=10, pady=10
        )
        self.card_path.pack(fill="x", pady=(10, 0))

    def update_result_card(self):

        result = self.active_result

        if not result:

            self.card_title.config(text="لم يتم تشغيل بحث بعد")
            self.card_moves.config(text="")
            self.card_expanded.config(text="")
            self.card_step.config(text="")
            self.card_path.config(text="")
            return

        name = result["algorithm"]

        if not result["found"]:

            self.card_title.config(text=f"{name} لم يعثر على مسار")
            self.card_moves.config(text="")
            self.card_expanded.config(
                text=f"العقد الموسّعة: {result['explored_count']}"
            )
            self.card_step.config(text="")
            self.card_path.config(text="")
            return

        path = result["path"]
        total = result["path_length"]
        step = min(self.current_step, total)

        def lower_name(position):
            row, col = position
            return f"{chr(ord('a') + col)}{8 - row}"

        chain = " ← ".join(
            lower_name(position) for position in reversed(path)
        )

        self.card_title.config(
            text=f"{name} عثر على مسار باستخدام"
        )
        self.card_moves.config(text=f"عدد الحركات: {total}")
        self.card_expanded.config(
            text=f"العقد الموسّعة: {result['explored_count']}"
        )
        self.card_step.config(
            text=f"{lower_name(self.current_position)} • "
                 f"الخطوة المعروضة: {step} من {total}"
        )
        self.card_path.config(text=chain)

    # ======================================================
    # Cancel Live Search
    # ======================================================

    def cancel_live_search(self):

        if self.live_after_id is not None:

            try:
                self.root.after_cancel(self.live_after_id)
            except tk.TclError:
                pass

        self.live_after_id = None
        self.live_generator = None

        self.live_search_running = False
        self.live_paused = False

    # ======================================================
    # Reset Live Monitor and Trace Table
    # ======================================================

    def reset_live_monitor(self):

        self.live_current = None
        self.live_discovered = set()
        self.live_expanded = []
        self.live_order = {}

        self.live_frontier = []
        self.live_children = []
        self.live_parent_edges = []

        self.live_event_type = ""
        self.live_step_no = 0

        for item in self.trace_table.get_children():
            self.trace_table.delete(item)

    # ======================================================
    # Clear Search Data
    # ======================================================

    def clear_search(self):

        self.cancel_live_search()

        self.stop_auto_play(
            update_status=False
        )

        self.active_result = None
        self.active_algorithm = None

        self.comparison_results = {}
        self.comparison_report = ""

        self.reset_live_monitor()

        self.current_step = 0
        self.current_position = self.start

        self.show_bfs_button.configure(state="disabled")
        self.show_dfs_button.configure(state="disabled")

        self.metrics_var.set(
            "Run BFS or DFS to see the results."
        )

        self.path_progress_var.set(
            "Path step: 0 / 0"
        )

        self.search_progress_var.set(
            "Search: Not started"
        )

        self.draw_board()

    # ======================================================
    # Selection Modes
    # ======================================================

    def update_mode_status(self):

        self.clear_search()

        mode = self.mode.get()

        self.preview_position = None
        self.preview_moves = set()

        if mode == "preview":

            self.status_var.set(
                "Preview mode: click a square to see its legal moves."
            )

        else:

            messages = {
                "start": "Click a square to set the starting position.",
                "goal": "Click a square to set the destination.",
                "obstacle": "Click squares to add or remove obstacles."
            }

            self.status_var.set(messages[mode])

        self.draw_board()

    # ======================================================
    # Square Click Handling
    # ======================================================

    def on_square_click(self, position):

        mode = self.mode.get()

        # Preview legal moves

        if mode == "preview":

            if position in self.obstacles:

                self.status_var.set(
                    "This square contains an obstacle."
                )

                return

            self.clear_search()

            self.preview_position = position

            self.preview_moves = set(
                get_valid_moves(
                    position,
                    self.obstacles
                )
            )

            self.status_var.set(
                f"Selected {self.format_position(position)}. "
                f"{len(self.preview_moves)} legal moves available."
            )

            self.draw_board()
            return

        # Set Start

        if mode == "start":

            if position in self.obstacles:

                self.status_var.set(
                    "Cannot place Start on an obstacle."
                )

                return

            self.clear_search()

            self.start = position
            self.current_position = position

            self.status_var.set(
                f"Start set to {self.format_position(position)}."
            )

        # Set Goal

        elif mode == "goal":

            if position in self.obstacles:

                self.status_var.set(
                    "Cannot place Goal on an obstacle."
                )

                return

            self.clear_search()

            self.goal = position

            self.status_var.set(
                f"Goal set to {self.format_position(position)}."
            )

        # Obstacles

        elif mode == "obstacle":

            if position == self.start or position == self.goal:

                self.status_var.set(
                    "Cannot place an obstacle on Start or Goal."
                )

                return

            self.clear_search()

            if position in self.obstacles:

                self.obstacles.remove(position)
                message = "Obstacle removed."

            else:

                self.obstacles.add(position)
                message = "Obstacle added."

            self.status_var.set(
                f"{message} Square: {self.format_position(position)}"
            )

        self.draw_board()

    # ======================================================
    # Start Live BFS or DFS
    # ======================================================

    def run_live_search(self, algorithm_name):

        self.clear_search()

        self.preview_position = None
        self.preview_moves = set()

        self.live_algorithm = algorithm_name

        try:

            if algorithm_name == "BFS":

                self.live_generator = bfs_steps(
                    self.start,
                    self.goal,
                    self.obstacles
                )

            else:

                self.live_generator = dfs_steps(
                    self.start,
                    self.goal,
                    self.obstacles
                )

        except ValueError as error:

            messagebox.showerror(
                "Input Error",
                str(error)
            )

            return

        self.live_search_running = True
        self.live_paused = False

        self.status_var.set(
            f"{algorithm_name} live search started."
        )

        structure = (
            "Queue (FIFO)"
            if algorithm_name == "BFS"
            else "Stack (LIFO)"
        )

        self.metrics_var.set(
            f"Algorithm: {algorithm_name}\n\n"
            f"Data Structure: {structure}\n\n"
            "Status: Searching..."
        )

        self.advance_live_search()

    # ======================================================
    # Normalize Helpers
    # ======================================================

    @staticmethod
    def normalize_positions(value):

        if value is None:
            return []

        if isinstance(value, dict):
            return list(value.keys())

        try:
            return list(value)
        except TypeError:
            return []

    @staticmethod
    def normalize_edges(value):

        if value is None:
            return []

        edges = []

        if isinstance(value, dict):

            for child, parent in value.items():

                if parent is not None:
                    edges.append((parent, child))

            return edges

        try:

            for edge in value:

                if isinstance(edge, (tuple, list)) and len(edge) == 2:
                    edges.append((edge[0], edge[1]))

        except TypeError:
            pass

        return edges

    # ======================================================
    # Add One Row to the Trace Table
    # ======================================================

    def add_trace_row(self, event_type, node):

        self.live_step_no += 1

        event_names = {
            "execute": "Execute",
            "children": "Children",
            "expanded": "Expanded"
        }

        self.trace_table.insert(
            "",
            "end",
            values=(
                self.live_step_no,
                event_names.get(event_type, event_type),
                self.format_position(node),
                self.format_positions(self.live_children, limit=20),
                self.format_positions(self.live_frontier, limit=40),
                self.format_positions(self.live_expanded, limit=40)
            )
        )

        rows = self.trace_table.get_children()

        if rows:
            self.trace_table.see(rows[-1])

    # ======================================================
    # Process One Live Search Event
    # ======================================================

    def advance_live_search(
        self,
        auto_schedule=True,
        allow_paused=False
    ):

        self.live_after_id = None

        if self.live_generator is None:
            return

        if self.live_paused and not allow_paused:
            return

        try:

            event = next(self.live_generator)

        except StopIteration:

            self.cancel_live_search()
            return

        except ValueError as error:

            self.cancel_live_search()

            messagebox.showerror(
                "Search Error",
                str(error)
            )

            return

        event_type = event.get("type", "")

        self.live_event_type = event_type

        # Executing node

        if "executing" in event:
            self.live_current = event.get("executing")

        elif "current" in event:
            self.live_current = event.get("current")

        # Discovered

        if "discovered" in event:

            self.live_discovered = set(
                self.normalize_positions(
                    event.get("discovered")
                )
            )

        # Expanded

        if "expanded" in event:

            self.live_expanded = self.normalize_positions(
                event.get("expanded")
            )

        # Exploration order

        if "expansion_order" in event:

            self.live_order = dict(
                event.get("expansion_order") or {}
            )

        # Frontier

        if "frontier" in event:

            self.live_frontier = self.normalize_positions(
                event.get("frontier")
            )

        # Children

        if "children" in event:

            self.live_children = self.normalize_positions(
                event.get("children")
            )

        elif event_type != "children":

            self.live_children = []

        # Parent edges

        if "parent_edges" in event:

            self.live_parent_edges = self.normalize_edges(
                event.get("parent_edges")
            )

        # Search finished

        if event_type == "done":

            result = event.get("result")

            if result is not None:
                self.finish_live_search(result)
            else:
                self.cancel_live_search()

            return

        # Update trace table, board and status

        self.add_trace_row(
            event_type,
            event.get("current")
        )

        self.update_live_statistics()
        self.draw_board()

        current_text = self.format_position(
            self.live_current
        )

        if event_type == "execute":

            self.status_var.set(
                f"{self.live_algorithm}: executing {current_text}"
            )

        elif event_type == "children":

            self.status_var.set(
                f"{self.live_algorithm}: discovered children "
                f"of {current_text}"
            )

        elif event_type == "expanded":

            self.status_var.set(
                f"{self.live_algorithm}: {current_text} moved to Expanded"
            )

        else:

            self.status_var.set(
                f"{self.live_algorithm}: {event_type}"
            )

        # Schedule next event

        if auto_schedule and not self.live_paused:

            self.live_after_id = self.root.after(
                self.speed_var.get(),
                self.advance_live_search
            )

    # ======================================================
    # Live Search Statistics
    # ======================================================

    def update_live_statistics(self):

        algorithm = self.live_algorithm

        expanded_count = len(self.live_expanded)
        discovered_count = len(self.live_discovered)
        frontier_count = len(self.live_frontier)

        structure = (
            "Queue (FIFO)"
            if algorithm == "BFS"
            else "Stack (LIFO)"
        )

        report = (
            f"Algorithm: {algorithm}\n\n"
            f"Data Structure: {structure}\n\n"
            "Status: Searching...\n\n"
            f"Current Square: "
            f"{self.format_position(self.live_current)}\n\n"
            f"Expanded Nodes: {expanded_count}\n\n"
            f"Discovered Nodes: {discovered_count}\n\n"
            f"Frontier Size: {frontier_count}"
        )

        self.metrics_var.set(report)

        self.search_progress_var.set(
            f"Expanded: {expanded_count} | "
            f"Discovered: {discovered_count} | "
            f"Frontier: {frontier_count}"
        )

    # ======================================================
    # Finish Live Search
    # ======================================================

    def finish_live_search(self, result):

        self.live_generator = None
        self.live_after_id = None

        self.live_search_running = False
        self.live_paused = False

        self.live_current = None
        self.live_children = []

        self.active_result = result
        self.active_algorithm = result["algorithm"]

        self.current_step = 0
        self.current_position = self.start

        self.show_single_result(result)

        self.update_path_progress()
        self.draw_board()

        if result["found"]:

            self.status_var.set(
                f"{result['algorithm']} finished. "
                f"Path found in {result['path_length']} moves."
            )

        else:

            self.status_var.set(
                f"{result['algorithm']} finished. No path found."
            )

        self.search_progress_var.set(
            f"Search completed | "
            f"Expanded: {result['explored_count']}"
        )

    # ======================================================
    # Pause / Resume / Next / Stop
    # ======================================================

    def pause_live_search(self):

        if self.live_generator is None:

            self.status_var.set(
                "There is no active live search."
            )

            return

        if self.live_paused:
            return

        if self.live_after_id is not None:

            self.root.after_cancel(
                self.live_after_id
            )

            self.live_after_id = None

        self.live_paused = True

        self.status_var.set(
            "Live search paused. Resume or advance manually."
        )

    def resume_live_search(self):

        if self.live_generator is None:

            self.status_var.set(
                "There is no active search to resume."
            )

            return

        if not self.live_paused:
            return

        self.live_paused = False

        self.status_var.set(
            "Live search resumed."
        )

        self.live_after_id = self.root.after(
            0,
            self.advance_live_search
        )

    def next_search_event(self):

        if self.live_generator is None:

            self.status_var.set(
                "Start a live search first."
            )

            return

        if self.live_after_id is not None:

            self.root.after_cancel(
                self.live_after_id
            )

            self.live_after_id = None

        self.live_paused = True

        self.advance_live_search(
            auto_schedule=False,
            allow_paused=True
        )

        if self.live_generator is not None:

            self.status_var.set(
                "One search event displayed. "
                "Press Next Search Event or Resume."
            )

    def stop_live_search(self):

        if self.live_generator is None:

            self.status_var.set(
                "No active search to stop."
            )

            return

        expanded_count = len(self.live_expanded)

        self.cancel_live_search()

        self.live_current = None
        self.live_children = []

        self.search_progress_var.set(
            f"Stopped | Expanded: {expanded_count}"
        )

        self.metrics_var.set(
            f"Algorithm: {self.live_algorithm}\n\n"
            "Status: Stopped by user\n\n"
            f"Expanded Nodes: {expanded_count}\n\n"
            f"Discovered Nodes: {len(self.live_discovered)}"
        )

        self.status_var.set(
            "Live search stopped. Partial exploration is displayed."
        )

        self.draw_board()

    # ======================================================
    # Compare BFS and DFS
    # ======================================================

    def compare_algorithms(self):

        self.clear_search()

        self.preview_position = None
        self.preview_moves = set()

        try:

            bfs_result = bfs(
                self.start,
                self.goal,
                self.obstacles
            )

            dfs_result = dfs(
                self.start,
                self.goal,
                self.obstacles
            )

        except ValueError as error:

            messagebox.showerror(
                "Input Error",
                str(error)
            )

            return

        self.comparison_results = {
            "BFS": bfs_result,
            "DFS": dfs_result
        }

        self.show_bfs_button.configure(state="normal")
        self.show_dfs_button.configure(state="normal")

        def format_result(name, result):

            path_length = (
                f"{result['path_length']} moves"
                if result["found"]
                else "No path"
            )

            return (
                f"{name}\n"
                f"Status: {'Found' if result['found'] else 'Not Found'}\n"
                f"Path Length: {path_length}\n"
                f"Expanded Nodes: {result['explored_count']}\n"
                f"Execution Time: "
                f"{result['execution_time']:.4f} ms"
            )

        self.comparison_report = (
            "COMPARISON RESULTS\n\n"
            + format_result("BFS", bfs_result)
            + "\n\n"
            + format_result("DFS", dfs_result)
            + "\n\nChoose which path to display."
        )

        self.show_comparison_path("BFS")

        self.metrics_var.set(
            self.comparison_report
        )

        self.status_var.set(
            "Comparison completed. BFS path is displayed."
        )

    # ======================================================
    # Display BFS or DFS Comparison Path
    # ======================================================

    def show_comparison_path(self, algorithm_name):

        if algorithm_name not in self.comparison_results:
            return

        self.stop_auto_play(
            update_status=False
        )

        result = self.comparison_results[algorithm_name]

        self.active_result = result
        self.active_algorithm = algorithm_name

        self.reset_live_monitor()

        self.live_expanded = list(
            result.get("explored", [])
        )

        self.live_order = {
            position: index + 1
            for index, position in enumerate(self.live_expanded)
        }

        self.live_discovered = set(
            self.live_expanded
        )

        self.current_step = 0
        self.current_position = self.start

        self.update_path_progress()
        self.draw_board()

        self.metrics_var.set(
            self.comparison_report or self.format_result(result)
        )

        self.status_var.set(
            f"Displaying {algorithm_name} path. "
            "Use Step Forward or Auto Play."
        )

    # ======================================================
    # Result Formatting
    # ======================================================

    @staticmethod
    def format_result(result):

        if result["found"]:

            path_status = "Path Found"
            moves = str(result["path_length"])

        else:

            path_status = "No Path Found"
            moves = "N/A"

        return (
            f"Algorithm: {result['algorithm']}\n\n"
            f"Status: {path_status}\n\n"
            f"Path Length: {moves} moves\n\n"
            f"Expanded Nodes: {result['explored_count']}\n\n"
            f"Execution Time: "
            f"{result['execution_time']:.4f} ms"
        )

    def show_single_result(self, result):

        self.metrics_var.set(
            self.format_result(result)
        )

    # ======================================================
    # Path Progress
    # ======================================================

    def update_path_progress(self):

        if not self.active_result:

            self.path_progress_var.set(
                "Path step: 0 / 0"
            )

            return

        total = self.active_result["path_length"]

        if total is None:

            self.path_progress_var.set(
                "No path available"
            )

        else:

            self.path_progress_var.set(
                f"Path step: {self.current_step} / {total}"
            )

    # ======================================================
    # Step Forward
    # ======================================================

    def step_forward(self):

        if (
            not self.active_result
            or not self.active_result["found"]
        ):

            self.status_var.set(
                "Run a search first to generate a path."
            )

            return

        path = self.active_result["path"]

        total_moves = len(path) - 1

        if self.current_step >= total_moves:

            self.status_var.set(
                "The Knight has reached the Goal."
            )

            return

        self.current_step += 1

        self.current_position = path[self.current_step]

        self.update_path_progress()
        self.draw_board()

        self.status_var.set(
            f"Move {self.current_step}/{total_moves}: "
            f"{self.format_position(self.current_position)}"
        )

    # ======================================================
    # Auto Play Path
    # ======================================================

    def start_auto_play(self):

        if (
            not self.active_result
            or not self.active_result["found"]
        ):

            self.status_var.set(
                "Run BFS or DFS first."
            )

            return

        self.stop_auto_play(
            update_status=False
        )

        path = self.active_result["path"]

        if self.current_step >= len(path) - 1:

            self.current_step = 0
            self.current_position = self.start

            self.update_path_progress()
            self.draw_board()

        self.path_playing = True

        self.animate_path()

    def animate_path(self):

        if not self.path_playing:
            return

        path = self.active_result["path"]

        if self.current_step >= len(path) - 1:

            self.path_playing = False
            self.path_after_id = None

            self.status_var.set(
                "Path animation completed. Goal reached."
            )

            return

        self.step_forward()

        if self.current_step < len(path) - 1:

            self.path_after_id = self.root.after(
                500,
                self.animate_path
            )

        else:

            self.path_playing = False
            self.path_after_id = None

            self.status_var.set(
                "Path animation completed. Goal reached."
            )

    def stop_auto_play(self, update_status=True):

        was_playing = self.path_playing

        if self.path_after_id is not None:

            try:
                self.root.after_cancel(self.path_after_id)
            except tk.TclError:
                pass

            self.path_after_id = None

        self.path_playing = False

        if was_playing and update_status:

            self.status_var.set(
                "Path animation stopped."
            )

    # ======================================================
    # Board Controls
    # ======================================================

    def clear_obstacles(self):

        self.clear_search()

        self.obstacles.clear()

        self.preview_position = None
        self.preview_moves = set()

        self.status_var.set(
            "All obstacles have been removed."
        )

        self.draw_board()

    def reset_board(self):

        self.clear_search()

        self.start = (0, 0)
        self.goal = (7, 7)

        self.obstacles.clear()

        self.mode.set("preview")

        self.preview_position = None
        self.preview_moves = set()

        self.current_position = self.start

        self.status_var.set(
            "Board reset. Select a square to preview Knight moves."
        )

        self.draw_board()

    # ======================================================
    # Close Application Safely
    # ======================================================

    def close_application(self):

        self.cancel_live_search()

        self.stop_auto_play(
            update_status=False
        )

        self.root.destroy()


# ==========================================================
# Main
# ==========================================================

def main():

    root = tk.Tk()

    KnightPathPlannerApp(root)

    root.mainloop()


if __name__ == "__main__":

    main()