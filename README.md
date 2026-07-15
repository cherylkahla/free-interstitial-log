# interstitial log

A dead-simple interstitial work log. Looks like Notepad. Behaves like a timestamping machine.

Interstitial journaling is the practice of writing a one-line note every time you switch tasks: what you just did, what you're about to do, what interrupted you. It's one of the few focus techniques that actually survives contact with an ADHD brain, because the entire transaction takes five seconds. The problem is that most tools make it a fifteen-second transaction, and that's enough friction to kill the habit.

This tool removes the friction. Open it, click, type, done. The timestamp is already there.

## What it does

Opens (or creates) today's log file automatically at `~/worklogs/YYYY-MM-DD.txt`. Click on an empty line and the current time is inserted with the cursor ready for your note. Press Enter and you get a new line with a fresh timestamp. It autosaves two seconds after you stop typing, and again on close, so there is no save step to forget.

Ctrl+S saves immediately. Ctrl+N starts a fresh untimed line, for headers or longer notes. The File menu lets you open the log folder, open an older log, or save a copy elsewhere.

Timestamps render in terminal green. Everything else stays out of your way.

## Why plain text files

Your logs are dated .txt files in a folder you own. No database, no sync service, no export lock-in. You can grep them, back them up, feed them to a script, or open them in literally anything, ten years from now.

## Running it

You need Python 3 with tkinter, which ships with the standard Windows and macOS installers. There are no other dependencies.

```
python interstitial_log.py
```

On most Linux distributions tkinter is a separate package, for example `sudo apt install python3-tk` on Debian or Ubuntu.

## Building a standalone .exe (Windows)

If you'd rather have a double-clickable app than a script, the included PyInstaller spec builds a single-file windowed executable:

```
pip install pyinstaller
pyinstaller interstitial_log.spec
```

The executable lands in `dist/interstitial_log.exe`. Pin it to your taskbar and forget Python is involved.

## The log format

```
Tuesday, 14 July 2026

08:42  coffee, triaging inbox
09:15  started on the client draft
09:58  interrupted: phone call, back in 10
10:12  back on the draft, restructured the intro
```

That's the whole format. Human-readable now, script-parseable later.

## License

MIT. Do what you want with it.
