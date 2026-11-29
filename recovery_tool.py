"""
Password Recovery Tool — ZIP & PDF
Supports: Dictionary attack, Brute-force, Hybrid (wordlist + mutations)
GUI: tkinter
Dependencies: pikepdf, pyzipper
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import itertools
import string
import zipfile
import time
import queue
import os
import sys

try:
    import pyzipper
    HAS_PYZIPPER = True
except ImportError:
    HAS_PYZIPPER = False

try:
    import pikepdf
    HAS_PIKEPDF = True
except ImportError:
    HAS_PIKEPDF = False


# ─────────────────────────────────────────────
#  CRACKING ENGINES
# ─────────────────────────────────────────────

def try_zip_password(path: str, pwd: str) -> bool:
    pwd_bytes = pwd.encode("latin-1", errors="ignore")
    # Try pyzipper first (AES support)
    if HAS_PYZIPPER:
        try:
            with pyzipper.AESZipFile(path) as zf:
                zf.extractall(pwd=pwd_bytes)
            return True
        except Exception:
            pass
    # Fallback: standard zipfile
    try:
        with zipfile.ZipFile(path) as zf:
            zf.extractall(pwd=pwd_bytes)
        return True
    except Exception:
        return False


def try_pdf_password(path: str, pwd: str) -> bool:
    if not HAS_PIKEPDF:
        return False
    try:
        with pikepdf.open(path, password=pwd):
            return True
    except pikepdf.PasswordError:
        return False
    except Exception:
        return False


def detect_file_type(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".zip":
        return "zip"
    elif ext == ".pdf":
        return "pdf"
    return "unknown"


def mutate_word(word: str, options: dict) -> list:
    """Generate password mutations from a base word."""
    variants = [word]
    if options.get("capitalize"):
        variants.append(word.capitalize())
        variants.append(word.upper())
        variants.append(word.lower())
    if options.get("leet"):
        leet_map = str.maketrans("aeiost", "4310$7")
        variants.append(word.translate(leet_map))
    if options.get("append_numbers"):
        base = list(variants)
        for w in base:
            for n in range(0, 100):
                variants.append(f"{w}{n}")
            for y in ["123", "1234", "12345", "2024", "2025", "2026"]:
                variants.append(f"{w}{y}")
    if options.get("append_special"):
        base = list(variants)
        for w in base:
            for s in ["!", "@", "#", "$", ".", "_", "-"]:
                variants.append(f"{w}{s}")
    return variants


# ─────────────────────────────────────────────
#  ATTACK MODES
# ─────────────────────────────────────────────

def dictionary_attack(path, file_type, wordlist_path, mutations, result_q, stop_event, progress_q):
    try:
        with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
            words = [line.strip() for line in f if line.strip()]
    except Exception as e:
        result_q.put(("error", f"Could not read wordlist: {e}"))
        return

    total = len(words)
    checker = try_zip_password if file_type == "zip" else try_pdf_password

    for idx, word in enumerate(words):
        if stop_event.is_set():
            result_q.put(("stopped", None))
            return
        candidates = mutate_word(word, mutations) if any(mutations.values()) else [word]
        for pwd in candidates:
            if stop_event.is_set():
                result_q.put(("stopped", None))
                return
            if checker(path, pwd):
                result_q.put(("found", pwd))
                return
        progress_q.put((idx + 1, total, word))

    result_q.put(("not_found", None))


def bruteforce_attack(path, file_type, charset, min_len, max_len, result_q, stop_event, progress_q):
    checker = try_zip_password if file_type == "zip" else try_pdf_password
    count = 0

    for length in range(min_len, max_len + 1):
        if stop_event.is_set():
            result_q.put(("stopped", None))
            return
        for combo in itertools.product(charset, repeat=length):
            if stop_event.is_set():
                result_q.put(("stopped", None))
                return
            pwd = "".join(combo)
            count += 1
            if checker(path, pwd):
                result_q.put(("found", pwd))
                return
            if count % 500 == 0:
                progress_q.put((count, -1, pwd))

    result_q.put(("not_found", None))


def hybrid_attack(path, file_type, wordlist_path, charset, affix_len, result_q, stop_event, progress_q):
    """Wordlist words + brute-forced prefix/suffix of given length."""
    try:
        with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
            words = [line.strip() for line in f if line.strip()]
    except Exception as e:
        result_q.put(("error", f"Could not read wordlist: {e}"))
        return

    checker = try_zip_password if file_type == "zip" else try_pdf_password
    count = 0

    for word in words:
        if stop_event.is_set():
            result_q.put(("stopped", None))
            return
        for length in range(1, affix_len + 1):
            for affix in itertools.product(charset, repeat=length):
                if stop_event.is_set():
                    result_q.put(("stopped", None))
                    return
                sfx = "".join(affix)
                for candidate in [word + sfx, sfx + word]:
                    count += 1
                    if checker(path, candidate):
                        result_q.put(("found", candidate))
                        return
                    if count % 500 == 0:
                        progress_q.put((count, -1, candidate))

    result_q.put(("not_found", None))


# ─────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────

DARK_BG   = "#1a1a2e"
PANEL_BG  = "#16213e"
ACCENT    = "#0f3460"
TEAL      = "#00b4d8"
GOLD      = "#e9c46a"
TEXT      = "#e0e0e0"
TEXT_DIM  = "#8888aa"
GREEN     = "#2ec27e"
RED       = "#e05252"
FONT      = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_MONO = ("Consolas", 9)
FONT_H1   = ("Segoe UI", 14, "bold")
FONT_H2   = ("Segoe UI", 11, "bold")


class PasswordRecoveryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Password Recovery Tool — ZIP & PDF")
        self.geometry("900x720")
        self.minsize(820, 640)
        self.configure(bg=DARK_BG)
        self.resizable(True, True)

        self._stop_event  = threading.Event()
        self._result_q    = queue.Queue()
        self._progress_q  = queue.Queue()
        self._running     = False
        self._start_time  = 0

        self._build_ui()
        self._check_deps()
        self.after(100, self._poll_queues)

    # ── dependency banner ──────────────────────
    def _check_deps(self):
        missing = []
        if not HAS_PIKEPDF:
            missing.append("pikepdf  (PDF support)")
        if not HAS_PYZIPPER:
            missing.append("pyzipper  (AES-ZIP support — standard ZIP still works)")
        if missing:
            msg = "Missing optional libraries:\n  • " + "\n  • ".join(missing)
            msg += "\n\nInstall with:  pip install pikepdf pyzipper"
            self._log(msg, color=GOLD)

    # ── main layout ───────────────────────────
    def _build_ui(self):
        # ── header ──
        hdr = tk.Frame(self, bg=ACCENT, pady=10)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🔐  Password Recovery Tool",
                 font=FONT_H1, bg=ACCENT, fg=TEAL).pack(side="left", padx=20)
        tk.Label(hdr, text="ZIP & PDF  |  For authorised use only",
                 font=FONT, bg=ACCENT, fg=TEXT_DIM).pack(side="right", padx=20)

        # ── two-column body ──
        body = tk.Frame(self, bg=DARK_BG)
        body.pack(fill="both", expand=True, padx=12, pady=10)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        left  = tk.Frame(body, bg=PANEL_BG, bd=1, relief="flat")
        right = tk.Frame(body, bg=PANEL_BG, bd=1, relief="flat")
        left.grid(row=0, column=0, sticky="nsew", padx=(0,6))
        right.grid(row=0, column=1, sticky="nsew", padx=(6,0))

        self._build_left(left)
        self._build_right(right)

        # ── bottom log ──
        log_frame = tk.Frame(self, bg=DARK_BG)
        log_frame.pack(fill="both", expand=True, padx=12, pady=(0,10))
        self._build_log(log_frame)

    # ── LEFT PANEL: file + attack settings ───
    def _build_left(self, parent):
        pad = dict(padx=14, pady=5)

        self._section_label(parent, "TARGET FILE")

        # file row
        fr = tk.Frame(parent, bg=PANEL_BG)
        fr.pack(fill="x", **pad)
        self._file_var = tk.StringVar()
        tk.Entry(fr, textvariable=self._file_var, bg=ACCENT, fg=TEXT,
                 insertbackground=TEAL, font=FONT, relief="flat").pack(side="left", fill="x", expand=True)
        self._btn(fr, "Browse", self._browse_file).pack(side="left", padx=(6,0))

        self._filetype_label = tk.Label(parent, text="", bg=PANEL_BG, fg=GOLD, font=FONT)
        self._filetype_label.pack(anchor="w", padx=14)

        self._section_label(parent, "ATTACK MODE")

        self._mode_var = tk.StringVar(value="dictionary")
        modes = [("Dictionary", "dictionary"), ("Brute-force", "bruteforce"), ("Hybrid", "hybrid")]
        mf = tk.Frame(parent, bg=PANEL_BG)
        mf.pack(fill="x", **pad)
        for text, val in modes:
            tk.Radiobutton(mf, text=text, variable=self._mode_var, value=val,
                           bg=PANEL_BG, fg=TEXT, selectcolor=ACCENT,
                           activebackground=PANEL_BG, activeforeground=TEAL,
                           font=FONT, command=self._on_mode_change).pack(side="left", padx=8)

        # Notebook for per-mode options
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=PANEL_BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=ACCENT, foreground=TEXT,
                        padding=[8, 4], font=FONT)
        style.map("TNotebook.Tab", background=[("selected", TEAL)], foreground=[("selected", DARK_BG)])

        self._nb = ttk.Notebook(parent)
        self._nb.pack(fill="both", expand=True, padx=14, pady=6)

        self._tab_dict  = tk.Frame(self._nb, bg=PANEL_BG)
        self._tab_bf    = tk.Frame(self._nb, bg=PANEL_BG)
        self._tab_hyb   = tk.Frame(self._nb, bg=PANEL_BG)
        self._nb.add(self._tab_dict, text=" Dictionary ")
        self._nb.add(self._tab_bf,   text=" Brute-force ")
        self._nb.add(self._tab_hyb,  text=" Hybrid ")

        self._build_tab_dict(self._tab_dict)
        self._build_tab_bf(self._tab_bf)
        self._build_tab_hybrid(self._tab_hyb)

        # action buttons
        bf = tk.Frame(parent, bg=PANEL_BG)
        bf.pack(fill="x", padx=14, pady=10)
        self._start_btn = self._btn(bf, "▶  START", self._start, color=GREEN, bold=True)
        self._start_btn.pack(side="left")
        self._stop_btn  = self._btn(bf, "■  STOP",  self._stop,  color=RED)
        self._stop_btn.pack(side="left", padx=10)
        self._stop_btn.config(state="disabled")

    def _build_tab_dict(self, parent):
        pad = dict(padx=10, pady=4)
        tk.Label(parent, text="Wordlist file:", bg=PANEL_BG, fg=TEXT_DIM, font=FONT).pack(anchor="w", **pad)
        wf = tk.Frame(parent, bg=PANEL_BG)
        wf.pack(fill="x", padx=10)
        self._wl_var = tk.StringVar()
        tk.Entry(wf, textvariable=self._wl_var, bg=ACCENT, fg=TEXT,
                 insertbackground=TEAL, font=FONT, relief="flat").pack(side="left", fill="x", expand=True)
        self._btn(wf, "Browse", self._browse_wordlist).pack(side="left", padx=(6,0))

        tk.Label(parent, text="Mutations (applied to each word):",
                 bg=PANEL_BG, fg=TEXT_DIM, font=FONT).pack(anchor="w", padx=10, pady=(10,2))
        self._mut_cap   = tk.BooleanVar(value=True)
        self._mut_leet  = tk.BooleanVar(value=False)
        self._mut_nums  = tk.BooleanVar(value=True)
        self._mut_spec  = tk.BooleanVar(value=False)
        for text, var in [("Capitalise / UPPER / lower", self._mut_cap),
                           ("Leet substitutions (a→4, e→3…)", self._mut_leet),
                           ("Append numbers (0–99 + common years)", self._mut_nums),
                           ("Append special chars (! @ # $ . _ -)", self._mut_spec)]:
            self._chk(parent, text, var).pack(anchor="w", padx=20, pady=1)

    def _build_tab_bf(self, parent):
        pad = dict(padx=10, pady=4)
        tk.Label(parent, text="Character sets:", bg=PANEL_BG, fg=TEXT_DIM, font=FONT).pack(anchor="w", **pad)

        self._cs_lower  = tk.BooleanVar(value=True)
        self._cs_upper  = tk.BooleanVar(value=False)
        self._cs_digits = tk.BooleanVar(value=True)
        self._cs_space  = tk.BooleanVar(value=False)
        self._cs_special= tk.BooleanVar(value=False)
        for text, var in [("Lowercase  a–z",   self._cs_lower),
                           ("Uppercase  A–Z",   self._cs_upper),
                           ("Digits      0–9",  self._cs_digits),
                           ("Space",            self._cs_space),
                           ("Special  !@#$%^&*()-_+=", self._cs_special)]:
            self._chk(parent, text, var).pack(anchor="w", padx=20, pady=1)

        tk.Label(parent, text="Custom chars (added to set):",
                 bg=PANEL_BG, fg=TEXT_DIM, font=FONT).pack(anchor="w", padx=10, pady=(8,0))
        self._cs_custom = tk.StringVar()
        tk.Entry(parent, textvariable=self._cs_custom, bg=ACCENT, fg=TEXT,
                 insertbackground=TEAL, font=FONT_MONO, relief="flat", width=30).pack(anchor="w", padx=20, pady=2)

        lr = tk.Frame(parent, bg=PANEL_BG)
        lr.pack(fill="x", padx=10, pady=8)
        self._len_min = self._spinner(lr, "Min length:", 1, 1, 12)
        self._len_max = self._spinner(lr, "Max length:", 4, 1, 12)

    def _build_tab_hybrid(self, parent):
        pad = dict(padx=10, pady=4)
        tk.Label(parent, text="Wordlist file:", bg=PANEL_BG, fg=TEXT_DIM, font=FONT).pack(anchor="w", **pad)
        hf = tk.Frame(parent, bg=PANEL_BG)
        hf.pack(fill="x", padx=10)
        self._hyb_wl = tk.StringVar()
        tk.Entry(hf, textvariable=self._hyb_wl, bg=ACCENT, fg=TEXT,
                 insertbackground=TEAL, font=FONT, relief="flat").pack(side="left", fill="x", expand=True)
        self._btn(hf, "Browse", lambda: self._browse_wordlist(self._hyb_wl)).pack(side="left", padx=(6,0))

        tk.Label(parent, text="Charset for affixes:",
                 bg=PANEL_BG, fg=TEXT_DIM, font=FONT).pack(anchor="w", padx=10, pady=(10,2))
        self._hyb_lower  = tk.BooleanVar(value=True)
        self._hyb_digits = tk.BooleanVar(value=True)
        self._hyb_spec   = tk.BooleanVar(value=False)
        for text, var in [("Lowercase a–z", self._hyb_lower),
                           ("Digits 0–9",   self._hyb_digits),
                           ("Special chars", self._hyb_spec)]:
            self._chk(parent, text, var).pack(anchor="w", padx=20, pady=1)

        lr = tk.Frame(parent, bg=PANEL_BG)
        lr.pack(fill="x", padx=10, pady=8)
        self._hyb_affix = self._spinner(lr, "Max affix length:", 2, 1, 6)

    # ── RIGHT PANEL: status + result ─────────
    def _build_right(self, parent):
        self._section_label(parent, "STATUS")

        sf = tk.Frame(parent, bg=PANEL_BG)
        sf.pack(fill="x", padx=14, pady=6)

        self._status_var = tk.StringVar(value="Idle")
        tk.Label(sf, textvariable=self._status_var, bg=PANEL_BG, fg=TEAL,
                 font=FONT_BOLD).grid(row=0, column=1, sticky="w")
        tk.Label(sf, text="Status:", bg=PANEL_BG, fg=TEXT_DIM, font=FONT).grid(row=0, column=0, sticky="w", padx=(0,8))

        self._tried_var = tk.StringVar(value="—")
        tk.Label(sf, text="Tried:", bg=PANEL_BG, fg=TEXT_DIM, font=FONT).grid(row=1, column=0, sticky="w", padx=(0,8))
        tk.Label(sf, textvariable=self._tried_var, bg=PANEL_BG, fg=TEXT, font=FONT).grid(row=1, column=1, sticky="w")

        self._speed_var = tk.StringVar(value="—")
        tk.Label(sf, text="Speed:", bg=PANEL_BG, fg=TEXT_DIM, font=FONT).grid(row=2, column=0, sticky="w", padx=(0,8))
        tk.Label(sf, textvariable=self._speed_var, bg=PANEL_BG, fg=TEXT, font=FONT).grid(row=2, column=1, sticky="w")

        self._elapsed_var = tk.StringVar(value="—")
        tk.Label(sf, text="Elapsed:", bg=PANEL_BG, fg=TEXT_DIM, font=FONT).grid(row=3, column=0, sticky="w", padx=(0,8))
        tk.Label(sf, textvariable=self._elapsed_var, bg=PANEL_BG, fg=TEXT, font=FONT).grid(row=3, column=1, sticky="w")

        self._last_pwd_var = tk.StringVar(value="—")
        tk.Label(sf, text="Last tried:", bg=PANEL_BG, fg=TEXT_DIM, font=FONT).grid(row=4, column=0, sticky="w", padx=(0,8))
        tk.Label(sf, textvariable=self._last_pwd_var, bg=PANEL_BG, fg=TEXT,
                 font=FONT_MONO).grid(row=4, column=1, sticky="w")

        # progress bar
        self._section_label(parent, "PROGRESS")
        pf = tk.Frame(parent, bg=PANEL_BG)
        pf.pack(fill="x", padx=14, pady=4)
        style = ttk.Style()
        style.configure("teal.Horizontal.TProgressbar",
                         troughcolor=ACCENT, background=TEAL, thickness=16)
        self._pbar = ttk.Progressbar(pf, style="teal.Horizontal.TProgressbar",
                                      orient="horizontal", length=300, mode="determinate")
        self._pbar.pack(fill="x")
        self._pct_var = tk.StringVar(value="")
        tk.Label(pf, textvariable=self._pct_var, bg=PANEL_BG, fg=TEXT_DIM,
                 font=FONT).pack(anchor="e")

        # result box
        self._section_label(parent, "RESULT")
        rf = tk.Frame(parent, bg=PANEL_BG)
        rf.pack(fill="x", padx=14, pady=6)
        self._result_var = tk.StringVar(value="Waiting…")
        result_lbl = tk.Label(rf, textvariable=self._result_var, bg=PANEL_BG, fg=TEXT,
                               font=("Segoe UI", 13, "bold"), wraplength=340, justify="left")
        result_lbl.pack(anchor="w")
        self._result_color_lbl = result_lbl

        self._copy_btn = self._btn(rf, "Copy password", self._copy_result, color=GOLD)
        self._copy_btn.pack(anchor="w", pady=4)
        self._copy_btn.config(state="disabled")

    def _build_log(self, parent):
        self._section_label(parent, "LOG", bg=DARK_BG)
        bar = tk.Frame(parent, bg=DARK_BG)
        bar.pack(fill="x")
        self._btn(bar, "Clear log", self._clear_log, color=TEXT_DIM).pack(side="right")
        self._log_box = scrolledtext.ScrolledText(parent, height=8, bg="#0d0d1a",
                                                    fg=TEXT, font=FONT_MONO,
                                                    insertbackground=TEAL,
                                                    relief="flat", state="disabled")
        self._log_box.pack(fill="both", expand=True, pady=4)
        self._log_box.tag_config("green",  foreground=GREEN)
        self._log_box.tag_config("red",    foreground=RED)
        self._log_box.tag_config("gold",   foreground=GOLD)
        self._log_box.tag_config("teal",   foreground=TEAL)
        self._log_box.tag_config("dimmed", foreground=TEXT_DIM)

    # ── widget helpers ────────────────────────
    def _section_label(self, parent, text, bg=None):
        bg = bg or PANEL_BG
        f = tk.Frame(parent, bg=bg)
        f.pack(fill="x", padx=14, pady=(10,2))
        tk.Label(f, text=text, bg=bg, fg=TEAL, font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Frame(f, bg=TEAL, height=1).pack(side="left", fill="x", expand=True, padx=(6,0), pady=6)

    def _btn(self, parent, text, cmd, color=TEAL, bold=False):
        font = FONT_BOLD if bold else FONT
        b = tk.Button(parent, text=text, command=cmd,
                      bg=ACCENT, fg=color, activebackground=PANEL_BG,
                      activeforeground=color, relief="flat", font=font,
                      cursor="hand2", padx=10, pady=4)
        return b

    def _chk(self, parent, text, var):
        return tk.Checkbutton(parent, text=text, variable=var,
                               bg=PANEL_BG, fg=TEXT, selectcolor=ACCENT,
                               activebackground=PANEL_BG, activeforeground=TEAL,
                               font=FONT)

    def _spinner(self, parent, label, default, lo, hi):
        tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_DIM, font=FONT).pack(side="left", padx=(0,4))
        var = tk.IntVar(value=default)
        sb = tk.Spinbox(parent, from_=lo, to=hi, textvariable=var, width=4,
                        bg=ACCENT, fg=TEXT, buttonbackground=ACCENT,
                        insertbackground=TEAL, font=FONT, relief="flat")
        sb.pack(side="left", padx=(0,16))
        return var

    # ── file browsing ─────────────────────────
    def _browse_file(self):
        path = filedialog.askopenfilename(
            title="Select target file",
            filetypes=[("ZIP / PDF", "*.zip *.pdf"), ("All files", "*.*")]
        )
        if path:
            self._file_var.set(path)
            ft = detect_file_type(path)
            if ft == "zip":
                label = "🗜  ZIP file detected"
                if not HAS_PYZIPPER:
                    label += "  (AES requires pyzipper)"
            elif ft == "pdf":
                label = "📄  PDF file detected"
                if not HAS_PIKEPDF:
                    label += "  ⚠ pikepdf not installed"
            else:
                label = "⚠  Unknown file type"
            self._filetype_label.config(text=label)

    def _browse_wordlist(self, var=None):
        path = filedialog.askopenfilename(
            title="Select wordlist",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if path:
            if var:
                var.set(path)
            else:
                self._wl_var.set(path)

    # ── mode tab sync ─────────────────────────
    def _on_mode_change(self):
        idx = {"dictionary": 0, "bruteforce": 1, "hybrid": 2}[self._mode_var.get()]
        self._nb.select(idx)

    # ── start / stop ──────────────────────────
    def _start(self):
        file_path = self._file_var.get().strip()
        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", "Please select a valid target file.")
            return

        file_type = detect_file_type(file_path)
        if file_type == "unknown":
            messagebox.showerror("Error", "Only .zip and .pdf files are supported.")
            return
        if file_type == "pdf" and not HAS_PIKEPDF:
            messagebox.showerror("Missing library", "PDF cracking requires pikepdf.\n\npip install pikepdf")
            return

        mode = self._mode_var.get()

        # validate inputs per mode
        if mode in ("dictionary", "hybrid"):
            wl = (self._wl_var if mode == "dictionary" else self._hyb_wl).get().strip()
            if not wl or not os.path.exists(wl):
                messagebox.showerror("Error", "Please select a valid wordlist file.")
                return
        if mode == "bruteforce":
            cs = self._build_charset()
            if not cs:
                messagebox.showerror("Error", "Select at least one character set.")
                return

        # reset UI
        self._stop_event.clear()
        while not self._result_q.empty(): self._result_q.get_nowait()
        while not self._progress_q.empty(): self._progress_q.get_nowait()
        self._pbar["value"] = 0
        self._pct_var.set("")
        self._tried_var.set("0")
        self._speed_var.set("—")
        self._elapsed_var.set("0s")
        self._last_pwd_var.set("—")
        self._result_var.set("Running…")
        self._result_color_lbl.config(fg=TEXT)
        self._copy_btn.config(state="disabled")
        self._start_btn.config(state="disabled")
        self._stop_btn.config(state="normal")
        self._status_var.set("Running")
        self._running = True
        self._start_time = time.time()
        self._tried_count = 0

        self._log(f"▶ Starting {mode} attack on {os.path.basename(file_path)} ({file_type.upper()})", color=TEAL)

        # launch thread
        kwargs = dict(
            path=file_path, file_type=file_type,
            result_q=self._result_q, stop_event=self._stop_event, progress_q=self._progress_q
        )
        if mode == "dictionary":
            mutations = {
                "capitalize": self._mut_cap.get(),
                "leet":       self._mut_leet.get(),
                "append_numbers": self._mut_nums.get(),
                "append_special": self._mut_spec.get(),
            }
            t = threading.Thread(target=dictionary_attack,
                                  kwargs={**kwargs, "wordlist_path": self._wl_var.get(),
                                          "mutations": mutations}, daemon=True)
        elif mode == "bruteforce":
            cs = self._build_charset()
            t = threading.Thread(target=bruteforce_attack,
                                  kwargs={**kwargs, "charset": cs,
                                          "min_len": self._len_min.get(),
                                          "max_len": self._len_max.get()}, daemon=True)
        else:  # hybrid
            cs = self._build_hybrid_charset()
            t = threading.Thread(target=hybrid_attack,
                                  kwargs={**kwargs, "wordlist_path": self._hyb_wl.get(),
                                          "charset": cs,
                                          "affix_len": self._hyb_affix.get()}, daemon=True)
        t.start()

    def _stop(self):
        self._stop_event.set()
        self._log("■ Stop requested…", color=GOLD)

    def _build_charset(self):
        cs = ""
        if self._cs_lower.get():   cs += string.ascii_lowercase
        if self._cs_upper.get():   cs += string.ascii_uppercase
        if self._cs_digits.get():  cs += string.digits
        if self._cs_space.get():   cs += " "
        if self._cs_special.get(): cs += "!@#$%^&*()-_+=[]{};:'\",.<>?/\\|`~"
        cs += self._cs_custom.get()
        return "".join(sorted(set(cs)))

    def _build_hybrid_charset(self):
        cs = ""
        if self._hyb_lower.get():  cs += string.ascii_lowercase
        if self._hyb_digits.get(): cs += string.digits
        if self._hyb_spec.get():   cs += "!@#$_-."
        return "".join(sorted(set(cs))) or string.digits

    # ── queue polling ─────────────────────────
    def _poll_queues(self):
        # consume progress updates
        tried = 0
        last_pwd = None
        total = -1
        while not self._progress_q.empty():
            item = self._progress_q.get_nowait()
            tried_new, total, last_pwd = item
            tried = tried_new

        if self._running and tried:
            self._tried_count = tried
            self._tried_var.set(f"{tried:,}")
            if last_pwd:
                self._last_pwd_var.set(last_pwd[:40])
            elapsed = time.time() - self._start_time
            self._elapsed_var.set(f"{elapsed:.0f}s")
            if elapsed > 0:
                self._speed_var.set(f"{tried/elapsed:,.0f} pwd/s")
            if total > 0:
                pct = min(tried / total * 100, 100)
                self._pbar["value"] = pct
                self._pct_var.set(f"{pct:.1f}%")
            else:
                self._pbar.config(mode="indeterminate")
                self._pbar.start(50)

        # consume result
        if not self._result_q.empty():
            status, value = self._result_q.get_nowait()
            self._running = False
            self._start_btn.config(state="normal")
            self._stop_btn.config(state="disabled")
            self._pbar.stop()
            elapsed = time.time() - self._start_time

            if status == "found":
                self._status_var.set("✔ Found!")
                self._result_var.set(f"🔑  Password found:\n{value}")
                self._result_color_lbl.config(fg=GREEN)
                self._copy_btn.config(state="normal")
                self._found_pwd = value
                self._pbar["value"] = 100
                self._pct_var.set("100%")
                self._log(f"✔ Password found: {value}  ({elapsed:.1f}s)", color=GREEN)
            elif status == "not_found":
                self._status_var.set("✘ Not found")
                self._result_var.set("✘  Password not found in search space.")
                self._result_color_lbl.config(fg=RED)
                self._log(f"✘ Exhausted search space. No match.  ({elapsed:.1f}s)", color=RED)
            elif status == "stopped":
                self._status_var.set("Stopped")
                self._result_var.set("■  Stopped by user.")
                self._result_color_lbl.config(fg=GOLD)
                self._log("■ Attack stopped by user.", color=GOLD)
            elif status == "error":
                self._status_var.set("Error")
                self._result_var.set(f"⚠  Error:\n{value}")
                self._result_color_lbl.config(fg=RED)
                self._log(f"⚠ Error: {value}", color=RED)

        self.after(150, self._poll_queues)

    # ── log helpers ───────────────────────────
    def _log(self, msg, color=None):
        self._log_box.config(state="normal")
        ts = time.strftime("%H:%M:%S")
        tag = {GREEN: "green", RED: "red", GOLD: "gold", TEAL: "teal", TEXT_DIM: "dimmed"}.get(color)
        self._log_box.insert("end", f"[{ts}] {msg}\n", tag or "")
        self._log_box.see("end")
        self._log_box.config(state="disabled")

    def _clear_log(self):
        self._log_box.config(state="normal")
        self._log_box.delete("1.0", "end")
        self._log_box.config(state="disabled")

    def _copy_result(self):
        if hasattr(self, "_found_pwd"):
            self.clipboard_clear()
            self.clipboard_append(self._found_pwd)
            self._log("📋 Password copied to clipboard.", color=TEXT_DIM)


# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = PasswordRecoveryApp()
    app.mainloop()
