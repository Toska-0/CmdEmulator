#!/usr/bin/env python3
"""CMDemu: a CMD-like interactive shell for Linux.

For maximum Windows CMD compatibility, CMDemu delegates to Wine's cmd.exe
when Wine is installed. Without Wine it provides a useful native fallback.
"""
from __future__ import annotations

import os
import platform
import shlex
import shutil
import subprocess
import sys
from pathlib import Path


VERSION = "1.0.0"


def find_wine() -> str | None:
    return shutil.which("wine") or shutil.which("wine64")


def launch_wine(wine: str, args: list[str]) -> int:
    cmd = [wine, "cmd.exe", *args]
    try:
        return subprocess.call(cmd)
    except KeyboardInterrupt:
        return 130


def win_path(value: str) -> Path:
    value = value.strip().strip('"').replace("\\", "/")
    if len(value) >= 2 and value[1] == ":":
        drive = value[0].upper()
        rest = value[2:].lstrip("/")
        root = Path.home() / ".local/share/cmdemulator/drives" / drive
        return (root / rest).resolve()
    p = Path(value).expanduser()
    return p.resolve() if p.is_absolute() else (Path.cwd() / p).resolve()


class NativeCMD:
    def __init__(self) -> None:
        self.cwd = Path.cwd()
        self.env = dict(os.environ)
        self.running = True

    def prompt(self) -> str:
        shown = str(self.cwd).replace("/", "\\")
        return f"{shown}> "

    def run(self, line: str) -> None:
        line = line.strip()
        if not line:
            return
        try:
            parts = shlex.split(line, posix=False)
            parts = [p.strip('"') for p in parts]
        except ValueError as exc:
            print(f"The syntax of the command is incorrect: {exc}")
            return
        if not parts:
            return
        command, args = parts[0].lower(), parts[1:]
        try:
            self.dispatch(command, args, line)
        except PermissionError:
            print("Access is denied.")
        except FileNotFoundError as exc:
            print(f"The system cannot find the file specified: {exc.filename or ''}")
        except OSError as exc:
            print(f"Error: {exc}")

    def dispatch(self, cmd: str, args: list[str], raw: str) -> None:
        if cmd in ("exit", "quit"):
            self.running = False
        elif cmd in ("help", "/?"):
            print("""CMDemu native compatibility mode
Built-ins: help, ver, cls, dir, cd, chdir, echo, type, copy, move,
del, erase, ren, rename, mkdir, md, rmdir, rd, set, path, prompt,
whoami, hostname, date, time, tree, where, start, exit.
For full Windows CMD command compatibility, install Wine and run cmdemu.
""")
        elif cmd == "ver":
            print(f"Microsoft Windows [Version CMDemu {VERSION} - Linux backend]")
        elif cmd == "cls":
            os.system("clear")
        elif cmd in ("cd", "chdir"):
            if not args:
                print(str(self.cwd).replace("/", "\\"))
            else:
                target = win_path(args[0])
                if target.is_dir():
                    self.cwd = target
                    os.chdir(target)
                else:
                    print("The system cannot find the path specified.")
        elif cmd in ("dir", "ls"):
            target = win_path(args[0]) if args else self.cwd
            if not target.exists():
                print("File Not Found")
                return
            entries = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())) if target.is_dir() else [target]
            print(f" Directory of {target}")
            for p in entries:
                if p.is_dir():
                    print(f"{'':>20} <DIR>          {p.name}")
                else:
                    print(f"{p.stat().st_size:>20}                {p.name}")
            print(f"               {len(entries)} File(s)")
        elif cmd == "echo":
            print(" ".join(args))
        elif cmd in ("type", "cat"):
            for name in args:
                p = win_path(name)
                if p.is_file():
                    print(p.read_text(errors="replace"), end="")
                else:
                    print(f"The system cannot find the file {name}")
        elif cmd in ("mkdir", "md"):
            for name in args:
                win_path(name).mkdir(parents=True, exist_ok=True)
        elif cmd in ("rmdir", "rd"):
            for name in args:
                p = win_path(name)
                if p.is_dir():
                    shutil.rmtree(p)
                else:
                    print("The system cannot find the path specified.")
        elif cmd in ("del", "erase"):
            for name in args:
                p = win_path(name)
                if p.is_file():
                    p.unlink()
                elif p.is_dir():
                    print(f"{name} is a directory.")
                else:
                    print(f"Could Not Find {name}")
        elif cmd in ("copy", "move") and len(args) >= 2:
            src, dst = win_path(args[0]), win_path(args[1])
            if src.is_dir():
                print("The filename, directory name, or volume label syntax is incorrect.")
            elif cmd == "copy":
                shutil.copy2(src, dst / src.name if dst.is_dir() else dst)
            else:
                shutil.move(str(src), str(dst))
        elif cmd in ("ren", "rename") and len(args) == 2:
            win_path(args[0]).rename(win_path(args[1]))
        elif cmd == "set":
            if not args:
                for k, v in sorted(self.env.items()):
                    print(f"{k}={v}")
            else:
                item = " ".join(args)
                if "=" in item:
                    key, value = item.split("=", 1)
                    self.env[key] = value
        elif cmd == "path":
            if args:
                self.env["PATH"] = " ".join(args).split("=", 1)[-1]
            print(self.env.get("PATH", ""))
        elif cmd == "prompt":
            print("CMDemu prompt (custom PROMPT tokens are not implemented)")
        elif cmd == "whoami":
            print(subprocess.getoutput("id -un"))
        elif cmd == "hostname":
            print(platform.node())
        elif cmd in ("date", "time"):
            import datetime
            now = datetime.datetime.now()
            print(now.strftime("%x" if cmd == "date" else "%X"))
        elif cmd == "tree":
            target = win_path(args[0]) if args else self.cwd
            for root, dirs, files in os.walk(target):
                depth = len(Path(root).relative_to(target).parts)
                print("  " * depth + Path(root).name + "\\")
                for name in files:
                    print("  " * (depth + 1) + name)
        elif cmd == "where" and args:
            found = shutil.which(args[0])
            print(found or "INFO: Could not find files for the given pattern(s).")
        elif cmd == "start" and args:
            subprocess.Popen(args, cwd=self.cwd)
        else:
            executable = shutil.which(cmd)
            if executable:
                subprocess.run([executable, *args], cwd=self.cwd, env=self.env)
            else:
                print(f"'{cmd}' is not recognized as an internal or external command,\noperable program or batch file.")

    def loop(self) -> int:
        print("CMDemu native mode — install Wine for Windows CMD compatibility.")
        while self.running:
            try:
                self.run(input(self.prompt()))
            except EOFError:
                print()
                break
            except KeyboardInterrupt:
                print()
        return 0


def main() -> int:
    args = sys.argv[1:]
    if "--native" in args:
        args.remove("--native")
        return NativeCMD().loop()
    wine = find_wine()
    if wine:
        return launch_wine(wine, args)
    if args:
        print("Wine is required to pass command-line arguments to Windows cmd.exe.")
        print("Starting native mode instead.")
    else:
        print("Wine was not found. Starting CMDemu's native compatibility mode.")
        print("Install Wine to run the Windows CMD interpreter and batch files.")
    return NativeCMD().loop()


if __name__ == "__main__":
    raise SystemExit(main())
