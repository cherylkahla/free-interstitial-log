#!/usr/bin/env python3
"""
interstitial_log.py: a dead-simple interstitial work log.

Looks like Notepad. Behaves like a timestamping machine.

- Opens (or creates) today's log file automatically: ~/worklogs/YYYY-MM-DD.txt
- Click on an empty line -> current time is inserted, cursor ready for your note
- Press Enter -> new line with a fresh timestamp
- Autosaves 2 seconds after you stop typing, and on close
- Ctrl+S saves immediately, Ctrl+N starts a fresh untimed line (for headers/notes)

No dependencies beyond Python's standard library.
"""

import os
import tkinter as tk
from tkinter import font as tkfont
from datetime import datetime

LOG_DIR = os.path.join(os.path.expanduser("~"), "worklogs")
AUTOSAVE_MS = 2000
TIME_FMT = "%H:%M"


class InterstitialLog(tk.Tk):
    def __init__(self):
        super().__init__()
        self.log_path = self._todays_file()
        self.title(f"interstitial - {os.path.basename(self.log_path)}")
        self.geometry("720x520")
        self.configure(bg="#1e1e1e")

        self._autosave_job = None
        self._build_ui()
        self._load_file()

    # ---------- setup ----------

    def _todays_file(self):
        os.makedirs(LOG_DIR, exist_ok=True)
        return os.path.join(LOG_DIR, datetime.now().strftime("%Y-%m-%d") + ".txt")

    def _build_ui(self):
        mono = tkfont.Font(family="Consolas", size=12)
        if "Consolas" not in tkfont.families():
            mono = tkfont.Font(family="Courier", size=12)

        self.text = tk.Text(
            self,
            font=mono,
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="#00FF41",
            selectbackground="#264f78",
            relief="flat",
            padx=14,
            pady=12,
            wrap="word",
            undo=True,
        )
        self.text.pack(fill="both", expand=True)

        # timestamps get the terminal-green treatment
        self.text.tag_configure("stamp", foreground="#00FF41")

        # status bar
        self.status = tk.Label(
            self,
            text="ready",
            anchor="w",
            bg="#161616",
            fg="#666666",
            font=(mono.actual("family"), 9),
            padx=10,
        )
        self.status.pack(fill="x", side="bottom")

        # menu bar
        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Save", accelerator="Ctrl+S", command=self._save_now)
        filemenu.add_command(label="Save a copy as…", command=self._save_copy)
        filemenu.add_separator()
        filemenu.add_command(label="Open log folder", command=self._open_folder)
        filemenu.add_command(label="Open an older log…", command=self._open_older)
        menubar.add_cascade(label="File", menu=filemenu)
        self.config(menu=menubar)

        # bindings
        self.text.bind("<Return>", self._on_enter)
        self.text.bind("<Button-1>", self._on_click)
        self.text.bind("<Key>", self._schedule_autosave)
        self.bind("<Control-s>", self._save_now)
        self.bind("<Control-n>", self._plain_newline)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_file(self):
        if os.path.exists(self.log_path):
            with open(self.log_path, "r", encoding="utf-8") as f:
                content = f.read()
            self.text.insert("1.0", content)
            self._restyle_stamps()
            self.text.mark_set("insert", "end")
        else:
            header = datetime.now().strftime("%A, %d %B %Y") + "\n\n"
            self.text.insert("1.0", header)
            self.text.mark_set("insert", "end")
        self.text.focus_set()

    # ---------- timestamp logic ----------

    def _stamp(self):
        return datetime.now().strftime(TIME_FMT) + "  "

    def _line_is_empty(self, index):
        line_start = self.text.index(f"{index} linestart")
        line_end = self.text.index(f"{index} lineend")
        return self.text.get(line_start, line_end).strip() == ""

    def _insert_stamp_at_cursor(self):
        start = self.text.index("insert")
        stamp = self._stamp()
        self.text.insert(start, stamp)
        self.text.tag_add("stamp", start, f"{start} + {len(stamp) - 2} chars")
        self._schedule_autosave()

    def _on_click(self, event):
        # let the click place the cursor first, then stamp if the line is empty
        self.after(1, self._maybe_stamp_after_click)

    def _maybe_stamp_after_click(self):
        if self._line_is_empty("insert"):
            self.text.mark_set("insert", "insert linestart")
            self._insert_stamp_at_cursor()

    def _on_enter(self, event):
        self.text.insert("insert", "\n")
        self._insert_stamp_at_cursor()
        self.text.see("insert")
        return "break"  # stop the default newline (we already added one)

    def _plain_newline(self, event=None):
        self.text.insert("insert", "\n")
        self.text.see("insert")
        return "break"

    def _restyle_stamps(self):
        """Re-apply green tag to anything that looks like HH:MM at line start."""
        line_count = int(self.text.index("end-1c").split(".")[0])
        for i in range(1, line_count + 1):
            line = self.text.get(f"{i}.0", f"{i}.end")
            if len(line) >= 5 and line[:2].isdigit() and line[2] == ":" and line[3:5].isdigit():
                self.text.tag_add("stamp", f"{i}.0", f"{i}.5")

    # ---------- saving ----------

    def _schedule_autosave(self, event=None):
        if self._autosave_job:
            self.after_cancel(self._autosave_job)
        self._autosave_job = self.after(AUTOSAVE_MS, self._save_now)

    def _save_now(self, event=None):
        content = self.text.get("1.0", "end-1c")
        with open(self.log_path, "w", encoding="utf-8") as f:
            f.write(content)
        self.status.config(text=f"saved {datetime.now().strftime('%H:%M:%S')} → {self.log_path}")
        self._autosave_job = None
        return "break"

    def _save_copy(self):
        from tkinter import filedialog
        dest = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=os.path.basename(self.log_path),
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if dest:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(self.text.get("1.0", "end-1c"))
            self.status.config(text=f"copy saved → {dest}")

    def _open_folder(self):
        import subprocess, sys
        if sys.platform == "win32":
            os.startfile(LOG_DIR)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", LOG_DIR])
        else:
            subprocess.Popen(["xdg-open", LOG_DIR])

    def _open_older(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            initialdir=LOG_DIR,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if path:
            self._save_now()  # save today's work first
            self.log_path = path
            self.text.delete("1.0", "end")
            self._load_file()
            self.title(f"interstitial - {os.path.basename(path)}")

    def _on_close(self):
        self._save_now()
        self.destroy()


if __name__ == "__main__":
    app = InterstitialLog()
    app.mainloop()
