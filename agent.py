import ast
import tkinter as tk
from tkinter import scrolledtext, messagebox
import sys
import io

# ================= Colors =================
BG = "#1e1e1e"
TEXT = "#ffffff"
BOX_BG = "#252526"
BTN = "#007acc"
ISSUE_BG = "#3a2e00"
FIX_BG = "#002b00"
EXP_BG = "#001f3f"
OUT_BG = "#000000"

# ================= AI ENGINE =================

class CodeReviewer:
    def __init__(self, code):
        self.original = code.strip()
        self.fixed = self.original
        self.issues = []
        self.explanation = ""

    # Fix print errors
    def fix_print_strings(self):
        code = self.original

        if not code.startswith("print(") or not code.endswith(")"):
            return False

        inside = code[6:-1].strip()

        # print(text)
        if inside.isalpha():
            self.fixed = f'print("{inside}")'
            self.issues.append("Missing quotes")
            self.explanation = "Text must be inside quotes."
            return True

        # Mixed or broken quotes
        if ('"' in inside and not inside.endswith('"')) or \
           ("'" in inside and not inside.endswith("'")) or \
           ('"' in inside and "'" in inside):

            clean = inside.replace('"', '').replace("'", "")
            self.fixed = f'print("{clean}")'
            self.issues.append("Invalid string quotes")
            self.explanation = "Quotes were incorrect. Fixed automatically."
            return True

        return False

    # Fix colon
    def fix_colon(self):
        lines = self.original.split("\n")
        keywords = ["for", "if", "while", "def", "elif", "else"]
        changed = False
        new_lines = []

        for line in lines:
            s = line.strip()
            if any(s.startswith(k) for k in keywords) and not s.endswith(":"):
                new_lines.append(line + ":")
                changed = True
            else:
                new_lines.append(line)

        if changed:
            self.fixed = "\n".join(new_lines)
            self.issues.append("Missing colon")
            self.explanation = "Added ':' for block statement."
            return True

        return False

    def analyze(self):

        if self.fix_print_strings():
            return self.issues, self.fixed, self.explanation

        if self.fix_colon():
            return self.issues, self.fixed, self.explanation

        try:
            ast.parse(self.original)
        except SyntaxError as e:
            self.issues.append(f"Syntax Error at line {e.lineno}")
            self.explanation = e.msg
            return self.issues, self.original, self.explanation

        self.issues.append("No issues found")
        self.explanation = "Code looks good."
        return self.issues, self.original, self.explanation


# ================= Run Code =================

def run_code(code):
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()

    try:
        exec(code)
        output = sys.stdout.getvalue()
    except Exception as e:
        output = f"Runtime Error: {e}"

    sys.stdout = old_stdout
    return output


# ================= GUI =================

root = tk.Tk()
root.title("AI Code Reviewer")
root.state("zoomed")
root.configure(bg=BG)

# ===== Session Timer (15 min) =====
remaining = 15 * 60
session_label = tk.Label(root, text="Session: 15:00",
                         font=("Arial", 14, "bold"),
                         bg=BG, fg="#00ff00")
session_label.pack(pady=5)

def countdown():
    global remaining
    m = remaining // 60
    s = remaining % 60
    session_label.config(text=f"Session: {m:02d}:{s:02d}")

    if remaining > 0:
        remaining -= 1
        root.after(1000, countdown)
    else:
        messagebox.showinfo("Session End", "15 minutes completed")

countdown()


# ===== Scrollable Area =====
canvas = tk.Canvas(root, bg=BG)
scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
main_frame = tk.Frame(canvas, bg=BG)

main_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=main_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Mouse scroll
canvas.bind_all("<MouseWheel>",
    lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))


# ===== Analyze Function =====

def analyze_code():
    code = input_box.get("1.0", tk.END).strip()
    if not code:
        messagebox.showwarning("Warning", "Enter Python code")
        return

    reviewer = CodeReviewer(code)
    issues, fixed, explanation = reviewer.analyze()

    exp_box.config(state="normal")
    exp_box.delete("1.0", tk.END)
    exp_box.insert(tk.END, explanation)
    exp_box.config(state="disabled")

    issues_box.config(state="normal")
    issues_box.delete("1.0", tk.END)
    for i in issues:
        issues_box.insert(tk.END, "- " + i + "\n")
    issues_box.config(state="disabled")

    fix_box.delete("1.0", tk.END)
    fix_box.insert(tk.END, fixed)

    output = run_code(fixed)
    out_box.config(state="normal")
    out_box.delete("1.0", tk.END)
    out_box.insert(tk.END, output if output else "No output")
    out_box.config(state="disabled")


# ===== Layout =====

title = tk.Label(main_frame, text="AI-Powered Code Reviewer",
                 font=("Arial", 20, "bold"),
                 bg=BG, fg=TEXT)
title.pack(pady=10)

tk.Label(main_frame, text="Enter Python Code", bg=BG, fg=TEXT).pack()
input_box = scrolledtext.ScrolledText(main_frame, height=10,
                                       bg=BOX_BG, fg=TEXT,
                                       font=("Consolas", 11))
input_box.pack(fill="both", expand=True, padx=20, pady=5)

tk.Button(main_frame, text="Analyze", bg=BTN, fg="white",
          command=analyze_code).pack(pady=10)

tk.Label(main_frame, text="Explanation", bg=BG, fg=TEXT).pack()
exp_box = scrolledtext.ScrolledText(main_frame, height=5,
                                    bg=EXP_BG, fg="white")
exp_box.pack(fill="both", expand=True, padx=20, pady=5)
exp_box.config(state="disabled")

tk.Label(main_frame, text="Detected Issues", bg=BG, fg=TEXT).pack()
issues_box = scrolledtext.ScrolledText(main_frame, height=5,
                                       bg=ISSUE_BG, fg="white")
issues_box.pack(fill="both", expand=True, padx=20, pady=5)
issues_box.config(state="disabled")

tk.Label(main_frame, text="Corrected Code", bg=BG, fg=TEXT).pack()
fix_box = scrolledtext.ScrolledText(main_frame, height=8,
                                    bg=FIX_BG, fg="white",
                                    font=("Consolas", 11))
fix_box.pack(fill="both", expand=True, padx=20, pady=5)

tk.Label(main_frame, text="Program Output", bg=BG, fg=TEXT).pack()
out_box = scrolledtext.ScrolledText(main_frame, height=6,
                                    bg=OUT_BG, fg="#00ff00",
                                    font=("Consolas", 11))
out_box.pack(fill="both", expand=True, padx=20, pady=5)
out_box.config(state="disabled")

root.mainloop()
