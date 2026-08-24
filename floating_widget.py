"""
Floating Widget for Antigravity Token Monitor
A modern, dark-themed, frameless, draggable floating pill widget built with Tkinter.
"""

import sys
import os
import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable
from token_engine import TokenEngine, TokenStats


def format_number(n: int) -> str:
    """Format token count in human readable format (e.g. 1.2k, 183.4k, 1.05M)."""
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    elif n >= 1_000:
        return f"{n / 1_000:.1f}k"
    else:
        return str(n)


class FloatingTokenWidget:
    # Color palette (Modern Dark Theme)
    BG_COLOR = "#18181b"  # Deep dark zinc
    BG_CARD = "#27272a"   # Card background
    BORDER_COLOR = "#3f3f46"
    TEXT_PRIMARY = "#f4f4f5"
    TEXT_MUTED = "#a1a1aa"
    TEXT_SUBTLE = "#71717a"

    # Status indicator colors
    COLOR_GREEN = "#22c55e"
    COLOR_ORANGE = "#eab308"
    COLOR_RED = "#ef4444"
    COLOR_BLUE = "#3b82f6"

    def __init__(
        self,
        engine: Optional[TokenEngine] = None,
        refresh_interval_ms: int = 1500,
        always_on_top: bool = True,
        initial_alpha: float = 0.92,
    ):
        self.engine = engine or TokenEngine()
        self.refresh_interval_ms = refresh_interval_ms
        self.is_expanded = False
        self.always_on_top = always_on_top
        self.alpha = initial_alpha
        self.is_pinned = False

        # Dragging coordinates
        self.drag_start_x = 0
        self.drag_start_y = 0

        # Initialize Tkinter root window
        self.root = tk.Tk()
        self.root.title("Antigravity Token Monitor")
        self.root.overrideredirect(True)  # Frameless
        self.root.attributes("-topmost", self.always_on_top)
        self.root.attributes("-alpha", self.alpha)
        self.root.configure(bg=self.BORDER_COLOR)

        # Position at top right of screen
        screen_w = self.root.winfo_screenwidth()
        init_x = max(50, screen_w - 320)
        init_y = 60
        self.root.geometry(f"+{init_x}+{init_y}")

        self._build_ui()
        self._bind_events()
        self._create_context_menu()

        # Start periodic update
        self.current_stats: Optional[TokenStats] = None
        self.update_token_data()

    def _build_ui(self):
        # Outer border frame
        self.outer_frame = tk.Frame(self.root, bg=self.BORDER_COLOR, padx=1, pady=1)
        self.outer_frame.pack(fill="both", expand=True)

        # Main inner container
        self.main_container = tk.Frame(self.outer_frame, bg=self.BG_COLOR)
        self.main_container.pack(fill="both", expand=True)

        # Top Bar (Pill Header)
        self.header_frame = tk.Frame(self.main_container, bg=self.BG_COLOR, padx=10, pady=6)
        self.header_frame.pack(fill="x")

        # Status Light (Canvas Circle)
        self.status_canvas = tk.Canvas(
            self.header_frame,
            width=12,
            height=12,
            bg=self.BG_COLOR,
            highlightthickness=0,
        )
        self.status_canvas.pack(side="left", padx=(0, 6))
        self.status_dot = self.status_canvas.create_oval(
            2, 2, 10, 10, fill=self.COLOR_GREEN, outline=""
        )

        # Main Pill Text (e.g. 183.4k / 1.0M (17.5%))
        self.pill_label = tk.Label(
            self.header_frame,
            text="AGY Context: Connecting...",
            font=("Segoe UI", 9, "bold"),
            fg=self.TEXT_PRIMARY,
            bg=self.BG_COLOR,
        )
        self.pill_label.pack(side="left", padx=2)

        # Toggle Expand Button
        self.toggle_btn = tk.Label(
            self.header_frame,
            text="▾",
            font=("Segoe UI", 10, "bold"),
            fg=self.TEXT_MUTED,
            bg=self.BG_COLOR,
            cursor="hand2",
        )
        self.toggle_btn.pack(side="right", padx=(4, 0))

        # Details Frame (Expanded Card)
        self.details_frame = tk.Frame(
            self.main_container, bg=self.BG_CARD, padx=12, pady=10
        )

        # 1. Model & Turn Info Row
        self.model_label = tk.Label(
            self.details_frame,
            text="Model: --",
            font=("Segoe UI", 8, "bold"),
            fg=self.COLOR_BLUE,
            bg=self.BG_CARD,
            anchor="w",
        )
        self.model_label.pack(fill="x", pady=(0, 2))

        self.conv_label = tk.Label(
            self.details_frame,
            text="Session: --",
            font=("Consolas", 7),
            fg=self.TEXT_SUBTLE,
            bg=self.BG_CARD,
            anchor="w",
        )
        self.conv_label.pack(fill="x", pady=(0, 6))

        # 2. Progress Bar
        self.progress_canvas = tk.Canvas(
            self.details_frame,
            height=8,
            bg="#18181b",
            highlightthickness=0,
        )
        self.progress_canvas.pack(fill="x", pady=(0, 8))
        self.progress_bar = self.progress_canvas.create_rectangle(
            0, 0, 0, 8, fill=self.COLOR_GREEN, outline=""
        )

        # 3. Token Breakdown Rows
        self.rows_frame = tk.Frame(self.details_frame, bg=self.BG_CARD)
        self.rows_frame.pack(fill="x")

        self.lbl_cached = self._create_metric_row(self.rows_frame, "Cached Context:", "0")
        self.lbl_input = self._create_metric_row(self.rows_frame, "New Prompt Input:", "0")
        self.lbl_output = self._create_metric_row(self.rows_frame, "Thought / Output:", "0")
        self.lbl_total = self._create_metric_row(self.rows_frame, "Total Context Window:", "0")

    def _create_metric_row(self, parent, label_text: str, default_val: str) -> tk.Label:
        row = tk.Frame(parent, bg=self.BG_CARD, pady=1)
        row.pack(fill="x")

        lbl = tk.Label(
            row,
            text=label_text,
            font=("Segoe UI", 8),
            fg=self.TEXT_MUTED,
            bg=self.BG_CARD,
            anchor="w",
        )
        lbl.pack(side="left")

        val_lbl = tk.Label(
            row,
            text=default_val,
            font=("Segoe UI", 8, "bold"),
            fg=self.TEXT_PRIMARY,
            bg=self.BG_CARD,
            anchor="e",
        )
        val_lbl.pack(side="right")
        return val_lbl

    def _bind_events(self):
        # Allow dragging by header
        for widget in [self.header_frame, self.pill_label, self.status_canvas]:
            widget.bind("<Button-1>", self._on_drag_start)
            widget.bind("<B1-Motion>", self._on_drag_motion)

        # Toggle on click or double click
        self.toggle_btn.bind("<Button-1>", lambda e: self.toggle_expand())
        self.pill_label.bind("<Double-Button-1>", lambda e: self.toggle_expand())

        # Right click menu
        for widget in [self.root, self.outer_frame, self.main_container, self.header_frame, self.pill_label, self.details_frame]:
            widget.bind("<Button-3>", self._show_context_menu)

    def _on_drag_start(self, event):
        if not self.is_pinned:
            self.drag_start_x = event.x
            self.drag_start_y = event.y

    def _on_drag_motion(self, event):
        if not self.is_pinned:
            deltax = event.x - self.drag_start_x
            deltay = event.y - self.drag_start_y
            x = self.root.winfo_x() + deltax
            y = self.root.winfo_y() + deltay
            self.root.geometry(f"+{x}+{y}")

    def _create_context_menu(self):
        self.menu = tk.Menu(self.root, tearoff=0, bg="#27272a", fg="#ffffff", activebackground="#3b82f6")
        
        # Expand/Collapse
        self.menu.add_command(label="展开 / 折叠详情", command=self.toggle_expand)
        self.menu.add_separator()

        # Topmost toggle
        self.topmost_var = tk.BooleanVar(value=self.always_on_top)
        self.menu.add_checkbutton(label="始终置顶 (Always on Top)", variable=self.topmost_var, command=self._toggle_topmost)

        # Pin position toggle
        self.pin_var = tk.BooleanVar(value=self.is_pinned)
        self.menu.add_checkbutton(label="锁定位置 (Pin)", variable=self.pin_var, command=self._toggle_pin)
        self.menu.add_separator()

        # Opacity submenu
        opacity_menu = tk.Menu(self.menu, tearoff=0, bg="#27272a", fg="#ffffff", activebackground="#3b82f6")
        for val, text in [(1.0, "100%"), (0.85, "85%"), (0.7, "70%"), (0.5, "50%")]:
            opacity_menu.add_command(label=text, command=lambda v=val: self._set_opacity(v))
        self.menu.add_cascade(label="透明度 (Opacity)", menu=opacity_menu)

        # Refresh interval submenu
        refresh_menu = tk.Menu(self.menu, tearoff=0, bg="#27272a", fg="#ffffff", activebackground="#3b82f6")
        for ms, text in [(1000, "1 秒 (极速)"), (2000, "2 秒 (平衡)"), (5000, "5 秒 (低占用)")]:
            refresh_menu.add_command(label=text, command=lambda m=ms: self._set_refresh(m))
        self.menu.add_cascade(label="刷新频率 (Refresh)", menu=refresh_menu)
        self.menu.add_separator()

        # Exit
        self.menu.add_command(label="关闭 (Exit)", command=self.root.destroy)

    def _show_context_menu(self, event):
        self.menu.post(event.x_root, event.y_root)

    def _toggle_topmost(self):
        self.always_on_top = self.topmost_var.get()
        self.root.attributes("-topmost", self.always_on_top)

    def _toggle_pin(self):
        self.is_pinned = self.pin_var.get()

    def _set_opacity(self, alpha: float):
        self.alpha = alpha
        self.root.attributes("-alpha", self.alpha)

    def _set_refresh(self, ms: int):
        self.refresh_interval_ms = ms

    def toggle_expand(self):
        self.is_expanded = not self.is_expanded
        if self.is_expanded:
            self.details_frame.pack(fill="both", expand=True)
            self.toggle_btn.configure(text="▴")
        else:
            self.details_frame.pack_forget()
            self.toggle_btn.configure(text="▾")
        self.root.update_idletasks()

    def update_token_data(self):
        """Polls SQLite for latest token updates and refreshes UI."""
        try:
            stats = self.engine.parse_token_stats()
            self.current_stats = stats

            if stats:
                # Determine status color
                pct = stats.usage_percentage
                if pct < 50.0:
                    status_color = self.COLOR_GREEN
                elif pct < 80.0:
                    status_color = self.COLOR_ORANGE
                else:
                    status_color = self.COLOR_RED

                # Update Status Light
                self.status_canvas.itemconfig(self.status_dot, fill=status_color)

                # Update Pill Label
                used_str = format_number(stats.total_prompt_tokens)
                limit_str = format_number(stats.context_limit)
                self.pill_label.configure(
                    text=f"{used_str} / {limit_str} ({pct:.1f}%)",
                    fg=self.TEXT_PRIMARY,
                )

                # Update Details
                self.model_label.configure(text=f"Model: {stats.model_name.upper()} ({stats.turn_count} Turns)")
                short_id = stats.conversation_id[:16] + "..." if len(stats.conversation_id) > 16 else stats.conversation_id
                self.conv_label.configure(text=f"ID: {short_id}")

                # Update Breakdown
                self.lbl_cached.configure(text=f"{stats.cached_prompt_tokens:,} ({format_number(stats.cached_prompt_tokens)})")
                self.lbl_input.configure(text=f"{stats.incremental_prompt_tokens:,} ({format_number(stats.incremental_prompt_tokens)})")
                self.lbl_output.configure(text=f"{stats.output_tokens:,} ({format_number(stats.output_tokens)})")
                self.lbl_total.configure(
                    text=f"{stats.total_prompt_tokens:,} / {stats.context_limit:,}",
                    fg=status_color,
                )

                # Update Progress Bar width
                canvas_w = self.progress_canvas.winfo_width()
                if canvas_w > 1:
                    bar_w = min(canvas_w, max(2, int(canvas_w * (pct / 100.0))))
                    self.progress_canvas.coords(self.progress_bar, 0, 0, bar_w, 8)
                    self.progress_canvas.itemconfig(self.progress_bar, fill=status_color)
            else:
                self.status_canvas.itemconfig(self.status_dot, fill=self.TEXT_SUBTLE)
                self.pill_label.configure(text="AGY Context: Waiting for chat...", fg=self.TEXT_MUTED)

        except Exception as e:
            pass

        # Schedule next tick
        self.root.after(self.refresh_interval_ms, self.update_token_data)

    def run(self):
        """Starts the Tkinter event loop."""
        self.root.mainloop()


if __name__ == "__main__":
    app = FloatingTokenWidget()
    app.run()
