"""Dark-mode Tkinter interface for the NFA bisimulation minimizer."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
from pathlib import Path
from src.automaton import NFA
from src.minimizer import minimize_nfa

BG = "#111827"
PANEL = "#1F2937"
PANEL_2 = "#273449"
TEXT = "#F9FAFB"
MUTED = "#9CA3AF"
BLUE = "#60A5FA"
GREEN = "#34D399"
ORANGE = "#FBBF24"
RED = "#F87171"
EDGE = "#94A3B8"

SAMPLE = NFA(
    states={"q0", "q1", "q2", "q3", "dead"},
    alphabet={"a", "b"},
    initials={"q0"},
    finals={"q3"},
    transitions={
        ("q0", "a"): {"q1", "q2"}, ("q0", "b"): {"dead"},
        ("q1", "a"): {"dead"}, ("q1", "b"): {"q3"},
        ("q2", "a"): {"dead"}, ("q2", "b"): {"q3"},
        ("q3", "a"): {"dead"}, ("q3", "b"): {"dead"},
        ("dead", "a"): {"dead"}, ("dead", "b"): {"dead"},
    }
)

class NFAVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("NFA Visualizer | Bisimulation Minimization")
        self.root.geometry("1180x780")
        self.root.minsize(940, 650)
        self.root.configure(bg=BG)
        self.original = None
        self.minimized = None
        self.default_save_path = Path(__file__).resolve().parent.parent / "examples" / "last_input_nfa.json"
        self.result = None
        self._style()
        self._build()
        self.original_canvas.delete("all")
        self.original_stat.config(text="0")
        self.status.config(text="Ready — enter your own NFA or load a saved one")

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=PANEL_2, background=PANEL_2,
                        foreground=TEXT, arrowcolor=TEXT)
        style.configure("TEntry", fieldbackground=PANEL_2, foreground=TEXT)
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=TEXT,
                        padding=(12, 7))
        style.map("TNotebook.Tab", background=[("selected", "#374151")])

    def _label(self, parent, text, size=10, color=TEXT, bold=False):
        return tk.Label(parent, text=text, bg=parent.cget("bg"), fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"))

    def _button(self, parent, text, command, color=BLUE):
        return tk.Button(parent, text=text, command=command, bg=color, fg="#0B1220",
                         activebackground=color, activeforeground="#0B1220",
                         relief="flat", bd=0, padx=14, pady=9,
                         font=("Segoe UI", 10, "bold"), cursor="hand2")

    def _build(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=22, pady=(18, 12))
        tk.Label(header, text="NFA VISUALIZER", bg=BG, fg=TEXT,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(header, text="Bisimulation-based minimization • Python",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        toolbar = tk.Frame(self.root, bg=BG)
        toolbar.pack(fill="x", padx=22, pady=(0, 12))
        self._button(toolbar, "Enter your own NFA", self.open_input_dialog, "#C4B5FD").pack(side="left")
        self._button(toolbar, "Load saved NFA", self.load_nfa_from_file, "#C4B5FD").pack(side="left")
        self._button(toolbar, "Load sample NFA", self.load_sample, "#93C5FD").pack(side="left", padx=8)
        self._button(toolbar, "Run minimization", self.run_minimization, GREEN).pack(side="left")
        self._button(toolbar, "Reset result", self.reset_result, "#FCD34D").pack(side="left", padx=8)
        self.status = tk.Label(toolbar, text="Ready — enter your own NFA or load a saved one",
                               bg=BG, fg=MUTED, font=("Segoe UI", 9))
        self.status.pack(side="right")

        stats = tk.Frame(self.root, bg=BG)
        stats.pack(fill="x", padx=22, pady=(0, 12))
        self.original_stat = self._stat(stats, "ORIGINAL STATES", "0")
        self.result_stat = self._stat(stats, "RESULT STATES", "—")
        self.pairs_stat = self._stat(stats, "BISIMILAR PAIRS", "—")
        self.rounds_stat = self._stat(stats, "FIXED-POINT ROUNDS", "—")

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=(0, 18))
        left = tk.Frame(body, bg=PANEL)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = tk.Frame(body, bg=PANEL)
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))

        self._section_title(left, "Original NFA", "Input automaton")
        self.original_canvas = tk.Canvas(left, bg="#172235", highlightthickness=0, height=330)
        self.original_canvas.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        self._section_title(right, "Minimized NFA", "Quotient automaton")
        self.result_canvas = tk.Canvas(right, bg="#172235", highlightthickness=0, height=330)
        self.result_canvas.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        bottom = tk.Frame(self.root, bg=PANEL)
        bottom.pack(fill="x", padx=22, pady=(0, 18))
        self._section_title(bottom, "Algorithm report", "Computed by the Python implementation")
        self.report = tk.Text(bottom, height=5, bg="#172235", fg=TEXT,
                              insertbackground=TEXT, relief="flat", wrap="word",
                              font=("Consolas", 9), padx=12, pady=10)
        self.report.pack(fill="x", padx=12, pady=(0, 12))
        self.report.insert("1.0", "Load an NFA and click “Run minimization” to see the result.")
        self.report.configure(state="disabled")

    def _stat(self, parent, title, value):
        card = tk.Frame(parent, bg=PANEL, padx=14, pady=10)
        card.pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Label(card, text=title, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        value_label = tk.Label(card, text=value, bg=PANEL, fg=TEXT,
                               font=("Segoe UI", 19, "bold"))
        value_label.pack(anchor="w")
        return value_label

    def _section_title(self, parent, title, subtitle):
        box = tk.Frame(parent, bg=PANEL)
        box.pack(fill="x", padx=14, pady=(13, 9))
        tk.Label(box, text=title, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(box, text=subtitle, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w")

    def _set_report(self, text):
        self.report.configure(state="normal")
        self.report.delete("1.0", "end")
        self.report.insert("1.0", text)
        self.report.configure(state="disabled")

    def open_input_dialog(self):
        """Open a small form so the user can define an NFA without editing code."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Create your own NFA")
        dialog.configure(bg=BG)
        dialog.geometry("720x760")
        dialog.minsize(620, 680)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="CREATE YOUR NFA", bg=BG, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=22, pady=(18, 3))
        tk.Label(dialog, text="Enter states and transitions, then generate the automaton.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=22, pady=(0, 14))

        form = tk.Frame(dialog, bg=PANEL, padx=16, pady=14)
        form.pack(fill="x", padx=22)

        fields = {}
        field_specs = [
            ("States", "Example: q0, q1, q2"),
            ("Alphabet", "Example: a, b"),
            ("Initial states", "Example: q0"),
            ("Final states", "Example: q2"),
        ]
        for label, hint in field_specs:
            tk.Label(form, text=label, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(5, 2))
            entry = tk.Entry(form, bg=PANEL_2, fg=TEXT, insertbackground=TEXT,
                             relief="flat", font=("Consolas", 10))
            entry.pack(fill="x", ipady=7)
            entry.insert(0, "")
            entry.config(insertwidth=2)
            fields[label] = entry

        tk.Label(dialog, text="Transitions — one per line", bg=BG, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=22, pady=(14, 5))
        tk.Label(dialog, text="Format: source, symbol -> destination1, destination2",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=22)
        transitions_box = tk.Text(dialog, height=9, bg=PANEL_2, fg=TEXT,
                                  insertbackground=TEXT, relief="flat",
                                  font=("Consolas", 10), padx=10, pady=8)
        transitions_box.pack(fill="both", expand=True, padx=22, pady=(7, 10))


        # Put Save directly under the transition editor so it is easy to find.
        save_row = tk.Frame(dialog, bg=BG)
        save_row.pack(fill="x", padx=22, pady=(0, 10))

        hint = ("Tip: use commas between multiple states. For a transition with no destination, "
                "leave that source/symbol line out; missing moves are completed automatically.")
        tk.Label(dialog, text=hint, bg=BG, fg=MUTED, wraplength=600,
                 justify="left", font=("Segoe UI", 8)).pack(anchor="w", padx=22, pady=(0, 10))

        form_status = tk.Label(
            dialog,
            text="Your entries will stay in this window after generating.",
            bg=BG, fg=MUTED, wraplength=600, justify="left",
            font=("Segoe UI", 8)
        )
        form_status.pack(anchor="w", padx=22, pady=(0, 8))

        buttons = tk.Frame(dialog, bg=BG)
        buttons.pack(fill="x", padx=22, pady=(0, 18))

        def parse_states(value):
            return {item.strip() for item in value.split(",") if item.strip()}

        def build_nfa_from_form():
            states = parse_states(fields["States"].get())
            alphabet = parse_states(fields["Alphabet"].get())
            initials = parse_states(fields["Initial states"].get())
            finals = parse_states(fields["Final states"].get())
            transitions = {}
            for line_number, raw_line in enumerate(transitions_box.get("1.0", "end").splitlines(), 1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                if "->" not in line or "," not in line.split("->", 1)[0]:
                    raise ValueError(f"Line {line_number}: use source, symbol -> destination1, destination2")
                left, right = line.split("->", 1)
                source, symbol = [part.strip() for part in left.split(",", 1)]
                destinations = parse_states(right)
                if not source or not symbol or not destinations:
                    raise ValueError(f"Line {line_number}: source, symbol and at least one destination are required.")
                key = (source, symbol)
                transitions.setdefault(key, set()).update(destinations)
            return NFA(states, alphabet, initials, finals, transitions)

        def save_input():
            """Save the NFA currently typed in this form without closing it."""
            try:
                entered_nfa = build_nfa_from_form()
                self.default_save_path.parent.mkdir(parents=True, exist_ok=True)
                path = filedialog.asksaveasfilename(
                    parent=dialog,
                    title="Save your NFA input",
                    initialdir=str(self.default_save_path.parent),
                    initialfile="my_nfa.json",
                    defaultextension=".json",
                    filetypes=[("NFA JSON file", "*.json")]
                )
                if not path:
                    form_status.config(text="Save cancelled. Your entries are still here.", fg=ORANGE)
                    return
                save_path = Path(path)
                save_path.write_text(
                    json.dumps(entered_nfa.to_dict(), indent=4),
                    encoding="utf-8"
                )
                form_status.config(
                    text=f"SAVED: {save_path.name} — your input is still visible. You can continue editing.",
                    fg=GREEN
                )
                self.status.config(text=f"Input saved: {save_path.name}")
                messagebox.showinfo("NFA saved", f"Your input was saved successfully to:\n{save_path}", parent=dialog)
            except Exception as exc:
                messagebox.showerror("Could not save input", str(exc), parent=dialog)

        def create():
            try:
                new_nfa = build_nfa_from_form()
                self.original = new_nfa
                self.reset_result()
                self._draw_original()
                self.original_stat.config(text=str(len(self.original.states)))
                self.status.config(text="NFA generated — use SAVE INPUT if you want to keep it")
                form_status.config(
                    text="Generated successfully. Your entries are still here — use Save Input to save them, or edit and generate again.",
                    fg=GREEN
                )
            except Exception as exc:
                messagebox.showerror("Invalid NFA", str(exc), parent=dialog)

        self._button(save_row, "SAVE INPUT", save_input, "#A7F3D0").pack(side="left")
        tk.Label(save_row, text="Save the states and transitions you entered as a JSON file.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(side="left", padx=12)
        self._button(buttons, "Generate / Update Automaton", create, GREEN).pack(side="right")
        tk.Button(buttons, text="Close", command=dialog.destroy, bg=PANEL_2, fg=TEXT,
                  relief="flat", padx=14, pady=9, cursor="hand2").pack(side="right", padx=8)

    def load_nfa_from_file(self):
        """Load an NFA previously saved as JSON."""
        path = filedialog.askopenfilename(
            title="Load saved NFA",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            loaded_nfa = NFA.from_dict(data)
            self.original = loaded_nfa
            self.reset_result()
            self._draw_original()
            self.original_stat.config(text=str(len(self.original.states)))
            self.status.config(text=f"Loaded: {Path(path).name}")
        except Exception as exc:
            messagebox.showerror("Load error", f"Could not load this NFA file.\\n\\n{exc}")

    def load_sample(self):
        self.original = SAMPLE
        self.reset_result()
        self._draw_original()
        self.original_stat.config(text=str(len(self.original.states)))
        self.status.config(text="Sample NFA loaded")

    def reset_result(self):
        self.minimized = None
        self.result = None
        self.result_canvas.delete("all")
        self.result_stat.config(text="—")
        self.pairs_stat.config(text="—")
        self.rounds_stat.config(text="—")
        self._set_report("Ready. Click “Run minimization” to compute bisimilarity and build the quotient NFA.")
        self.status.config(text="Ready")

    def run_minimization(self):
        if self.original is None:
            messagebox.showwarning("No NFA loaded", "Enter your own NFA, load a saved NFA, or load the sample first.")
            return
        try:
            self.minimized, self.result = minimize_nfa(self.original)
            self._draw_automaton(self.result_canvas, self.minimized)
            self.result_stat.config(text=str(len(self.minimized.states)))
            # Count unordered, non-reflexive pairs among the original states.
            pairs = {(p, q) for p, q in self.result.relation
                     if p < q and p in self.original.states and q in self.original.states}
            self.pairs_stat.config(text=str(len(pairs)))
            self.rounds_stat.config(text=str(self.result.iterations))
            report = [
                "Bisimulation minimization completed.",
                f"Original states: {len(self.original.states)}",
                f"Quotient states: {len(self.minimized.states)}",
                f"Equivalent unordered state pairs: {len(pairs)}",
                f"Associated graph: |V0|={self.result.graph_v0_count}, |V1|={self.result.graph_v1_count}",
                "Note: this version uses repeated fixed-point colour propagation."
            ]
            if pairs:
                report.append("Pairs: " + ", ".join(f"{p} ~ {q}" for p, q in sorted(pairs)))
            self._set_report("\n".join(report))
            self.status.config(text="Minimization completed")
        except Exception as exc:
            messagebox.showerror("Minimization error", str(exc))
            self.status.config(text="Could not minimize")

    def _draw_original(self):
        self.original_canvas.delete("all")
        if self.original is not None:
            self._draw_automaton(self.original_canvas, self.original)

    def _draw_automaton(self, canvas, nfa):
        canvas.delete("all")
        canvas.update_idletasks()
        width = max(canvas.winfo_width(), 420)
        height = max(canvas.winfo_height(), 280)
        states = sorted(nfa.states)
        if not states:
            return
        # Simple circular layout, suitable for small classroom examples.
        import math
        cx, cy = width / 2, height / 2
        radius = min(width * 0.36, height * 0.34)
        positions = {}
        for i, state in enumerate(states):
            angle = -math.pi / 2 + (2 * math.pi * i / len(states))
            positions[state] = (cx + radius * math.cos(angle),
                                cy + radius * math.sin(angle))

        # Draw initial arrows first.
        for state in nfa.initials:
            x, y = positions[state]
            canvas.create_line(x - 48, y, x - 20, y, fill=GREEN, width=2,
                               arrow=tk.LAST, arrowshape=(8, 10, 4))

        # Group transitions by source/destination so labels remain readable.
        for (source, symbol), destinations in nfa.transitions.items():
            for dest in destinations:
                x1, y1 = positions[source]
                x2, y2 = positions[dest]
                if source == dest:
                    canvas.create_arc(x1-22, y1-39, x1+22, y1+4, start=15,
                                      extent=300, style=tk.ARC, outline=ORANGE, width=2)
                    canvas.create_text(x1, y1-43, text=symbol, fill=TEXT,
                                       font=("Segoe UI", 8))
                else:
                    dx, dy = x2-x1, y2-y1
                    length = max((dx*dx+dy*dy)**0.5, 1)
                    sx, sy = x1+19*dx/length, y1+19*dy/length
                    ex, ey = x2-21*dx/length, y2-21*dy/length
                    mx, my = (sx+ex)/2, (sy+ey)/2
                    canvas.create_line(sx, sy, ex, ey, fill=EDGE, width=1.5,
                                       arrow=tk.LAST, arrowshape=(8, 10, 4))
                    canvas.create_text(mx, my-9, text=symbol, fill=TEXT,
                                       font=("Segoe UI", 8, "bold"))

        # Draw state nodes above edges.
        for state, (x, y) in positions.items():
            final = state in nfa.finals
            fill = "#064E3B" if final else "#1D4ED8"
            outline = GREEN if final else BLUE
            canvas.create_oval(x-20, y-20, x+20, y+20, fill=fill,
                               outline=outline, width=2)
            if final:
                canvas.create_oval(x-15, y-15, x+15, y+15,
                                   outline=GREEN, width=1)
            canvas.create_text(x, y, text=state, fill="white",
                               font=("Segoe UI", 8, "bold"))

        canvas.create_text(12, height-12, anchor="sw",
                           text="Green: final / initial arrow     Blue: non-final",
                           fill=MUTED, font=("Segoe UI", 8))


def launch():
    root = tk.Tk()
    NFAVisualizer(root)
    root.mainloop()

if __name__ == "__main__":
    launch()
