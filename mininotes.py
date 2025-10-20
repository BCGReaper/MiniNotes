#!/usr/bin/env python3
"""
mininotes.py — tiny notes CLI (beginner friendly, single file)

Usage:
  python mininotes.py add "Buy milk"
  python mininotes.py list
  python mininotes.py search milk
  python mininotes.py delete 2
  python mininotes.py clear
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path.home() / ".mininotes.json"  # stores notes in your home folder


def _load() -> list[dict]:
    if not DB_PATH.exists():
        return []
    try:
        return json.loads(DB_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        # If the file was corrupted, fall back to empty
        return []


def _save(notes: list[dict]) -> None:
    DB_PATH.write_text(json.dumps(notes, indent=2), encoding="utf-8")


def add_note(text: str) -> dict:
    notes = _load()
    nid = (max((n["id"] for n in notes), default=0) + 1)
    note = {"id": nid, "text": text.strip(), "created": datetime.utcnow().isoformat(timespec="seconds") + "Z"}
    notes.append(note)
    _save(notes)
    return note


def list_notes() -> list[dict]:
    return _load()


def search_notes(query: str) -> list[dict]:
    q = query.lower()
    return [n for n in _load() if q in n["text"].lower()]


def delete_note(note_id: int) -> bool:
    notes = _load()
    new_notes = [n for n in notes if n["id"] != note_id]
    if len(new_notes) == len(notes):
        return False
    _save(new_notes)
    return True


def clear_notes() -> None:
    _save([])


def _print_table(rows: list[dict]) -> None:
    if not rows:
        print("No notes yet.")
        return
    # simple fixed-width table
    print(f"{'ID':<4} {'Created (UTC)':<20} Text")
    print("-" * 60)
    for n in rows:
        print(f"{n['id']:<4} {n['created']:<20} {n['text']}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Tiny notes CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="Add a note")
    p_add.add_argument("text", help="Note text (quote it if it has spaces)")

    sub.add_parser("list", help="List all notes")

    p_search = sub.add_parser("search", help="Search notes by text")
    p_search.add_argument("query", help="Search text")

    p_del = sub.add_parser("delete", help="Delete a note by ID")
    p_del.add_argument("id", type=int, help="Note ID")

    sub.add_parser("clear", help="Delete all notes")
    return p.parse_args()


def main() -> int:
    args = parse_args()

    if args.cmd == "add":
        note = add_note(args.text)
        print(f"Added note #{note['id']}: {note['text']}")
        return 0

    if args.cmd == "list":
        _print_table(list_notes())
        return 0

    if args.cmd == "search":
        _print_table(search_notes(args.query))
        return 0

    if args.cmd == "delete":
        ok = delete_note(args.id)
        if ok:
            print(f"Deleted note #{args.id}")
        else:
            print(f"Note #{args.id} not found.")
        return 0

    if args.cmd == "clear":
        clear_notes()
        print("All notes cleared.")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
