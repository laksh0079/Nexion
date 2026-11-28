#!/usr/bin/env python3
"""
Nexion IDE — Official Desktop-Style Tkinter IDE for the Nexion Programming Language.

A complete, lightweight, themeable development environment built purely with
Python's standard library and Tkinter, designed for both Android (PyramIDE)
and conventional desktop platforms.
"""

from bisect import bisect_right
import contextlib
from dataclasses import dataclass
import io
import json
import os
import re
import tkinter as tk
from tkinter import filedialog
from tkinter import font as tkfont
from tkinter import messagebox
from tkinter import simpledialog
from tkinter import ttk

from nexion.nexion import run as run_nexion


# =============================================================================
# THEMES & SETTINGS PERSISTENCE
# =============================================================================

THEMES: dict[str, dict[str, str]] = {
    "VS Dark+": {
        "bg": "#1e1e1e",
        "panel": "#252526",
        "panel_dark": "#181818",
        "toolbar": "#2d2d2d",
        "border": "#3c3c3c",
        "fg": "#d4d4d4",
        "muted": "#858585",
        "accent": "#7040a0",
        "accent_hover": "#844db8",
        "green": "#2d8a55",
        "green_hover": "#36a264",
        "error": "#f48771",
        "warning": "#cca700",
        "ok": "#4ec9b0",
        "gutter_bg": "#1e1e1e",
        "gutter_fg": "#6e7681",
        "gutter_active_fg": "#c6c6c6",
        "line_highlight": "#2a2d2e",
        "selection_bg": "#264f78",
        "selection_fg": "#ffffff",
        "cursor": "#ffffff",
        "find_match_bg": "#515c6a",
        "find_current_bg": "#ea5c00",
        "bracket_match_bg": "#3a3d41",
        "bracket_unmatched_bg": "#5a1d1d",
        "error_line_bg": "#3a1d1d",
        "popup_bg": "#252526",
        "popup_sel_bg": "#04395e",
        "syn_keyword": "#c586c0",
        "syn_logical": "#c586c0",
        "syn_boolean": "#569cd6",
        "syn_builtin": "#dcdcaa",
        "syn_function": "#dcdcaa",
        "syn_string": "#ce9178",
        "syn_number": "#b5cea8",
        "syn_comment": "#6a9955",
        "syn_operator": "#d4d4d4",
    },
    "Nexion Midnight": {
        "bg": "#131118",
        "panel": "#1b1724",
        "panel_dark": "#0e0c12",
        "toolbar": "#231d30",
        "border": "#382e4d",
        "fg": "#e4dff0",
        "muted": "#8e84a6",
        "accent": "#8b2654",
        "accent_hover": "#a63066",
        "green": "#2d8a55",
        "green_hover": "#36a264",
        "error": "#ff7b93",
        "warning": "#e5b567",
        "ok": "#64d8cb",
        "gutter_bg": "#131118",
        "gutter_fg": "#63597a",
        "gutter_active_fg": "#d2c7eb",
        "line_highlight": "#211c2d",
        "selection_bg": "#48265c",
        "selection_fg": "#ffffff",
        "cursor": "#ff79c6",
        "find_match_bg": "#4a3566",
        "find_current_bg": "#b8326a",
        "bracket_match_bg": "#352b4a",
        "bracket_unmatched_bg": "#5c1d30",
        "error_line_bg": "#3d1626",
        "popup_bg": "#1b1724",
        "popup_sel_bg": "#48265c",
        "syn_keyword": "#d870a8",
        "syn_logical": "#c792ea",
        "syn_boolean": "#82aaff",
        "syn_builtin": "#ffcb6b",
        "syn_function": "#b388ff",
        "syn_string": "#f09383",
        "syn_number": "#c3e88d",
        "syn_comment": "#6b6185",
        "syn_operator": "#d7cde8",
    },
    "Monokai Pro": {
        "bg": "#2d2a2e",
        "panel": "#221f22",
        "panel_dark": "#19181a",
        "toolbar": "#353236",
        "border": "#49464a",
        "fg": "#fcfcfa",
        "muted": "#939293",
        "accent": "#ab9df2",
        "accent_hover": "#bcb0f7",
        "green": "#2d8a55",
        "green_hover": "#36a264",
        "error": "#ff6188",
        "warning": "#ffd866",
        "ok": "#a9dc76",
        "gutter_bg": "#2d2a2e",
        "gutter_fg": "#727072",
        "gutter_active_fg": "#fcfcfa",
        "line_highlight": "#383539",
        "selection_bg": "#5b595c",
        "selection_fg": "#ffffff",
        "cursor": "#fcfcfa",
        "find_match_bg": "#5b595c",
        "find_current_bg": "#fc9867",
        "bracket_match_bg": "#49464a",
        "bracket_unmatched_bg": "#662838",
        "error_line_bg": "#4a232d",
        "popup_bg": "#221f22",
        "popup_sel_bg": "#49464a",
        "syn_keyword": "#ff6188",
        "syn_logical": "#ff6188",
        "syn_boolean": "#ab9df2",
        "syn_builtin": "#78dce8",
        "syn_function": "#a9dc76",
        "syn_string": "#ffd866",
        "syn_number": "#ab9df2",
        "syn_comment": "#727072",
        "syn_operator": "#ff6188",
    },
    "Nord Dark": {
        "bg": "#2e3440",
        "panel": "#272c36",
        "panel_dark": "#20242c",
        "toolbar": "#3b4252",
        "border": "#4c566a",
        "fg": "#eceff4",
        "muted": "#818c9c",
        "accent": "#5e81ac",
        "accent_hover": "#81a1c1",
        "green": "#2d8a55",
        "green_hover": "#36a264",
        "error": "#bf616a",
        "warning": "#ebcb8b",
        "ok": "#a3be8c",
        "gutter_bg": "#2e3440",
        "gutter_fg": "#616e88",
        "gutter_active_fg": "#eceff4",
        "line_highlight": "#3b4252",
        "selection_bg": "#434c5e",
        "selection_fg": "#eceff4",
        "cursor": "#d8dee9",
        "find_match_bg": "#4c566a",
        "find_current_bg": "#d08770",
        "bracket_match_bg": "#434c5e",
        "bracket_unmatched_bg": "#5c2c32",
        "error_line_bg": "#46292e",
        "popup_bg": "#272c36",
        "popup_sel_bg": "#434c5e",
        "syn_keyword": "#81a1c1",
        "syn_logical": "#81a1c1",
        "syn_boolean": "#b48ead",
        "syn_builtin": "#88c0d0",
        "syn_function": "#8fbcbb",
        "syn_string": "#a3be8c",
        "syn_number": "#b48ead",
        "syn_comment": "#616e88",
        "syn_operator": "#81a1c1",
    },
    "Solarized Light": {
        "bg": "#fdf6e3",
        "panel": "#eee8d5",
        "panel_dark": "#f5efdc",
        "toolbar": "#e6dfc8",
        "border": "#ccc4ad",
        "fg": "#3b474d",
        "muted": "#7d898c",
        "accent": "#268bd2",
        "accent_hover": "#1e74b3",
        "green": "#2d8a55",
        "green_hover": "#36a264",
        "error": "#dc322f",
        "warning": "#b58900",
        "ok": "#2aa198",
        "gutter_bg": "#fdf6e3",
        "gutter_fg": "#93a1a1",
        "gutter_active_fg": "#3b474d",
        "line_highlight": "#f2ebd4",
        "selection_bg": "#cbe0ec",
        "selection_fg": "#073642",
        "cursor": "#073642",
        "find_match_bg": "#d8d0b8",
        "find_current_bg": "#cb4b16",
        "bracket_match_bg": "#dfd7be",
        "bracket_unmatched_bg": "#f5c2c0",
        "error_line_bg": "#fae1df",
        "popup_bg": "#eee8d5",
        "popup_sel_bg": "#cbe0ec",
        "syn_keyword": "#859900",
        "syn_logical": "#859900",
        "syn_boolean": "#d33682",
        "syn_builtin": "#268bd2",
        "syn_function": "#268bd2",
        "syn_string": "#2aa198",
        "syn_number": "#d33682",
        "syn_comment": "#93a1a1",
        "syn_operator": "#586e75",
    },
}

DEFAULT_THEME_NAME = "VS Dark+"
DEFAULT_FONT_SIZE = 11
MIN_FONT_SIZE = 8
MAX_FONT_SIZE = 26


class SettingsStore:
    """Best-effort JSON persistence for user theme, font, and recent files."""

    MAX_RECENT = 10

    def __init__(self) -> None:
        self.path = os.path.join(os.path.expanduser("~"), ".nexion_ide.json")
        self.data: dict = {
            "theme": DEFAULT_THEME_NAME,
            "font_family": "",
            "font_size": DEFAULT_FONT_SIZE,
            "recent_files": [],
            "project_dir": "",
        }
        self.load()

    def load(self) -> None:
        try:
            if os.path.isfile(self.path):
                with open(self.path, "r", encoding="utf-8") as handle:
                    loaded = json.load(handle)
                if isinstance(loaded, dict):
                    self.data.update(loaded)
        except Exception:
            pass

    def save(self) -> None:
        try:
            with open(self.path, "w", encoding="utf-8") as handle:
                json.dump(self.data, handle, indent=2)
        except Exception:
            pass

    @property
    def theme_name(self) -> str:
        name = self.data.get("theme", DEFAULT_THEME_NAME)
        return name if name in THEMES else DEFAULT_THEME_NAME

    @theme_name.setter
    def theme_name(self, value: str) -> None:
        if value in THEMES:
            self.data["theme"] = value
            self.save()

    @property
    def font_family(self) -> str:
        return str(self.data.get("font_family", ""))

    @font_family.setter
    def font_family(self, value: str) -> None:
        self.data["font_family"] = value
        self.save()

    @property
    def font_size(self) -> int:
        try:
            size = int(self.data.get("font_size", DEFAULT_FONT_SIZE))
            return max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, size))
        except (TypeError, ValueError):
            return DEFAULT_FONT_SIZE

    @font_size.setter
    def font_size(self, value: int) -> None:
        self.data["font_size"] = max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, int(value)))
        self.save()

    @property
    def recent_files(self) -> list[str]:
        raw = self.data.get("recent_files", [])
        if not isinstance(raw, list):
            return []
        return [p for p in raw if isinstance(p, str)]

    def add_recent_file(self, file_path: str) -> None:
        norm = os.path.abspath(file_path)
        items = [p for p in self.recent_files if os.path.abspath(p) != norm]
        items.insert(0, norm)
        self.data["recent_files"] = items[: self.MAX_RECENT]
        self.save()

    def remove_recent_file(self, file_path: str) -> None:
        norm = os.path.abspath(file_path)
        items = [p for p in self.recent_files if os.path.abspath(p) != norm]
        if len(items) != len(self.recent_files):
            self.data["recent_files"] = items
            self.save()

    @property
    def project_dir(self) -> str:
        raw = self.data.get("project_dir", "")
        if isinstance(raw, str) and raw and os.path.isdir(raw):
            return raw
        return os.getcwd()

    @project_dir.setter
    def project_dir(self, value: str) -> None:
        if value and os.path.isdir(value):
            self.data["project_dir"] = os.path.abspath(value)
            self.save()


def discover_monospace_fonts(root: tk.Tk) -> list[str]:
    """Return an ordered list of available monospace font families."""
    preferred = [
        "JetBrains Mono",
        "Fira Code",
        "Cascadia Code",
        "Consolas",
        "DejaVu Sans Mono",
        "Liberation Mono",
        "Droid Sans Mono",
        "Roboto Mono",
        "Noto Sans Mono",
        "Ubuntu Mono",
        "Menlo",
        "Monaco",
        "Courier New",
    ]
    found: list[str] = []
    seen: set[str] = set()

    try:
        all_families = sorted(set(tkfont.families(root)), key=str.lower)
    except tk.TclError:
        all_families = []

    available_set = set(all_families)
    for fam in preferred:
        if fam in available_set and fam not in seen:
            found.append(fam)
            seen.add(fam)

    for fam in all_families:
        if fam in seen or fam.startswith("@"):
            continue
        low = fam.lower()
        if "mono" in low or "code" in low or "console" in low or "courier" in low:
            found.append(fam)
            seen.add(fam)
            continue
        try:
            if tkfont.Font(root=root, family=fam, size=10).metrics("fixed") == 1:
                found.append(fam)
                seen.add(fam)
        except tk.TclError:
            continue

    if "TkFixedFont" not in seen:
        found.append("TkFixedFont")

    return found


def resolve_ui_font(root: tk.Tk, size: int = 10, bold: bool = False) -> tuple:
    """Select a clean sans-serif UI font with safe fallback."""
    preferred = (
        "Segoe UI",
        "Roboto",
        "DejaVu Sans",
        "Liberation Sans",
        "Helvetica Neue",
        "Arial",
    )
    weight = "bold" if bold else "normal"
    try:
        available = set(tkfont.families(root))
        for family in preferred:
            if family in available:
                return (family, size, weight)
    except tk.TclError:
        pass
    return ("TkDefaultFont", size, weight)


# =============================================================================
# SOURCE MASKING & NEXION SYNTAX HIGHLIGHTER
# =============================================================================

def build_code_mask(content: str) -> list[bool]:
    """
    Return a boolean list where True marks executable code offsets and
    False marks characters inside `//` comments or string literals.
    """
    n = len(content)
    mask = [True] * n
    i = 0
    while i < n:
        ch = content[i]
        if ch == "/" and i + 1 < n and content[i + 1] == "/":
            while i < n and content[i] != "\n":
                mask[i] = False
                i += 1
            continue
        if ch in ('"', "'"):
            quote = ch
            mask[i] = False
            i += 1
            while i < n and content[i] != "\n":
                mask[i] = False
                if content[i] == "\\":
                    i += 1
                    if i < n and content[i] != "\n":
                        mask[i] = False
                        i += 1
                    continue
                if content[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        i += 1
    return mask


class NexionHighlighter:
    """
    Debounced, single-pass regex syntax highlighter for Nexion.

    Comments and strings match first so keywords, numbers, or operators
    inside strings or comments are never mis-highlighted.
    """

    TOKEN_RULES = [
        ("comment", r"//[^\n]*"),
        ("string", r'"(?:\\.|[^"\\\n])*(?:"|$)|\'(?:\\.|[^\'\\\n])*(?:\'|$)'),
        ("number", r"\b\d+(?:\.\d+)?\b"),
        ("keyword", r"\b(?:let|if|else|while|exit|next|fun|return)\b"),
        ("logical", r"\b(?:and|or|not|in)\b"),
        ("boolean", r"\b(?:true|false|none)\b"),
        ("builtin", r"\b(?:say|length|typeOf|toString)\b"),
        ("function", r"\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\()"),
        ("operator", r"\*\*|==|!=|>=|<=|[+\-*/%=><]"),
    ]

    MASTER_PATTERN = re.compile(
        "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_RULES)
    )

    TAG_TO_THEME_KEY = {
        "comment": "syn_comment",
        "string": "syn_string",
        "number": "syn_number",
        "keyword": "syn_keyword",
        "logical": "syn_logical",
        "boolean": "syn_boolean",
        "builtin": "syn_builtin",
        "function": "syn_function",
        "operator": "syn_operator",
    }

    PRIORITY_TAGS = (
        "bracket_match",
        "bracket_unmatched",
        "find_match",
        "find_current",
        "sel",
    )

    def __init__(
        self,
        text_widget: tk.Text,
        theme: dict[str, str],
        delay_ms: int = 85,
    ) -> None:
        self.text = text_widget
        self.theme = theme
        self.delay_ms = delay_ms
        self._after_id: str | None = None
        self.apply_theme(theme)

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        for tag_name, theme_key in self.TAG_TO_THEME_KEY.items():
            self.text.tag_configure(tag_name, foreground=theme[theme_key])
        self.text.tag_raise("sel")

    def schedule(self) -> None:
        """Debounce highlighting updates during rapid typing."""
        if self._after_id is not None:
            try:
                self.text.after_cancel(self._after_id)
            except tk.TclError:
                pass
        self._after_id = self.text.after(self.delay_ms, self.highlight_now)

    def highlight_now(self) -> None:
        """Apply syntax tags across the current document efficiently."""
        if self._after_id is not None:
            try:
                self.text.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None
        if not self.text.winfo_exists():
            return

        content = self.text.get("1.0", "end-1c")

        for tag_name in self.TAG_TO_THEME_KEY:
            self.text.tag_remove(tag_name, "1.0", "end")

        if not content:
            return

        line_starts = [0]
        idx = content.find("\n")
        while idx != -1:
            line_starts.append(idx + 1)
            idx = content.find("\n", idx + 1)

        def offset_to_index(offset: int) -> str:
            line_idx = bisect_right(line_starts, offset) - 1
            col = offset - line_starts[line_idx]
            return f"{line_idx + 1}.{col}"

        tag_ranges: dict[str, list[str]] = {name: [] for name in self.TAG_TO_THEME_KEY}

        for match in self.MASTER_PATTERN.finditer(content):
            tag_name = match.lastgroup
            if tag_name:
                start_pos = offset_to_index(match.start())
                end_pos = offset_to_index(match.end())
                tag_ranges[tag_name].extend((start_pos, end_pos))

        for tag_name, ranges in tag_ranges.items():
            if ranges:
                self.text.tag_add(tag_name, *ranges)

        existing_tags = set(self.text.tag_names())
        for priority_tag in self.PRIORITY_TAGS:
            if priority_tag in existing_tags:
                self.text.tag_raise(priority_tag)


# =============================================================================
# NEXION INTELLISENSE / AUTOCOMPLETE
# =============================================================================

@dataclass(frozen=True)
class CompletionItem:
    """Single autocomplete suggestion candidate."""

    label: str
    insert_text: str
    kind: str
    detail: str
    priority: int


class NexionCompleter:
    """
    Context-aware Nexion completion engine.

    Extracts declared variables (`let`), user-defined functions (`fun` +
    parameter signatures), function parameters, built-in functions, and
    keywords while excluding comments and strings.
    """

    KEYWORDS: tuple[tuple[str, str, str, str], ...] = (
        ("let", "let", "keyword", "Declare variable"),
        ("if", "if", "keyword", "Conditional branch"),
        ("else", "else", "keyword", "Alternative branch"),
        ("while", "while", "keyword", "Conditional loop"),
        ("exit", "exit", "keyword", "Exit loop"),
        ("next", "next", "keyword", "Next iteration"),
        ("fun", "fun", "keyword", "Declare function"),
        ("return", "return", "keyword", "Return value"),
        ("and", "and", "keyword", "Logical AND"),
        ("or", "or", "keyword", "Logical OR"),
        ("not", "not", "keyword", "Logical NOT"),
        ("in", "in", "keyword", "Membership check"),
        ("true", "true", "const", "Boolean true"),
        ("false", "false", "const", "Boolean false"),
        ("none", "none", "const", "Null value"),
    )

    BUILTINS: tuple[tuple[str, str, str, str], ...] = (
        ("say", "say(", "builtin", "say(value) — Print output"),
        ("length", "length(", "builtin", "length(item) — Collection/string length"),
        ("typeOf", "typeOf(", "builtin", "typeOf(value) — Type name"),
        ("toString", "toString(", "builtin", "toString(value) — Convert to string"),
    )

    VAR_DECL_RE = re.compile(r"\blet\s+([A-Za-z_][A-Za-z0-9_]*)\b")
    FUN_DECL_RE = re.compile(r"\bfun\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)")
    WORD_PREFIX_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)$")
    DECL_CONTEXT_RE = re.compile(r"\b(?:let|fun)\s+[A-Za-z_][A-Za-z0-9_]*$")

    @classmethod
    def get_completions(
        cls,
        source: str,
        cursor_offset: int,
        manual: bool = False,
    ) -> tuple[str, list[CompletionItem]]:
        mask = build_code_mask(source)
        if cursor_offset > 0 and cursor_offset - 1 < len(mask) and not mask[cursor_offset - 1]:
            return "", []

        before_cursor = source[:cursor_offset]
        line_before = before_cursor.rsplit("\n", 1)[-1]

        if not manual and cls.DECL_CONTEXT_RE.search(line_before):
            return "", []

        match = cls.WORD_PREFIX_RE.search(line_before)
        prefix = match.group(1) if match else ""
        if not prefix and not manual:
            return "", []

        sanitized = "".join(ch if mask[idx] else " " for idx, ch in enumerate(source))
        seen: dict[str, CompletionItem] = {}

        # 1. User-defined functions and their parameters
        for fn_match in cls.FUN_DECL_RE.finditer(sanitized):
            fn_name = fn_match.group(1)
            raw_params = fn_match.group(2).strip()
            params = [p.strip() for p in raw_params.split(",") if p.strip()]
            signature = f"{fn_name}({', '.join(params)})"
            insert_txt = f"{fn_name}()" if not params else f"{fn_name}("
            seen[fn_name] = CompletionItem(
                label=signature,
                insert_text=insert_txt,
                kind="func",
                detail="User function",
                priority=1,
            )
            for param in params:
                if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", param) and param not in seen:
                    seen[param] = CompletionItem(
                        label=param,
                        insert_text=param,
                        kind="param",
                        detail=f"Parameter of {fn_name}",
                        priority=2,
                    )

        # 2. Declared variables
        for var_match in cls.VAR_DECL_RE.finditer(sanitized):
            var_name = var_match.group(1)
            if var_name not in seen:
                seen[var_name] = CompletionItem(
                    label=var_name,
                    insert_text=var_name,
                    kind="var",
                    detail="Variable",
                    priority=1,
                )

        # 3. Built-in functions
        for name, ins, kind, detail in cls.BUILTINS:
            if name not in seen:
                seen[name] = CompletionItem(
                    label=f"{name}()",
                    insert_text=ins,
                    kind=kind,
                    detail=detail,
                    priority=3,
                )

        # 4. Keywords & constants
        for name, ins, kind, detail in cls.KEYWORDS:
            if name not in seen:
                seen[name] = CompletionItem(
                    label=name,
                    insert_text=ins,
                    kind=kind,
                    detail=detail,
                    priority=4,
                )

        if not prefix:
            items = sorted(seen.values(), key=lambda it: (it.priority, it.label.lower()))
            return "", items

        p_lower = prefix.lower()
        prefix_matches: list[CompletionItem] = []
        sub_matches: list[CompletionItem] = []

        for item in seen.values():
            base_name = item.insert_text.rstrip("()")
            if base_name == prefix and item.kind in ("var", "param"):
                continue
            b_lower = base_name.lower()
            if b_lower.startswith(p_lower):
                prefix_matches.append(item)
            elif len(p_lower) >= 2 and p_lower in b_lower:
                sub_matches.append(item)

        prefix_matches.sort(
            key=lambda it: (0 if it.label.startswith(prefix) else 1, it.priority, it.label.lower())
        )
        sub_matches.sort(key=lambda it: (it.priority, it.label.lower()))
        return prefix, prefix_matches + sub_matches


class AutocompletePopup(tk.Frame):
    """
    Android-safe in-editor floating autocomplete popup.

    Uses `.place()` inside the editor frame rather than a `Toplevel` so it
    never steals focus or expands full-screen on Android window managers.
    """

    KIND_BADGES = {
        "var": "var",
        "func": "fn ",
        "param": "arg",
        "builtin": "lib",
        "keyword": "key",
        "const": "val",
    }

    def __init__(
        self,
        parent: tk.Widget,
        text_widget: tk.Text,
        theme: dict[str, str],
        code_font: tuple[str, int],
        ui_font: tuple,
        on_accept,
    ) -> None:
        super().__init__(
            parent,
            bg=theme["popup_bg"],
            highlightbackground=theme["accent"],
            highlightthickness=1,
            bd=0,
        )
        self.text = text_widget
        self.theme = theme
        self.code_font = code_font
        self.ui_font = ui_font
        self.on_accept = on_accept

        self.items: list[CompletionItem] = []
        self.prefix: str = ""
        self._visible: bool = False

        self.listbox = tk.Listbox(
            self,
            bg=theme["popup_bg"],
            fg=theme["fg"],
            selectbackground=theme["popup_sel_bg"],
            selectforeground="#ffffff",
            activestyle="none",
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=self.code_font,
            exportselection=False,
        )
        self.listbox.pack(side="top", fill="both", expand=True, padx=2, pady=2)

        self.detail_label = tk.Label(
            self,
            text="",
            bg=theme["panel_dark"],
            fg=theme["muted"],
            font=self.ui_font,
            anchor="w",
            padx=6,
            pady=2,
        )
        self.detail_label.pack(side="bottom", fill="x")

        self.listbox.bind("<<ListboxSelect>>", self._on_listbox_select)
        self.listbox.bind("<ButtonRelease-1>", self._on_click_accept)
        self.listbox.bind("<Return>", lambda _e: self.accept_selection())

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["popup_bg"], highlightbackground=theme["accent"])
        self.listbox.configure(
            bg=theme["popup_bg"],
            fg=theme["fg"],
            selectbackground=theme["popup_sel_bg"],
            selectforeground="#ffffff",
        )
        self.detail_label.configure(bg=theme["panel_dark"], fg=theme["muted"])

    def apply_font(self, code_font: tuple[str, int]) -> None:
        self.code_font = code_font
        self.listbox.configure(font=code_font)

    def is_visible(self) -> bool:
        return self._visible and self.winfo_ismapped()

    def show(self, prefix: str, items: list[CompletionItem]) -> None:
        if not items:
            self.hide()
            return

        self.prefix = prefix
        self.items = items[:12]

        self.listbox.delete(0, "end")
        max_len = 24
        for item in self.items:
            badge = self.KIND_BADGES.get(item.kind, "sym")
            row_text = f"[{badge}] {item.label}"
            max_len = max(max_len, len(row_text) + 2)
            self.listbox.insert("end", row_text)

        rows = min(len(self.items), 7)
        self.listbox.configure(height=rows, width=min(max_len, 42))
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(0)
        self.listbox.activate(0)
        self._update_detail(0)

        self.text.see("insert")
        bbox = self.text.bbox("insert")
        if bbox is None:
            self.hide()
            return

        x, y, _w, line_h = bbox
        x += self.text.winfo_x()
        y += self.text.winfo_y()

        self.update_idletasks()
        popup_w = max(self.winfo_reqwidth(), 220)
        popup_h = max(self.winfo_reqheight(), 80)

        parent_w = max(self.master.winfo_width(), 260)
        parent_h = max(self.master.winfo_height(), 160)

        place_x = min(max(4, x), max(4, parent_w - popup_w - 8))
        if y + line_h + popup_h + 6 <= parent_h:
            place_y = y + line_h + 2
        else:
            place_y = max(4, y - popup_h - 2)

        self.place(x=place_x, y=place_y)
        self.lift()
        self._visible = True

    def hide(self) -> None:
        self._visible = False
        if self.winfo_ismapped():
            self.place_forget()

    def move_selection(self, delta: int) -> None:
        if not self.items:
            return
        cur = self.listbox.curselection()
        idx = cur[0] if cur else 0
        new_idx = (idx + delta) % len(self.items)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(new_idx)
        self.listbox.activate(new_idx)
        self.listbox.see(new_idx)
        self._update_detail(new_idx)

    def _on_listbox_select(self, _event=None) -> None:
        cur = self.listbox.curselection()
        if cur:
            self._update_detail(cur[0])

    def _update_detail(self, index: int) -> None:
        if 0 <= index < len(self.items):
            self.detail_label.configure(text=self.items[index].detail)

    def _on_click_accept(self, _event=None) -> str:
        self.accept_selection()
        return "break"

    def accept_selection(self) -> bool:
        if not self.is_visible() or not self.items:
            return False
        cur = self.listbox.curselection()
        idx = cur[0] if cur else 0
        chosen = self.items[idx]
        prefix = self.prefix
        self.hide()
        if callable(self.on_accept):
            self.on_accept(prefix, chosen)
        return True


# =============================================================================
# LINE NUMBER GUTTER
# =============================================================================

class LineNumberCanvas(tk.Canvas):
    """
    Synchronized line-number gutter for a Tkinter Text widget.

    Uses `Text.dlineinfo()` over visible viewport lines so line numbers stay
    aligned with wrapped lines and remain fast on large files.
    """

    def __init__(
        self,
        parent: tk.Widget,
        text_widget: tk.Text,
        theme: dict[str, str],
        font: tuple[str, int],
        **kwargs,
    ) -> None:
        super().__init__(
            parent,
            width=48,
            bg=theme["gutter_bg"],
            highlightthickness=0,
            bd=0,
            **kwargs,
        )
        self.text = text_widget
        self.theme = theme
        self.font = font
        self._line_map: dict[int, int] = {}

        self.bind("<Button-1>", self._on_click)
        self.bind("<B1-Motion>", self._on_drag)

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["gutter_bg"])
        self.redraw()

    def set_font(self, font: tuple[str, int]) -> None:
        self.font = font
        self.redraw()

    def redraw(self) -> None:
        """Render visible line numbers and adjust gutter width dynamically."""
        if not self.winfo_ismapped() or not self.text.winfo_exists():
            return

        self.delete("all")
        self._line_map.clear()

        total_lines = int(self.text.index("end-1c").split(".")[0])
        digits = max(3, len(str(total_lines)))
        char_w = max(8, tkfont.Font(font=self.font).measure("0"))
        desired_width = digits * char_w + 18
        if int(self.cget("width")) != desired_width:
            self.configure(width=desired_width)

        try:
            current_line = int(self.text.index("insert").split(".")[0])
        except (tk.TclError, ValueError):
            current_line = 1

        height = self.winfo_height()
        self.create_line(
            desired_width - 1,
            0,
            desired_width - 1,
            height,
            fill=self.theme["border"],
        )

        index = self.text.index("@0,0")
        while True:
            dline = self.text.dlineinfo(index)
            if dline is None:
                break

            y = dline[1]
            line_height = dline[3]
            line_num = int(index.split(".")[0])
            is_current = line_num == current_line

            if is_current:
                self.create_rectangle(
                    0,
                    y,
                    desired_width - 1,
                    y + line_height,
                    fill=self.theme["line_highlight"],
                    outline="",
                )

            self.create_text(
                desired_width - 10,
                y + line_height // 2,
                anchor="e",
                text=str(line_num),
                fill=(
                    self.theme["gutter_active_fg"]
                    if is_current
                    else self.theme["gutter_fg"]
                ),
                font=self.font,
            )
            self._line_map[y] = line_num

            next_index = self.text.index(f"{index}+1line")
            if self.text.compare(next_index, "==", index):
                break
            index = next_index

    def _y_to_line(self, y: int) -> int:
        try:
            index = self.text.index(f"@0,{y}")
            return int(index.split(".")[0])
        except (tk.TclError, ValueError):
            return 1

    def _on_click(self, event: tk.Event) -> None:
        line = self._y_to_line(event.y)
        total_lines = int(self.text.index("end-1c").split(".")[0])
        end_idx = "end-1c" if line >= total_lines else f"{line + 1}.0"
        self.text.focus_set()
        self.text.mark_set("insert", f"{line}.0")
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", f"{line}.0", end_idx)

    def _on_drag(self, event: tk.Event) -> None:
        line = self._y_to_line(event.y)
        anchor_line = int(self.text.index("insert").split(".")[0])
        start_line = min(anchor_line, line)
        end_line = max(anchor_line, line)
        total_lines = int(self.text.index("end-1c").split(".")[0])
        end_idx = "end-1c" if end_line >= total_lines else f"{end_line + 1}.0"
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", f"{start_line}.0", end_idx)


# =============================================================================
# IN-EDITOR FIND & REPLACE BAR
# =============================================================================

class FindReplaceBar(tk.Frame):
    """Collapsible search and replace bar for the code editor."""

    def __init__(
        self,
        parent: tk.Widget,
        text_widget: tk.Text,
        theme: dict[str, str],
        ui_font: tuple,
    ) -> None:
        super().__init__(
            parent,
            bg=theme["panel"],
            highlightbackground=theme["border"],
            highlightthickness=1,
            padx=8,
            pady=5,
        )
        self.text = text_widget
        self.theme = theme
        self.ui_font = ui_font
        self.matches: list[tuple[str, str]] = []
        self.current_idx: int = -1
        self.case_sensitive = tk.BooleanVar(value=False)
        self.replace_visible = False
        self._last_doc_version: int = -1

        self._build_ui()
        self.apply_theme(theme)

    def _build_ui(self) -> None:
        self.find_row = tk.Frame(self)
        self.find_row.pack(side="top", fill="x")

        self.expand_btn = tk.Button(
            self.find_row,
            text="▸",
            command=self._toggle_replace_row,
            relief="flat",
            bd=0,
            padx=4,
            pady=2,
            font=self.ui_font,
            cursor="hand2",
        )
        self.expand_btn.pack(side="left", padx=(0, 4))

        self.find_lbl = tk.Label(
            self.find_row,
            text="Find:",
            font=self.ui_font,
            width=7,
            anchor="w",
        )
        self.find_lbl.pack(side="left", padx=(0, 4))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.update_matches())

        self.entry = tk.Entry(
            self.find_row,
            textvariable=self.search_var,
            relief="flat",
            highlightthickness=1,
            font=self.ui_font,
            width=20,
        )
        self.entry.pack(side="left", padx=(0, 6), ipady=3)
        self.entry.bind("<Return>", lambda _e: self.find_next())
        self.entry.bind("<Shift-Return>", lambda _e: self.find_prev())
        self.entry.bind("<Escape>", lambda _e: self.hide())

        self.case_chk = tk.Checkbutton(
            self.find_row,
            text="Aa",
            variable=self.case_sensitive,
            command=self.update_matches,
            font=self.ui_font,
            bd=0,
            highlightthickness=0,
        )
        self.case_chk.pack(side="left", padx=(0, 6))

        self.prev_btn = tk.Button(
            self.find_row,
            text="Prev",
            command=self.find_prev,
            relief="flat",
            bd=0,
            padx=8,
            pady=2,
            font=self.ui_font,
            cursor="hand2",
        )
        self.prev_btn.pack(side="left", padx=2)

        self.next_btn = tk.Button(
            self.find_row,
            text="Next",
            command=self.find_next,
            relief="flat",
            bd=0,
            padx=8,
            pady=2,
            font=self.ui_font,
            cursor="hand2",
        )
        self.next_btn.pack(side="left", padx=2)

        self.count_label = tk.Label(
            self.find_row,
            text="",
            font=self.ui_font,
            width=11,
            anchor="w",
        )
        self.count_label.pack(side="left", padx=(8, 4))

        self.close_btn = tk.Button(
            self.find_row,
            text="✕",
            command=self.hide,
            relief="flat",
            bd=0,
            padx=8,
            pady=2,
            font=self.ui_font,
            cursor="hand2",
        )
        self.close_btn.pack(side="right")

        # Row 2: Replace controls
        self.replace_row = tk.Frame(self)
        self.spacer_lbl = tk.Label(self.replace_row, text="", width=2)
        self.spacer_lbl.pack(side="left", padx=(0, 4))

        self.replace_lbl = tk.Label(
            self.replace_row,
            text="Replace:",
            font=self.ui_font,
            width=7,
            anchor="w",
        )
        self.replace_lbl.pack(side="left", padx=(0, 4))

        self.replace_var = tk.StringVar()
        self.replace_entry = tk.Entry(
            self.replace_row,
            textvariable=self.replace_var,
            relief="flat",
            highlightthickness=1,
            font=self.ui_font,
            width=20,
        )
        self.replace_entry.pack(side="left", padx=(0, 6), ipady=3)
        self.replace_entry.bind("<Return>", lambda _e: self.replace_current())
        self.replace_entry.bind("<Escape>", lambda _e: self.hide())

        self.replace_btn = tk.Button(
            self.replace_row,
            text="Replace",
            command=self.replace_current,
            relief="flat",
            bd=0,
            padx=8,
            pady=2,
            font=self.ui_font,
            cursor="hand2",
        )
        self.replace_btn.pack(side="left", padx=2)

        self.replace_all_btn = tk.Button(
            self.replace_row,
            text="Replace All",
            command=self.replace_all,
            relief="flat",
            bd=0,
            padx=8,
            pady=2,
            font=self.ui_font,
            cursor="hand2",
        )
        self.replace_all_btn.pack(side="left", padx=2)

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["panel"], highlightbackground=theme["border"])
        self.text.tag_configure(
            "find_match", background=theme["find_match_bg"], foreground="#ffffff"
        )
        self.text.tag_configure(
            "find_current", background=theme["find_current_bg"], foreground="#ffffff"
        )

        for frame in (self.find_row, self.replace_row):
            frame.configure(bg=theme["panel"])
        for lbl in (self.find_lbl, self.replace_lbl, self.spacer_lbl):
            lbl.configure(bg=theme["panel"], fg=theme["fg"])
        self.count_label.configure(bg=theme["panel"], fg=theme["muted"])
        self.expand_btn.configure(
            bg=theme["panel"],
            fg=theme["fg"],
            activebackground=theme["toolbar"],
            activeforeground="#ffffff",
        )
        self.case_chk.configure(
            bg=theme["panel"],
            fg=theme["fg"],
            selectcolor=theme["bg"],
            activebackground=theme["panel"],
            activeforeground=theme["fg"],
        )
        for entry in (self.entry, self.replace_entry):
            entry.configure(
                bg=theme["bg"],
                fg=theme["fg"],
                insertbackground=theme["cursor"],
                highlightbackground=theme["border"],
                highlightcolor=theme["accent"],
            )
        for btn in (
            self.prev_btn,
            self.next_btn,
            self.close_btn,
            self.replace_btn,
            self.replace_all_btn,
        ):
            btn.configure(
                bg=theme["toolbar"],
                fg=theme["fg"],
                activebackground=theme["accent"],
                activeforeground="#ffffff",
            )

    def _toggle_replace_row(self) -> None:
        self._set_replace_visible(not self.replace_visible)

    def _set_replace_visible(self, visible: bool) -> None:
        self.replace_visible = visible
        if visible:
            self.expand_btn.configure(text="▾")
            if not self.replace_row.winfo_ismapped():
                self.replace_row.pack(side="top", fill="x", pady=(5, 0))
        else:
            self.expand_btn.configure(text="▸")
            if self.replace_row.winfo_ismapped():
                self.replace_row.pack_forget()

    def _current_doc_version(self) -> int:
        return getattr(self.master, "_doc_version", 0)

    def _ensure_fresh_matches(self) -> None:
        if self._last_doc_version != self._current_doc_version():
            self.update_matches()

    def show(self, show_replace: bool = False) -> None:
        if hasattr(self.master, "autocomplete"):
            self.master.autocomplete.hide()
        if hasattr(self.master, "goto_bar") and self.master.goto_bar.winfo_ismapped():
            self.master.goto_bar.hide(refocus=False)

        if not self.winfo_ismapped():
            self.pack(side="top", fill="x", before=self.master.editor_body)

        self._set_replace_visible(show_replace)

        if self.text.tag_ranges("sel"):
            selected = self.text.get("sel.first", "sel.last")
            if selected and "\n" not in selected:
                self.search_var.set(selected)

        self.update_matches()

        if show_replace and self.search_var.get():
            self.replace_entry.focus_set()
            self.replace_entry.select_range(0, "end")
        else:
            self.entry.focus_set()
            self.entry.select_range(0, "end")

    def hide(self, refocus: bool = True) -> None:
        self.clear_highlights()
        if self.winfo_ismapped():
            self.pack_forget()
        if refocus:
            self.text.focus_set()

    def clear_highlights(self) -> None:
        self.text.tag_remove("find_match", "1.0", "end")
        self.text.tag_remove("find_current", "1.0", "end")
        self.matches.clear()
        self.current_idx = -1
        self.count_label.configure(text="")

    def update_matches(self) -> None:
        self.text.tag_remove("find_match", "1.0", "end")
        self.text.tag_remove("find_current", "1.0", "end")
        self.matches.clear()
        self.current_idx = -1
        self._last_doc_version = self._current_doc_version()

        query = self.search_var.get()
        if not query:
            self.count_label.configure(text="")
            return

        nocase = not self.case_sensitive.get()
        start_pos = "1.0"
        count_var = tk.IntVar()

        while True:
            pos = self.text.search(
                query,
                start_pos,
                stopindex="end",
                nocase=nocase,
                count=count_var,
            )
            if not pos or count_var.get() == 0:
                break
            end_pos = f"{pos}+{count_var.get()}c"
            if self.text.compare(end_pos, "<=", start_pos):
                break
            self.matches.append((pos, end_pos))
            self.text.tag_add("find_match", pos, end_pos)
            start_pos = end_pos

        if not self.matches:
            self.count_label.configure(text="No matches")
            return

        cursor_pos = self.text.index("insert")
        chosen = 0
        for idx, (m_start, _) in enumerate(self.matches):
            if self.text.compare(m_start, ">=", cursor_pos):
                chosen = idx
                break

        self._select_match(chosen)

    def _select_match(self, index: int) -> None:
        if not self.matches:
            return
        self.text.tag_remove("find_current", "1.0", "end")
        self.current_idx = index % len(self.matches)
        start_pos, end_pos = self.matches[self.current_idx]
        self.text.tag_add("find_current", start_pos, end_pos)
        self.text.tag_raise("find_current")
        self.text.mark_set("insert", end_pos)
        self.text.see(start_pos)
        self.count_label.configure(text=f"{self.current_idx + 1} of {len(self.matches)}")

    def find_next(self) -> None:
        self._ensure_fresh_matches()
        if not self.matches:
            self.update_matches()
            return
        self._select_match(self.current_idx + 1)

    def find_prev(self) -> None:
        self._ensure_fresh_matches()
        if not self.matches:
            self.update_matches()
            return
        self._select_match(self.current_idx - 1)

    def replace_current(self) -> None:
        self._ensure_fresh_matches()
        if not self.matches:
            self.update_matches()
            if not self.matches:
                return

        start_pos, end_pos = self.matches[self.current_idx]
        replacement = self.replace_var.get()

        self.text.edit_separator()
        self.text.delete(start_pos, end_pos)
        self.text.insert(start_pos, replacement)
        self.text.mark_set("insert", f"{start_pos}+{len(replacement)}c")
        self.text.edit_separator()

        self.update_matches()

    def replace_all(self) -> None:
        self._ensure_fresh_matches()
        if not self.matches:
            self.update_matches()
            if not self.matches:
                return

        replacement = self.replace_var.get()
        total = len(self.matches)

        self.text.edit_separator()
        for start_pos, end_pos in reversed(self.matches):
            self.text.delete(start_pos, end_pos)
            self.text.insert(start_pos, replacement)
        self.text.edit_separator()

        self.update_matches()
        self.count_label.configure(text=f"Replaced {total}")


# =============================================================================
# IN-EDITOR GO TO LINE BAR
# =============================================================================

class GoToLineBar(tk.Frame):
    """Compact inline bar for jumping to a specific line number."""

    def __init__(
        self,
        parent: tk.Widget,
        text_widget: tk.Text,
        theme: dict[str, str],
        ui_font: tuple,
    ) -> None:
        super().__init__(
            parent,
            bg=theme["panel"],
            highlightbackground=theme["border"],
            highlightthickness=1,
            padx=8,
            pady=5,
        )
        self.text = text_widget
        self.theme = theme
        self.ui_font = ui_font
        self._build_ui()
        self.apply_theme(theme)

    def _build_ui(self) -> None:
        self.prompt_label = tk.Label(self, text="Go to Line:", font=self.ui_font)
        self.prompt_label.pack(side="left", padx=(0, 6))

        self.line_var = tk.StringVar()
        self.entry = tk.Entry(
            self,
            textvariable=self.line_var,
            relief="flat",
            highlightthickness=1,
            font=self.ui_font,
            width=12,
        )
        self.entry.pack(side="left", padx=(0, 6), ipady=3)
        self.entry.bind("<Return>", lambda _e: self.jump())
        self.entry.bind("<Escape>", lambda _e: self.hide())

        self.go_btn = tk.Button(
            self,
            text="Go",
            command=self.jump,
            relief="flat",
            bd=0,
            padx=8,
            pady=2,
            font=self.ui_font,
            cursor="hand2",
        )
        self.go_btn.pack(side="left", padx=2)

        self.close_btn = tk.Button(
            self,
            text="✕",
            command=self.hide,
            relief="flat",
            bd=0,
            padx=8,
            pady=2,
            font=self.ui_font,
            cursor="hand2",
        )
        self.close_btn.pack(side="right")

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["panel"], highlightbackground=theme["border"])
        self.prompt_label.configure(bg=theme["panel"], fg=theme["fg"])
        self.entry.configure(
            bg=theme["bg"],
            fg=theme["fg"],
            insertbackground=theme["cursor"],
            highlightbackground=theme["border"],
            highlightcolor=theme["accent"],
        )
        for btn in (self.go_btn, self.close_btn):
            btn.configure(
                bg=theme["toolbar"],
                fg=theme["fg"],
                activebackground=theme["accent"],
                activeforeground="#ffffff",
            )

    def show(self) -> None:
        if hasattr(self.master, "autocomplete"):
            self.master.autocomplete.hide()
        if hasattr(self.master, "find_bar") and self.master.find_bar.winfo_ismapped():
            self.master.find_bar.hide(refocus=False)

        total_lines = int(self.text.index("end-1c").split(".")[0])
        current_line = self.text.index("insert").split(".")[0]
        self.prompt_label.configure(text=f"Go to Line (1–{total_lines}):")
        self.line_var.set(current_line)

        if not self.winfo_ismapped():
            self.pack(side="top", fill="x", before=self.master.editor_body)

        self.entry.focus_set()
        self.entry.select_range(0, "end")

    def hide(self, refocus: bool = True) -> None:
        if self.winfo_ismapped():
            self.pack_forget()
        if refocus:
            self.text.focus_set()

    def jump(self) -> None:
        raw = self.line_var.get().strip()
        if not raw.isdigit():
            self.hide()
            return

        total_lines = int(self.text.index("end-1c").split(".")[0])
        target_line = max(1, min(int(raw), total_lines))

        self.text.tag_remove("sel", "1.0", "end")
        self.text.mark_set("insert", f"{target_line}.0")
        self.text.see(f"{target_line}.0")
        self.hide(refocus=True)
        if hasattr(self.master, "_refresh_visuals"):
            self.master._refresh_visuals()


# =============================================================================
# CODE EDITOR WIDGET
# =============================================================================

class CodeEditor(tk.Frame):
    """
    Composite code editor with line numbers, syntax highlighting, Nexion
    IntelliSense autocomplete, find & replace, go-to-line, smart indentation,
    auto-closing pairs, bracket matching, comment toggling, and error markers.
    """

    INDENT = "    "

    AUTO_PAIRS = {
        "(": ")",
        "[": "]",
        "{": "}",
        '"': '"',
        "'": "'",
    }
    CLOSING_CHARS = {")", "]", "}", '"', "'"}
    OPEN_TO_CLOSE = {"(": ")", "[": "]", "{": "}"}
    CLOSE_TO_OPEN = {")": "(", "]": "[", "}": "{"}

    def __init__(
        self,
        parent: tk.Widget,
        theme: dict[str, str],
        code_font: tuple[str, int],
        ui_font: tuple,
        on_state_change=None,
    ) -> None:
        super().__init__(parent, bg=theme["bg"])
        self.theme = theme
        self.code_font = code_font
        self.ui_font = ui_font
        self.on_state_change = on_state_change

        self.line_numbers_visible = True
        self.word_wrap_enabled = False
        self._error_line: int | None = None
        self._suppress_autocomplete = False
        self._ac_after_id: str | None = None
        self._refresh_after_id: str | None = None
        self._doc_version: int = 0

        self.editor_body = tk.Frame(self, bg=theme["bg"])
        self.editor_body.pack(side="top", fill="both", expand=True)

        self.text = tk.Text(
            self.editor_body,
            bg=theme["bg"],
            fg=theme["fg"],
            insertbackground=theme["cursor"],
            insertwidth=2,
            selectbackground=theme["selection_bg"],
            selectforeground=theme["selection_fg"],
            inactiveselectbackground=theme["selection_bg"],
            font=self.code_font,
            wrap="none",
            undo=True,
            maxundo=-1,
            autoseparators=True,
            relief="flat",
            bd=0,
            padx=10,
            pady=8,
            tabs=(tkfont.Font(font=self.code_font).measure(self.INDENT),),
        )

        self._setup_text_proxy()

        self.gutter = LineNumberCanvas(
            self.editor_body,
            self.text,
            theme=theme,
            font=self.code_font,
        )

        self.v_scroll = ttk.Scrollbar(
            self.editor_body,
            orient="vertical",
            command=self._on_vscroll,
        )
        self.h_scroll = ttk.Scrollbar(
            self,
            orient="horizontal",
            command=self.text.xview,
        )

        self.text.configure(
            yscrollcommand=self._on_text_yscroll,
            xscrollcommand=self.h_scroll.set,
        )

        self.gutter.pack(side="left", fill="y")
        self.v_scroll.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)
        self.h_scroll.pack(side="bottom", fill="x")

        self.find_bar = FindReplaceBar(self, self.text, theme, self.ui_font)
        self.goto_bar = GoToLineBar(self, self.text, theme, self.ui_font)
        self.highlighter = NexionHighlighter(self.text, theme)
        self.autocomplete = AutocompletePopup(
            self,
            self.text,
            theme=theme,
            code_font=self.code_font,
            ui_font=self.ui_font,
            on_accept=self._apply_completion,
        )

        self.apply_theme(theme)
        self._bind_events()
        self.after_idle(self._refresh_visuals)

    def _setup_text_proxy(self) -> None:
        """
        Intercept Tcl commands on `self.text` so highlighting and autocomplete
        update on every edit (including IME commits, pastes, and undo/redo),
        while safely handling empty `"sel"` tag lookups triggered by Tk UI
        bindings on Android/desktop.
        """
        orig_name = f"{self.text._w}_orig"
        self.text.tk.call("rename", self.text._w, orig_name)

        def proxy(command: str, *args):
            try:
                result = self.text.tk.call((orig_name, command) + args)
            except tk.TclError as exc:
                msg = str(exc)
                if 'tagged with "sel"' in msg:
                    if command == "get":
                        return ""
                    if command in ("delete", "replace", "tag", "see", "mark"):
                        return None
                if "invalid command name" in msg:
                    return None
                raise

            if command in ("insert", "delete", "replace"):
                self._on_text_mutated(command)
            return result

        self.text.tk.createcommand(self.text._w, proxy)

    def _schedule_refresh_visuals(self) -> None:
        if self._refresh_after_id is not None or not self.winfo_exists():
            return
        self._refresh_after_id = self.after_idle(self._refresh_visuals)

    def _on_text_mutated(self, command: str) -> None:
        if not self.winfo_exists():
            return
        self._doc_version += 1
        if self._error_line is not None:
            self.clear_error_line()
        if hasattr(self, "highlighter"):
            self.highlighter.schedule()
        if hasattr(self, "autocomplete") and not self._suppress_autocomplete:
            if command in ("insert", "delete", "replace"):
                self._schedule_autocomplete()
        self._schedule_refresh_visuals()

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["bg"])
        self.editor_body.configure(bg=theme["bg"])
        self.text.configure(
            bg=theme["bg"],
            fg=theme["fg"],
            insertbackground=theme["cursor"],
            selectbackground=theme["selection_bg"],
            selectforeground=theme["selection_fg"],
            inactiveselectbackground=theme["selection_bg"],
        )
        self.text.tag_configure("current_line", background=theme["line_highlight"])
        self.text.tag_configure(
            "error_line",
            background=theme["error_line_bg"],
            underline=True,
        )
        self.text.tag_configure(
            "bracket_match",
            background=theme["bracket_match_bg"],
            foreground="#ffffff",
            underline=True,
        )
        self.text.tag_configure(
            "bracket_unmatched",
            background=theme["bracket_unmatched_bg"],
            foreground=theme["error"],
            underline=True,
        )
        self.gutter.apply_theme(theme)
        self.find_bar.apply_theme(theme)
        self.goto_bar.apply_theme(theme)
        self.highlighter.apply_theme(theme)
        self.autocomplete.apply_theme(theme)
        self._refresh_visuals()

    def apply_font(self, code_font: tuple[str, int]) -> None:
        self.code_font = code_font
        tab_px = tkfont.Font(font=code_font).measure(self.INDENT)
        self.text.configure(font=code_font, tabs=(tab_px,))
        self.gutter.set_font(code_font)
        self.autocomplete.apply_font(code_font)
        self._refresh_visuals()

    def _bind_events(self) -> None:
        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<KeyRelease>", self._on_cursor_or_edit)
        self.text.bind("<ButtonRelease-1>", self._on_click_release)
        self.text.bind("<FocusOut>", self._on_focus_out)
        self.text.bind("<Configure>", lambda _e: self.gutter.redraw())
        self.text.bind("<MouseWheel>", lambda _e: self.after_idle(self.gutter.redraw))
        self.text.bind("<Button-4>", lambda _e: self.after_idle(self.gutter.redraw))
        self.text.bind("<Button-5>", lambda _e: self.after_idle(self.gutter.redraw))

        # Autocomplete triggers & navigation
        self.text.bind("<Control-space>", self._handle_ctrl_space)
        self.text.bind("<Control-KeyPress-space>", self._handle_ctrl_space)
        self.text.bind("<Up>", self._handle_up)
        self.text.bind("<Down>", self._handle_down)
        self.text.bind("<Escape>", self._handle_escape)

        # Editing ergonomics
        self.text.bind("<Return>", self._handle_return)
        self.text.bind("<KP_Enter>", self._handle_return)
        self.text.bind("<BackSpace>", self._handle_backspace)
        self.text.bind("<Tab>", self._handle_tab)
        self.text.bind("<Shift-Tab>", self._handle_shift_tab)
        self.text.bind("<ISO_Left_Tab>", self._handle_shift_tab)
        self.text.bind("<Home>", self._handle_home)
        self.text.bind("<Shift-Home>", self._handle_shift_home)
        self.text.bind("<KeyPress>", self._handle_keypress)

    def _on_vscroll(self, *args) -> None:
        self.autocomplete.hide()
        self.text.yview(*args)
        self.gutter.redraw()

    def _on_text_yscroll(self, first: str, last: str) -> None:
        self.v_scroll.set(first, last)
        self.gutter.redraw()

    def _on_modified(self, _event=None) -> None:
        self.highlighter.schedule()
        self._schedule_refresh_visuals()

    def _on_cursor_or_edit(self, _event=None) -> None:
        self._schedule_refresh_visuals()

    def _on_click_release(self, _event=None) -> None:
        self.autocomplete.hide()
        self._schedule_refresh_visuals()

    def _on_focus_out(self, _event=None) -> None:
        # Delay slightly so taps on the autocomplete Listbox register first
        self.after(140, self._hide_ac_if_unfocused)

    def _hide_ac_if_unfocused(self) -> None:
        if not self.winfo_exists():
            return
        try:
            focused = self.focus_get()
        except (KeyError, tk.TclError):
            focused = None
        if focused is not self.autocomplete.listbox:
            self.autocomplete.hide()

    def _refresh_visuals(self) -> None:
        if self._refresh_after_id is not None:
            try:
                self.after_cancel(self._refresh_after_id)
            except tk.TclError:
                pass
            self._refresh_after_id = None
        if not self.winfo_exists():
            return
        self._highlight_current_line()
        self._highlight_error_line()
        self._highlight_matching_brackets()
        self.gutter.redraw()
        if callable(self.on_state_change):
            self.on_state_change()

    def _highlight_current_line(self) -> None:
        self.text.tag_remove("current_line", "1.0", "end")
        self.text.tag_add("current_line", "insert linestart", "insert lineend+1c")
        self.text.tag_lower("current_line")

    # -------------------------------------------------------------------------
    # Error Line Highlighting
    # -------------------------------------------------------------------------

    def set_error_line(self, line_num: int | None) -> None:
        self._error_line = line_num
        self._highlight_error_line()
        if line_num is not None:
            total_lines = int(self.text.index("end-1c").split(".")[0])
            clamped = max(1, min(line_num, total_lines))
            self.text.see(f"{clamped}.0")

    def clear_error_line(self) -> None:
        self._error_line = None
        self.text.tag_remove("error_line", "1.0", "end")

    def _highlight_error_line(self) -> None:
        self.text.tag_remove("error_line", "1.0", "end")
        if self._error_line is None:
            return
        total_lines = int(self.text.index("end-1c").split(".")[0])
        if 1 <= self._error_line <= total_lines:
            self.text.tag_add(
                "error_line",
                f"{self._error_line}.0",
                f"{self._error_line}.end+1c",
            )
            self.text.tag_lower("error_line")
            self.text.tag_lower("current_line")

    # -------------------------------------------------------------------------
    # Autocomplete Integration
    # -------------------------------------------------------------------------

    def _schedule_autocomplete(self) -> None:
        if self._ac_after_id is not None:
            try:
                self.after_cancel(self._ac_after_id)
            except tk.TclError:
                pass
        self._ac_after_id = self.after(60, lambda: self.trigger_autocomplete(manual=False))

    def trigger_autocomplete(self, manual: bool = True) -> None:
        self._ac_after_id = None
        if not self.winfo_exists():
            return

        content = self.get_code()
        offset = self._cursor_offset(content)
        prefix, items = NexionCompleter.get_completions(
            content, offset, manual=manual
        )
        if items:
            self.autocomplete.show(prefix, items)
        else:
            self.autocomplete.hide()

    def _apply_completion(self, prefix: str, item: CompletionItem) -> None:
        self._suppress_autocomplete = True
        try:
            self.text.edit_separator()
            if self.text.tag_ranges("sel"):
                self.text.delete("sel.first", "sel.last")
            if prefix:
                self.text.delete(f"insert-{len(prefix)}c", "insert")

            ins = item.insert_text
            next_char = self.text.get("insert", "insert+1c")
            if ins.endswith("()") and next_char == "(":
                self.text.insert("insert", ins[:-2])
            elif ins.endswith("(") and next_char != "(":
                self.text.insert("insert", f"{ins})")
                self.text.mark_set("insert", "insert-1c")
            elif ins.endswith("(") and next_char == "(":
                self.text.insert("insert", ins[:-1])
            else:
                self.text.insert("insert", ins)

            self.text.edit_separator()
            self.text.see("insert")
        finally:
            self._suppress_autocomplete = False
        self._refresh_visuals()

    def _handle_ctrl_space(self, _event=None) -> str:
        self.trigger_autocomplete(manual=True)
        return "break"

    def _handle_up(self, _event=None) -> str | None:
        if self.autocomplete.is_visible():
            self.autocomplete.move_selection(-1)
            return "break"
        return None

    def _handle_down(self, _event=None) -> str | None:
        if self.autocomplete.is_visible():
            self.autocomplete.move_selection(1)
            return "break"
        return None

    def _handle_escape(self, _event=None) -> str | None:
        if self.autocomplete.is_visible():
            self.autocomplete.hide()
            return "break"
        if self.find_bar.winfo_ismapped():
            self.find_bar.hide()
            return "break"
        if self.goto_bar.winfo_ismapped():
            self.goto_bar.hide()
            return "break"
        return None

    # -------------------------------------------------------------------------
    # Matching Bracket Highlighting (Comment & String Aware)
    # -------------------------------------------------------------------------

    def _cursor_offset(self, content: str) -> int:
        line_str, col_str = self.text.index("insert").split(".")
        target_line = int(line_str)
        target_col = int(col_str)
        line_starts = [0]
        idx = content.find("\n")
        while idx != -1:
            line_starts.append(idx + 1)
            idx = content.find("\n", idx + 1)
        if target_line - 1 >= len(line_starts):
            return len(content)
        return min(len(content), line_starts[target_line - 1] + target_col)

    def _highlight_matching_brackets(self) -> None:
        self.text.tag_remove("bracket_match", "1.0", "end")
        self.text.tag_remove("bracket_unmatched", "1.0", "end")

        content = self.get_code()
        if not content:
            return

        line_str, col_str = self.text.index("insert").split(".")
        target_line = int(line_str)
        target_col = int(col_str)

        line_starts = [0]
        idx = content.find("\n")
        while idx != -1:
            line_starts.append(idx + 1)
            idx = content.find("\n", idx + 1)

        if target_line - 1 >= len(line_starts):
            return

        cursor_offset = line_starts[target_line - 1] + target_col
        mask = build_code_mask(content)

        candidate_offset: int | None = None
        if cursor_offset > 0 and cursor_offset - 1 < len(content):
            if mask[cursor_offset - 1] and content[cursor_offset - 1] in (
                self.OPEN_TO_CLOSE.keys() | self.CLOSE_TO_OPEN.keys()
            ):
                candidate_offset = cursor_offset - 1

        if candidate_offset is None and cursor_offset < len(content):
            if mask[cursor_offset] and content[cursor_offset] in (
                self.OPEN_TO_CLOSE.keys() | self.CLOSE_TO_OPEN.keys()
            ):
                candidate_offset = cursor_offset

        if candidate_offset is None:
            return

        def offset_to_index(offset: int) -> str:
            l_idx = bisect_right(line_starts, offset) - 1
            col = offset - line_starts[l_idx]
            return f"{l_idx + 1}.{col}"

        delim = content[candidate_offset]
        match_offset: int | None = None

        if delim in self.OPEN_TO_CLOSE:
            target_close = self.OPEN_TO_CLOSE[delim]
            depth = 0
            for pos in range(candidate_offset, len(content)):
                if not mask[pos]:
                    continue
                c = content[pos]
                if c == delim:
                    depth += 1
                elif c == target_close:
                    depth -= 1
                    if depth == 0:
                        match_offset = pos
                        break
        else:
            target_open = self.CLOSE_TO_OPEN[delim]
            depth = 0
            for pos in range(candidate_offset, -1, -1):
                if not mask[pos]:
                    continue
                c = content[pos]
                if c == delim:
                    depth += 1
                elif c == target_open:
                    depth -= 1
                    if depth == 0:
                        match_offset = pos
                        break

        cand_idx = offset_to_index(candidate_offset)
        if match_offset is not None:
            pair_idx = offset_to_index(match_offset)
            self.text.tag_add("bracket_match", cand_idx, f"{cand_idx}+1c")
            self.text.tag_add("bracket_match", pair_idx, f"{pair_idx}+1c")
            self.text.tag_raise("bracket_match")
        else:
            self.text.tag_add("bracket_unmatched", cand_idx, f"{cand_idx}+1c")
            self.text.tag_raise("bracket_unmatched")

    # -------------------------------------------------------------------------
    # Auto-Closing Brackets/Quotes, Smart Indentation & Comment Toggling
    # -------------------------------------------------------------------------

    @staticmethod
    def _is_inside_comment_or_string_on_line(line_before: str) -> bool:
        in_quote: str | None = None
        i = 0
        n = len(line_before)
        while i < n:
            ch = line_before[i]
            if in_quote is not None:
                if ch == "\\":
                    i += 2
                    continue
                if ch == in_quote:
                    in_quote = None
                i += 1
                continue
            if ch == "/" and i + 1 < n and line_before[i + 1] == "/":
                return True
            if ch in ('"', "'"):
                in_quote = ch
            i += 1
        return in_quote is not None

    def _handle_keypress(self, event: tk.Event) -> str | None:
        # Ignore Ctrl/Alt shortcut chords while allowing AltGr printable characters
        if (event.state & 0x4) and not (event.state & (0x8 | 0x20000)):
            return None

        ch = event.char
        if not ch or len(ch) != 1 or ord(ch) < 32:
            return None

        if not (ch.isalnum() or ch == "_"):
            self.autocomplete.hide()

        # Auto-outdent '}' when typed on an indented blank line
        if ch == "}" and not self.text.tag_ranges("sel"):
            line_before = self.text.get("insert linestart", "insert")
            next_char = self.text.get("insert", "insert+1c")
            if line_before.endswith(self.INDENT) and line_before.strip() == "":
                self.text.edit_separator()
                self.text.delete("insert-4c", "insert")
                if next_char == "}":
                    self.text.mark_set("insert", "insert+1c")
                else:
                    self.text.insert("insert", "}")
                self.text.edit_separator()
                self._refresh_visuals()
                return "break"

        # Wrap selection if an opening bracket/quote is typed while text is selected
        if ch in self.AUTO_PAIRS and self.text.tag_ranges("sel"):
            sel_start = self.text.index("sel.first")
            sel_end = self.text.index("sel.last")
            selected_text = self.text.get(sel_start, sel_end)
            closing = self.AUTO_PAIRS[ch]
            self.text.edit_separator()
            self.text.delete(sel_start, sel_end)
            self.text.insert(sel_start, f"{ch}{selected_text}{closing}")
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add(
                "sel",
                f"{sel_start}+1c",
                f"{sel_start}+{1 + len(selected_text)}c",
            )
            self.text.mark_set("insert", f"{sel_start}+{1 + len(selected_text)}c")
            self.text.edit_separator()
            self._refresh_visuals()
            return "break"

        # Skip over closing delimiter if already present right after cursor
        if ch in self.CLOSING_CHARS and not self.text.tag_ranges("sel"):
            next_char = self.text.get("insert", "insert+1c")
            if next_char == ch:
                if ch in ('"', "'"):
                    line_before = self.text.get("insert linestart", "insert")
                    trailing_slashes = len(line_before) - len(line_before.rstrip("\\"))
                    if trailing_slashes % 2 == 1:
                        return None
                self.text.mark_set("insert", "insert+1c")
                self.text.see("insert")
                self._refresh_visuals()
                return "break"

        # Auto-insert matching closing delimiter
        if ch in self.AUTO_PAIRS and not self.text.tag_ranges("sel"):
            line_before = self.text.get("insert linestart", "insert")
            if self._is_inside_comment_or_string_on_line(line_before):
                return None

            next_char = self.text.get("insert", "insert+1c")
            if next_char == "" or next_char in (" ", "\t", "\n", ")", "]", "}", ",", ";", ":"):
                if ch in ('"', "'") and line_before and (
                    line_before[-1].isalnum() or line_before[-1] == "_"
                ):
                    return None
                closing = self.AUTO_PAIRS[ch]
                self.text.edit_separator()
                self.text.insert("insert", f"{ch}{closing}")
                self.text.mark_set("insert", "insert-1c")
                self.text.edit_separator()
                self._refresh_visuals()
                return "break"

        return None

    def _handle_backspace(self, _event=None) -> str | None:
        if self.text.tag_ranges("sel"):
            return None

        prev_char = self.text.get("insert-1c", "insert")
        next_char = self.text.get("insert", "insert+1c")
        if prev_char in self.AUTO_PAIRS and self.AUTO_PAIRS[prev_char] == next_char:
            self.text.edit_separator()
            self.text.delete("insert-1c", "insert+1c")
            self.text.edit_separator()
            self._refresh_visuals()
            return "break"
        return None

    def toggle_comment(self) -> None:
        """Toggle `//` line comments on the current line or selected lines."""
        self.text.edit_separator()
        if self.text.tag_ranges("sel"):
            sel_start = self.text.index("sel.first")
            sel_end = self.text.index("sel.last")
            has_selection = True
        else:
            sel_start = self.text.index("insert")
            sel_end = sel_start
            has_selection = False

        start_line = int(sel_start.split(".")[0])
        end_line = int(sel_end.split(".")[0])
        if has_selection and sel_end.endswith(".0") and end_line > start_line:
            end_line -= 1

        line_texts = [
            self.text.get(f"{line}.0", f"{line}.end")
            for line in range(start_line, end_line + 1)
        ]
        non_empty = [txt for txt in line_texts if txt.strip()]

        if not non_empty:
            for line_num in range(start_line, end_line + 1):
                self.text.insert(f"{line_num}.0", "// ")
            if has_selection:
                self.text.tag_remove("sel", "1.0", "end")
                self.text.tag_add("sel", f"{start_line}.0", f"{end_line}.end")
            self.text.edit_separator()
            self._refresh_visuals()
            return

        all_commented = all(txt.lstrip(" \t").startswith("//") for txt in non_empty)

        if all_commented:
            for offset, txt in enumerate(line_texts):
                if not txt.strip():
                    continue
                line_num = start_line + offset
                indent_len = len(txt) - len(txt.lstrip(" \t"))
                rest = txt[indent_len:]
                remove_len = 3 if rest.startswith("// ") else 2
                self.text.delete(
                    f"{line_num}.{indent_len}",
                    f"{line_num}.{indent_len + remove_len}",
                )
        else:
            min_indent = min(
                len(txt) - len(txt.lstrip(" \t")) for txt in non_empty
            )
            for offset, txt in enumerate(line_texts):
                if not txt.strip():
                    continue
                line_num = start_line + offset
                self.text.insert(f"{line_num}.{min_indent}", "// ")

        if has_selection:
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("sel", f"{start_line}.0", f"{end_line}.end")

        self.text.edit_separator()
        self._refresh_visuals()

    def _handle_return(self, _event=None) -> str:
        if self.autocomplete.is_visible():
            self.autocomplete.accept_selection()
            return "break"

        self.text.edit_separator()

        if self.text.tag_ranges("sel"):
            self.text.delete("sel.first", "sel.last")

        line_before = self.text.get("insert linestart", "insert")
        char_after = self.text.get("insert", "insert+1c")

        indent_match = re.match(r"[ \t]*", line_before)
        base_indent = indent_match.group(0) if indent_match else ""
        stripped = line_before.rstrip()

        if stripped.endswith("{"):
            inner_indent = base_indent + self.INDENT
            if char_after == "}":
                self.text.insert("insert", f"\n{inner_indent}\n{base_indent}")
                self.text.mark_set("insert", "insert-1line lineend")
            else:
                self.text.insert("insert", f"\n{inner_indent}")
        else:
            self.text.insert("insert", f"\n{base_indent}")

        self.text.see("insert")
        self.text.edit_separator()
        self._refresh_visuals()
        return "break"

    def _handle_tab(self, _event=None) -> str:
        if self.autocomplete.is_visible():
            self.autocomplete.accept_selection()
            return "break"

        self.text.edit_separator()
        if not self.text.tag_ranges("sel"):
            self.text.insert("insert", self.INDENT)
            self.text.edit_separator()
            self._refresh_visuals()
            return "break"

        sel_start = self.text.index("sel.first")
        sel_end = self.text.index("sel.last")

        start_line = int(sel_start.split(".")[0])
        end_line = int(sel_end.split(".")[0])
        if sel_end.endswith(".0") and end_line > start_line:
            end_line -= 1

        for line in range(start_line, end_line + 1):
            self.text.insert(f"{line}.0", self.INDENT)

        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", f"{start_line}.0", f"{end_line}.end")
        self.text.edit_separator()
        self._refresh_visuals()
        return "break"

    def _handle_shift_tab(self, _event=None) -> str:
        self.text.edit_separator()
        if self.text.tag_ranges("sel"):
            sel_start = self.text.index("sel.first")
            sel_end = self.text.index("sel.last")
            has_selection = True
        else:
            sel_start = self.text.index("insert")
            sel_end = sel_start
            has_selection = False

        start_line = int(sel_start.split(".")[0])
        end_line = int(sel_end.split(".")[0])
        if has_selection and sel_end.endswith(".0") and end_line > start_line:
            end_line -= 1

        for line in range(start_line, end_line + 1):
            line_text = self.text.get(f"{line}.0", f"{line}.end")
            if line_text.startswith(self.INDENT):
                self.text.delete(f"{line}.0", f"{line}.4")
            elif line_text.startswith("\t"):
                self.text.delete(f"{line}.0", f"{line}.1")
            else:
                leading_spaces = len(line_text) - len(line_text.lstrip(" "))
                if leading_spaces > 0:
                    remove_count = min(4, leading_spaces)
                    self.text.delete(f"{line}.0", f"{line}.{remove_count}")

        if has_selection:
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("sel", f"{start_line}.0", f"{end_line}.end")

        self.text.edit_separator()
        self._refresh_visuals()
        return "break"

    def _smart_home_target(self) -> str:
        line_text = self.text.get("insert linestart", "insert lineend")
        first_non_ws = len(line_text) - len(line_text.lstrip(" \t"))
        current_col = int(self.text.index("insert").split(".")[1])
        line_num = self.text.index("insert").split(".")[0]
        target_col = 0 if current_col == first_non_ws else first_non_ws
        return f"{line_num}.{target_col}"

    def _handle_home(self, _event=None) -> str:
        self.autocomplete.hide()
        target = self._smart_home_target()
        self.text.tag_remove("sel", "1.0", "end")
        self.text.mark_set("insert", target)
        self.text.see("insert")
        self._refresh_visuals()
        return "break"

    def _handle_shift_home(self, _event=None) -> str:
        self.autocomplete.hide()
        anchor = self.text.index("insert")
        target = self._smart_home_target()
        if not self.text.tag_ranges("sel"):
            self.text.tag_add("sel", target, anchor)
        else:
            sel_first = self.text.index("sel.first")
            sel_last = self.text.index("sel.last")
            fixed = sel_last if self.text.compare(anchor, "==", sel_first) else sel_first
            self.text.tag_remove("sel", "1.0", "end")
            if self.text.compare(target, "<", fixed):
                self.text.tag_add("sel", target, fixed)
            else:
                self.text.tag_add("sel", fixed, target)
        self.text.mark_set("insert", target)
        self.text.see("insert")
        self._refresh_visuals()
        return "break"

    # -------------------------------------------------------------------------
    # Public Editor API
    # -------------------------------------------------------------------------

    def get_code(self) -> str:
        return self.text.get("1.0", "end-1c")

    def set_code(self, content: str) -> None:
        self._suppress_autocomplete = True
        try:
            self.autocomplete.hide()
            self.text.delete("1.0", "end")
            if content:
                self.text.insert("1.0", content)
            self.text.mark_set("insert", "1.0")
            self.text.see("1.0")
            self.text.edit_reset()
            self.text.edit_modified(False)
            self.highlighter.highlight_now()
        finally:
            self._suppress_autocomplete = False
        self._refresh_visuals()

    def is_modified(self) -> bool:
        return bool(self.text.edit_modified())

    def set_modified(self, flag: bool) -> None:
        self.text.edit_modified(flag)
        self._refresh_visuals()

    def get_cursor_position(self) -> tuple[int, int]:
        try:
            line_str, col_str = self.text.index("insert").split(".")
            return int(line_str), int(col_str) + 1
        except (tk.TclError, ValueError):
            return 1, 1

    def jump_to(self, line: int, col: int = 1) -> None:
        total_lines = int(self.text.index("end-1c").split(".")[0])
        target_line = max(1, min(line, total_lines))
        target_col = max(0, col - 1)
        pos = f"{target_line}.{target_col}"
        self.text.tag_remove("sel", "1.0", "end")
        self.text.mark_set("insert", pos)
        self.text.see(pos)
        self.text.focus_set()
        self._refresh_visuals()

    def set_line_numbers_visible(self, visible: bool) -> None:
        self.line_numbers_visible = visible
        if visible:
            if not self.gutter.winfo_ismapped():
                self.gutter.pack(side="left", fill="y", before=self.text)
            self.after_idle(self.gutter.redraw)
        else:
            if self.gutter.winfo_ismapped():
                self.gutter.pack_forget()

    def set_word_wrap(self, enabled: bool) -> None:
        self.word_wrap_enabled = enabled
        if enabled:
            self.text.configure(wrap="word")
            if self.h_scroll.winfo_ismapped():
                self.h_scroll.pack_forget()
        else:
            self.text.configure(wrap="none")
            if not self.h_scroll.winfo_ismapped():
                self.h_scroll.pack(side="bottom", fill="x")
        self.after_idle(self.gutter.redraw)

    def undo(self) -> None:
        try:
            self.text.edit_undo()
            self._refresh_visuals()
        except tk.TclError:
            pass

    def redo(self) -> None:
        try:
            self.text.edit_redo()
            self._refresh_visuals()
        except tk.TclError:
            pass

    def select_all(self) -> None:
        self.text.tag_add("sel", "1.0", "end-1c")
        self.text.mark_set("insert", "end-1c")
        self._refresh_visuals()


# =============================================================================
# MULTI-TAB WORKSPACE
# =============================================================================

@dataclass
class DocumentTab:
    """State container for a single open editor tab."""

    tab_id: int
    editor: CodeEditor
    file_path: str | None = None
    untitled_index: int = 1
    is_dirty: bool = False

    @property
    def display_name(self) -> str:
        if self.file_path:
            return os.path.basename(self.file_path)
        return f"Untitled-{self.untitled_index}.nxn"


class EditorWorkspace(tk.Frame):
    """Multi-tab editor container with scrollable, touch-friendly tab strip."""

    def __init__(
        self,
        parent: tk.Widget,
        theme: dict[str, str],
        code_font: tuple[str, int],
        ui_font: tuple,
        on_active_change=None,
        on_close_tab=None,
        on_new_tab=None,
    ) -> None:
        super().__init__(parent, bg=theme["bg"])
        self.theme = theme
        self.code_font = code_font
        self.ui_font = ui_font
        self.on_active_change = on_active_change
        self.on_close_tab = on_close_tab
        self.on_new_tab = on_new_tab

        self.tabs: list[DocumentTab] = []
        self.active_tab: DocumentTab | None = None
        self._next_tab_id = 1
        self._untitled_counter = 1
        self._tab_pills: dict[int, tk.Widget] = {}

        self._drag_start_x: int | None = None
        self._drag_moved: bool = False

        self.line_numbers_visible = True
        self.word_wrap_enabled = False

        # Tab strip header with explicit right-side scroll & new-tab controls
        self.tab_bar = tk.Frame(
            self,
            bg=theme["panel_dark"],
            highlightbackground=theme["border"],
            highlightthickness=1,
        )
        self.tab_bar.pack(side="top", fill="x")

        self.tab_controls = tk.Frame(self.tab_bar, bg=theme["panel_dark"])
        self.tab_controls.pack(side="right", fill="y")

        ctrl_cfg = {
            "bg": theme["panel_dark"],
            "fg": theme["fg"],
            "activebackground": theme["accent"],
            "activeforeground": "#ffffff",
            "relief": "flat",
            "bd": 0,
            "padx": 8,
            "pady": 4,
            "font": self.ui_font,
            "cursor": "hand2",
        }
        self.scroll_left_btn = tk.Button(
            self.tab_controls,
            text="◀",
            command=lambda: self._scroll_tabs(-1),
            **ctrl_cfg,
        )
        self.scroll_left_btn.pack(side="left", fill="y")

        self.scroll_right_btn = tk.Button(
            self.tab_controls,
            text="▶",
            command=lambda: self._scroll_tabs(1),
            **ctrl_cfg,
        )
        self.scroll_right_btn.pack(side="left", fill="y")

        self.add_tab_btn = tk.Button(
            self.tab_controls,
            text="+",
            command=self._handle_new_tab_btn,
            **ctrl_cfg,
        )
        self.add_tab_btn.pack(side="left", fill="y")

        # `width=1` prevents Tk Canvas from forcing its 378px default minimum width
        self.tab_canvas = tk.Canvas(
            self.tab_bar,
            bg=theme["panel_dark"],
            width=1,
            height=36,
            highlightthickness=0,
            bd=0,
        )
        self.tab_canvas.pack(side="left", fill="both", expand=True)

        self.tab_inner = tk.Frame(self.tab_canvas, bg=theme["panel_dark"])
        self.tab_window_id = self.tab_canvas.create_window(
            (0, 0), window=self.tab_inner, anchor="nw"
        )
        self.tab_inner.bind("<Configure>", self._on_tab_inner_configure)
        self.tab_canvas.bind("<Configure>", lambda _e: self._sync_tab_scrollregion())
        self.tab_canvas.bind("<MouseWheel>", self._on_tab_wheel)
        self.tab_canvas.bind("<Button-4>", lambda _e: self._scroll_tabs(-1))
        self.tab_canvas.bind("<Button-5>", lambda _e: self._scroll_tabs(1))

        # Active editor host
        self.editor_host = tk.Frame(self, bg=theme["bg"])
        self.editor_host.pack(side="top", fill="both", expand=True)

    def _handle_new_tab_btn(self) -> None:
        if callable(self.on_new_tab):
            self.on_new_tab()
        else:
            self.create_tab(content="", file_path=None, select=True)

    def _on_tab_inner_configure(self, _event=None) -> None:
        self._sync_tab_scrollregion()
        req_h = max(36, self.tab_inner.winfo_reqheight())
        if int(self.tab_canvas.cget("height")) != req_h:
            self.tab_canvas.configure(height=req_h)

    def _sync_tab_scrollregion(self) -> None:
        bbox = self.tab_canvas.bbox("all")
        if bbox is not None:
            self.tab_canvas.configure(scrollregion=bbox)
        self._update_scroll_buttons()

    def _update_scroll_buttons(self) -> None:
        total_w = self.tab_inner.winfo_reqwidth()
        view_w = self.tab_canvas.winfo_width()
        overflow = total_w > view_w + 2 and view_w > 1
        active_fg = self.theme["fg"] if overflow else self.theme["muted"]
        for btn in (self.scroll_left_btn, self.scroll_right_btn):
            btn.configure(fg=active_fg)

    def _scroll_tabs(self, direction: int) -> None:
        total_w = self.tab_inner.winfo_reqwidth()
        view_w = self.tab_canvas.winfo_width()
        if total_w <= view_w or total_w <= 0:
            self.tab_canvas.xview_moveto(0.0)
            return
        cur_first, _ = self.tab_canvas.xview()
        step_frac = max(0.15, min(0.65, (view_w * 0.6) / total_w))
        target = max(0.0, min(1.0, cur_first + direction * step_frac))
        self.tab_canvas.xview_moveto(target)

    def _on_tab_wheel(self, event: tk.Event) -> None:
        if getattr(event, "delta", 0) > 0:
            self._scroll_tabs(-1)
        elif getattr(event, "delta", 0) < 0:
            self._scroll_tabs(1)

    def _ensure_tab_visible(self, target: DocumentTab) -> None:
        pill = self._tab_pills.get(target.tab_id)
        if pill is None or not pill.winfo_exists():
            return
        self.update_idletasks()
        total_w = self.tab_inner.winfo_reqwidth()
        view_w = self.tab_canvas.winfo_width()
        if total_w <= view_w or total_w <= 0 or view_w <= 1:
            self.tab_canvas.xview_moveto(0.0)
            return

        x1 = pill.winfo_x()
        x2 = x1 + pill.winfo_width()
        cur_first, _ = self.tab_canvas.xview()
        view_left = cur_first * total_w
        view_right = view_left + view_w

        if x1 < view_left:
            self.tab_canvas.xview_moveto(max(0.0, x1 / total_w))
        elif x2 > view_right:
            new_left = max(0.0, (x2 - view_w) / total_w)
            self.tab_canvas.xview_moveto(min(1.0, new_left))

    def create_tab(
        self,
        content: str = "",
        file_path: str | None = None,
        select: bool = True,
    ) -> DocumentTab:
        tab_id = self._next_tab_id
        self._next_tab_id += 1

        untitled_idx = 0
        if file_path is None:
            untitled_idx = self._untitled_counter
            self._untitled_counter += 1

        editor = CodeEditor(
            self.editor_host,
            theme=self.theme,
            code_font=self.code_font,
            ui_font=self.ui_font,
            on_state_change=self._on_editor_state_changed,
        )
        editor.set_line_numbers_visible(self.line_numbers_visible)
        editor.set_word_wrap(self.word_wrap_enabled)
        editor.set_code(content)
        editor.set_modified(False)

        doc_tab = DocumentTab(
            tab_id=tab_id,
            editor=editor,
            file_path=file_path,
            untitled_index=untitled_idx,
            is_dirty=False,
        )
        self.tabs.append(doc_tab)
        if select or self.active_tab is None:
            self.select_tab(doc_tab)
        else:
            self._rebuild_tab_strip()
        return doc_tab

    def find_tab_by_path(self, path: str) -> DocumentTab | None:
        norm = os.path.abspath(path)
        for tab in self.tabs:
            if tab.file_path and os.path.abspath(tab.file_path) == norm:
                return tab
        return None

    def select_tab(self, target: DocumentTab) -> None:
        if target not in self.tabs:
            return
        for tab in self.tabs:
            if tab is not target and tab.editor.winfo_ismapped():
                tab.editor.pack_forget()
        if not target.editor.winfo_ismapped():
            target.editor.pack(fill="both", expand=True)
        self.active_tab = target
        self._rebuild_tab_strip()
        self.after_idle(lambda t=target: self._ensure_tab_visible(t))
        target.editor.text.focus_set()
        if callable(self.on_active_change):
            self.on_active_change()

    def cycle_tab(self, step: int = 1) -> None:
        if len(self.tabs) <= 1 or self.active_tab is None:
            return
        idx = self.tabs.index(self.active_tab)
        next_tab = self.tabs[(idx + step) % len(self.tabs)]
        self.select_tab(next_tab)

    def remove_tab(self, target: DocumentTab) -> None:
        if target not in self.tabs:
            return
        idx = self.tabs.index(target)
        self.tabs.remove(target)
        try:
            target.editor.destroy()
        except tk.TclError:
            pass

        if not self.tabs:
            self.active_tab = None
            self.create_tab(content="", file_path=None, select=True)
            return

        if self.active_tab is target:
            new_idx = min(idx, len(self.tabs) - 1)
            self.select_tab(self.tabs[new_idx])
        else:
            self._rebuild_tab_strip()
            if callable(self.on_active_change):
                self.on_active_change()

    def _on_editor_state_changed(self) -> None:
        needs_strip_refresh = False
        for tab in self.tabs:
            dirty_now = tab.editor.is_modified()
            if dirty_now != tab.is_dirty:
                tab.is_dirty = dirty_now
                needs_strip_refresh = True
        if needs_strip_refresh:
            self._rebuild_tab_strip()
        if callable(self.on_active_change):
            self.on_active_change()

    def refresh_tab_strip(self) -> None:
        self._rebuild_tab_strip()

    def _on_pill_press(self, event: tk.Event) -> None:
        self._drag_start_x = event.x_root
        self._drag_moved = False

    def _on_pill_drag(self, event: tk.Event) -> None:
        if self._drag_start_x is None:
            return
        dx = event.x_root - self._drag_start_x
        if abs(dx) >= 6:
            self._drag_moved = True
        if self._drag_moved:
            total_w = self.tab_inner.winfo_reqwidth()
            view_w = self.tab_canvas.winfo_width()
            if total_w > view_w and total_w > 0:
                cur_first, _ = self.tab_canvas.xview()
                delta_frac = -dx / total_w
                new_first = max(0.0, min(1.0, cur_first + delta_frac))
                self.tab_canvas.xview_moveto(new_first)
            self._drag_start_x = event.x_root

    def _on_pill_release(self, tab: DocumentTab) -> None:
        was_drag = self._drag_moved
        self._drag_start_x = None
        self._drag_moved = False
        if not was_drag:
            self.select_tab(tab)

    def _rebuild_tab_strip(self) -> None:
        self._tab_pills.clear()
        for child in self.tab_inner.winfo_children():
            child.destroy()

        for tab in self.tabs:
            is_active = tab is self.active_tab
            bg_color = self.theme["bg"] if is_active else self.theme["panel"]
            fg_color = self.theme["fg"] if is_active else self.theme["muted"]

            pill = tk.Frame(
                self.tab_inner,
                bg=bg_color,
                highlightbackground=self.theme["border"],
                highlightthickness=1,
            )
            pill.pack(side="left", fill="y", padx=(0, 2))
            self._tab_pills[tab.tab_id] = pill

            # Active accent top indicator bar
            accent_bar = tk.Frame(
                pill,
                bg=self.theme["accent"] if is_active else bg_color,
                height=3,
            )
            accent_bar.pack(side="top", fill="x")

            row = tk.Frame(pill, bg=bg_color, padx=10, pady=5)
            row.pack(side="top", fill="both", expand=True)

            title = f"{tab.display_name} *" if tab.is_dirty else tab.display_name
            lbl = tk.Label(
                row,
                text=title,
                bg=bg_color,
                fg=self.theme["warning"] if tab.is_dirty else fg_color,
                font=self.ui_font,
                cursor="hand2",
            )
            lbl.pack(side="left")

            close_lbl = tk.Label(
                row,
                text="✕",
                bg=bg_color,
                fg=self.theme["muted"],
                font=self.ui_font,
                padx=6,
                pady=1,
                cursor="hand2",
            )
            close_lbl.pack(side="left", padx=(6, 0))

            for widget in (pill, row, lbl):
                widget.bind("<ButtonPress-1>", self._on_pill_press)
                widget.bind("<B1-Motion>", self._on_pill_drag)
                widget.bind(
                    "<ButtonRelease-1>",
                    lambda _e, t=tab: self._on_pill_release(t),
                )
                widget.bind(
                    "<Button-2>",
                    lambda _e, t=tab: self.on_close_tab(t) if self.on_close_tab else None,
                )

            close_lbl.bind(
                "<Enter>",
                lambda _e, w=close_lbl: w.configure(
                    fg="#ffffff", bg=self.theme["error"]
                ),
            )
            close_lbl.bind(
                "<Leave>",
                lambda _e, w=close_lbl, bg=bg_color: w.configure(
                    fg=self.theme["muted"], bg=bg
                ),
            )
            close_lbl.bind(
                "<ButtonRelease-1>",
                lambda _e, t=tab: self.on_close_tab(t) if self.on_close_tab else None,
            )

        self.after_idle(self._on_tab_inner_configure)

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["bg"])
        self.editor_host.configure(bg=theme["bg"])
        self.tab_bar.configure(
            bg=theme["panel_dark"], highlightbackground=theme["border"]
        )
        self.tab_controls.configure(bg=theme["panel_dark"])
        self.tab_canvas.configure(bg=theme["panel_dark"])
        self.tab_inner.configure(bg=theme["panel_dark"])
        for btn in (self.scroll_left_btn, self.scroll_right_btn, self.add_tab_btn):
            btn.configure(
                bg=theme["panel_dark"],
                fg=theme["fg"],
                activebackground=theme["accent"],
                activeforeground="#ffffff",
            )
        for tab in self.tabs:
            tab.editor.apply_theme(theme)
        self._rebuild_tab_strip()

    def apply_font(self, code_font: tuple[str, int]) -> None:
        self.code_font = code_font
        for tab in self.tabs:
            tab.editor.apply_font(code_font)

    def set_line_numbers_visible(self, visible: bool) -> None:
        self.line_numbers_visible = visible
        for tab in self.tabs:
            tab.editor.set_line_numbers_visible(visible)

    def set_word_wrap(self, enabled: bool) -> None:
        self.word_wrap_enabled = enabled
        for tab in self.tabs:
            tab.editor.set_word_wrap(enabled)


# =============================================================================
# COLLAPSIBLE PROJECT EXPLORER SIDEBAR
# =============================================================================

class ProjectExplorer(tk.Frame):
    """Collapsible workspace file tree for navigating `.nxn` projects."""

    IGNORED_DIRS = {"__pycache__", ".git", ".idea", ".vscode", "node_modules", ".pytest_cache"}

    def __init__(
        self,
        parent: tk.Widget,
        theme: dict[str, str],
        ui_font: tuple,
        ui_bold_font: tuple,
        initial_dir: str,
        on_open_file,
        on_create_file_in_dir,
        on_dir_change=None,
    ) -> None:
        super().__init__(
            parent,
            bg=theme["panel"],
            highlightbackground=theme["border"],
            highlightthickness=1,
            width=220,
        )
        self.theme = theme
        self.ui_font = ui_font
        self.ui_bold_font = ui_bold_font
        self.root_dir = initial_dir if os.path.isdir(initial_dir) else os.getcwd()
        self.on_open_file = on_open_file
        self.on_create_file_in_dir = on_create_file_in_dir
        self.on_dir_change = on_dir_change
        self._node_paths: dict[str, str] = {}

        self._build_ui()
        self.apply_theme(theme)
        self.load_directory(self.root_dir)

    def _build_ui(self) -> None:
        self.header = tk.Frame(self, padx=8, pady=6)
        self.header.pack(side="top", fill="x")

        self.title_lbl = tk.Label(
            self.header,
            text="EXPLORER",
            font=self.ui_bold_font,
            anchor="w",
        )
        self.title_lbl.pack(side="left")

        btn_cfg = {
            "relief": "flat",
            "bd": 0,
            "padx": 6,
            "pady": 2,
            "font": self.ui_font,
            "cursor": "hand2",
        }
        self.refresh_btn = tk.Button(
            self.header, text="↻", command=self.refresh, **btn_cfg
        )
        self.refresh_btn.pack(side="right", padx=1)

        self.new_file_btn = tk.Button(
            self.header, text="+", command=self._new_file_clicked, **btn_cfg
        )
        self.new_file_btn.pack(side="right", padx=1)

        self.folder_btn = tk.Button(
            self.header, text="Folder", command=self.choose_folder, **btn_cfg
        )
        self.folder_btn.pack(side="right", padx=2)

        self.path_lbl = tk.Label(
            self,
            text="",
            font=self.ui_font,
            anchor="w",
            padx=8,
            pady=3,
        )
        self.path_lbl.pack(side="top", fill="x")

        tree_wrap = tk.Frame(self)
        tree_wrap.pack(side="top", fill="both", expand=True)
        self.tree_wrap = tree_wrap

        v_scroll = ttk.Scrollbar(tree_wrap, orient="vertical")
        v_scroll.pack(side="right", fill="y")

        self.tree = ttk.Treeview(
            tree_wrap,
            show="tree",
            selectmode="browse",
            style="Nexion.Treeview",
            yscrollcommand=v_scroll.set,
        )
        self.tree.pack(side="left", fill="both", expand=True)
        v_scroll.configure(command=self.tree.yview)

        self.tree.bind("<Button-1>", self._on_tree_click)
        self.tree.bind("<<TreeviewOpen>>", self._on_node_expand)
        self.tree.bind("<<TreeviewClose>>", self._on_node_collapse)
        self.tree.bind("<Double-1>", self._on_activate)
        self.tree.bind("<Return>", self._on_activate)

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["panel"], highlightbackground=theme["border"])
        self.header.configure(bg=theme["toolbar"])
        self.tree_wrap.configure(bg=theme["panel"])
        self.title_lbl.configure(bg=theme["toolbar"], fg=theme["fg"])
        self.path_lbl.configure(bg=theme["panel_dark"], fg=theme["muted"])
        for btn in (self.refresh_btn, self.new_file_btn, self.folder_btn):
            btn.configure(
                bg=theme["panel"],
                fg=theme["fg"],
                activebackground=theme["accent"],
                activeforeground="#ffffff",
            )
        self.tree.tag_configure("nxn", foreground=theme["ok"])
        self.tree.tag_configure("dir", foreground=theme["fg"])
        self.tree.tag_configure("other", foreground=theme["muted"])

    def choose_folder(self) -> None:
        chosen = filedialog.askdirectory(
            title="Open Project Folder",
            initialdir=self.root_dir,
            parent=self.winfo_toplevel(),
        )
        if chosen and os.path.isdir(chosen):
            self.load_directory(chosen)
            if callable(self.on_dir_change):
                self.on_dir_change(self.root_dir)

    def refresh(self) -> None:
        self.load_directory(self.root_dir)

    def load_directory(self, directory: str) -> None:
        if not os.path.isdir(directory):
            return
        self.root_dir = os.path.abspath(directory)
        folder_name = os.path.basename(self.root_dir) or self.root_dir
        self.path_lbl.configure(text=f"📁 {folder_name}")

        self.tree.delete(*self.tree.get_children())
        self._node_paths.clear()
        self._populate_children("", self.root_dir)

    def _populate_children(self, parent_node: str, directory: str) -> None:
        try:
            entries = os.listdir(directory)
        except OSError:
            return

        dirs: list[tuple[str, str]] = []
        files: list[tuple[str, str]] = []

        for name in entries:
            if name.startswith(".") and name != ".nxn":
                continue
            full_path = os.path.join(directory, name)
            if os.path.isdir(full_path):
                if name not in self.IGNORED_DIRS:
                    dirs.append((name, full_path))
            else:
                files.append((name, full_path))

        dirs.sort(key=lambda pair: pair[0].lower())
        files.sort(key=lambda pair: (0 if pair[0].endswith(".nxn") else 1, pair[0].lower()))

        for name, full_path in dirs:
            node = self.tree.insert(
                parent_node,
                "end",
                text=f"▸ {name}",
                open=False,
                tags=("dir",),
            )
            self._node_paths[node] = full_path
            self.tree.insert(node, "end", text="...")

        for name, full_path in files:
            is_nxn = name.endswith(".nxn")
            icon = "◈" if is_nxn else "·"
            node = self.tree.insert(
                parent_node,
                "end",
                text=f"  {icon} {name}",
                tags=("nxn" if is_nxn else "other",),
            )
            self._node_paths[node] = full_path

    def _purge_subtree_paths(self, node: str) -> None:
        for child in self.tree.get_children(node):
            self._purge_subtree_paths(child)
            self._node_paths.pop(child, None)

    def _on_tree_click(self, event: tk.Event) -> None:
        row = self.tree.identify_row(event.y)
        if row:
            self.tree.focus(row)

    def _resolve_active_node(self) -> str:
        node = self.tree.focus()
        if not node:
            sel = self.tree.selection()
            node = sel[0] if sel else ""
        return node

    def _on_node_expand(self, _event=None) -> None:
        node = self._resolve_active_node()
        path = self._node_paths.get(node)
        if not path or not os.path.isdir(path):
            return
        self.tree.item(node, text=f"▾ {os.path.basename(path)}")
        self._purge_subtree_paths(node)
        self.tree.delete(*self.tree.get_children(node))
        self._populate_children(node, path)

    def _on_node_collapse(self, _event=None) -> None:
        node = self._resolve_active_node()
        path = self._node_paths.get(node)
        if path and os.path.isdir(path):
            self.tree.item(node, text=f"▸ {os.path.basename(path)}")

    def _on_activate(self, _event=None) -> None:
        node = self._resolve_active_node()
        path = self._node_paths.get(node)
        if not path:
            return
        if os.path.isdir(path):
            is_open = bool(self.tree.item(node, "open"))
            self.tree.item(node, open=not is_open)
            if not is_open:
                self._on_node_expand()
            else:
                self._on_node_collapse()
        elif os.path.isfile(path) and callable(self.on_open_file):
            self.on_open_file(path)

    def _new_file_clicked(self) -> None:
        target_dir = self.root_dir
        node = self._resolve_active_node()
        selected_path = self._node_paths.get(node)
        if selected_path:
            target_dir = (
                selected_path
                if os.path.isdir(selected_path)
                else os.path.dirname(selected_path)
            )
        if callable(self.on_create_file_in_dir):
            self.on_create_file_in_dir(target_dir)


# =============================================================================
# DIAGNOSTICS & CLICKABLE PROBLEMS PANEL
# =============================================================================

@dataclass
class DiagnosticItem:
    """Represents a single reported Nexion error or warning."""

    severity: str
    message: str
    file_path: str | None
    display_file: str
    line: int | None = None
    col: int | None = None


class ErrorParser:
    """
    Extracts line/column locations from Nexion exceptions when present,
    without inventing line numbers if none are reported.
    """

    LINE_COL_PATTERNS = (
        re.compile(r"\bline\s+(\d+)\s*[,:\s]+(?:col(?:umn)?\s+)?(\d+)", re.IGNORECASE),
        re.compile(r"\bline\s+(\d+)\b", re.IGNORECASE),
        re.compile(r":(\d+):(\d+)\b"),
    )

    @classmethod
    def from_exception(
        cls,
        exc: BaseException,
        stderr_text: str,
        file_path: str | None,
        display_file: str,
    ) -> list[DiagnosticItem]:
        err_type = type(exc).__name__
        err_msg = str(exc).strip()
        full_msg = f"[{err_type}] {err_msg}" if err_msg else f"[{err_type}]"

        line: int | None = None
        col: int | None = None

        for attr in ("line", "lineno", "line_number"):
            val = getattr(exc, attr, None)
            if isinstance(val, int) and val >= 1:
                line = val
                break

        for attr in ("col", "column", "col_offset"):
            val = getattr(exc, attr, None)
            if isinstance(val, int):
                if attr == "col_offset" and val >= 0:
                    col = val + 1
                    break
                if val >= 1:
                    col = val
                    break

        if line is None:
            combined = f"{err_msg}\n{stderr_text}"
            for pattern in cls.LINE_COL_PATTERNS:
                match = pattern.search(combined)
                if match:
                    line = int(match.group(1))
                    if match.lastindex and match.lastindex >= 2:
                        col = int(match.group(2))
                    break

        return [
            DiagnosticItem(
                severity="Error",
                message=full_msg,
                file_path=file_path,
                display_file=display_file,
                line=line,
                col=col,
            )
        ]


class ProblemsPanel(tk.Frame):
    """Collapsible bottom drawer listing Nexion diagnostics with click-to-jump."""

    def __init__(
        self,
        parent: tk.Widget,
        theme: dict[str, str],
        ui_font: tuple,
        ui_bold_font: tuple,
        on_select_diagnostic,
        on_close,
    ) -> None:
        super().__init__(
            parent,
            bg=theme["panel"],
            highlightbackground=theme["border"],
            highlightthickness=1,
            height=135,
        )
        self.theme = theme
        self.ui_font = ui_font
        self.ui_bold_font = ui_bold_font
        self.on_select_diagnostic = on_select_diagnostic
        self.on_close = on_close
        self.diagnostics: list[DiagnosticItem] = []

        self._build_ui()
        self.apply_theme(theme)

    def _build_ui(self) -> None:
        self.header = tk.Frame(self, padx=10, pady=4)
        self.header.pack(side="top", fill="x")

        self.title_lbl = tk.Label(
            self.header,
            text="PROBLEMS (0)",
            font=self.ui_bold_font,
            anchor="w",
        )
        self.title_lbl.pack(side="left")

        btn_cfg = {
            "relief": "flat",
            "bd": 0,
            "padx": 8,
            "pady": 2,
            "font": self.ui_font,
            "cursor": "hand2",
        }
        self.close_btn = tk.Button(
            self.header, text="✕", command=self.on_close, **btn_cfg
        )
        self.close_btn.pack(side="right")

        self.clear_btn = tk.Button(
            self.header, text="Clear", command=self.clear, **btn_cfg
        )
        self.clear_btn.pack(side="right", padx=(0, 4))

        body = tk.Frame(self)
        body.pack(side="top", fill="both", expand=True)
        self.body = body

        v_scroll = ttk.Scrollbar(body, orient="vertical")
        v_scroll.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            body,
            activestyle="none",
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=self.ui_font,
            height=4,
            yscrollcommand=v_scroll.set,
        )
        self.listbox.pack(side="left", fill="both", expand=True, padx=6, pady=4)
        v_scroll.configure(command=self.listbox.yview)

        self.listbox.bind("<Double-1>", self._on_activate)
        self.listbox.bind("<ButtonRelease-1>", self._on_activate)
        self.listbox.bind("<Return>", self._on_activate)

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["panel"], highlightbackground=theme["border"])
        self.header.configure(bg=theme["toolbar"])
        self.body.configure(bg=theme["panel"])
        self.title_lbl.configure(bg=theme["toolbar"], fg=theme["fg"])
        for btn in (self.close_btn, self.clear_btn):
            btn.configure(
                bg=theme["panel"],
                fg=theme["fg"],
                activebackground=theme["accent"],
                activeforeground="#ffffff",
            )
        self.listbox.configure(
            bg=theme["panel"],
            fg=theme["error"],
            selectbackground=theme["selection_bg"],
            selectforeground="#ffffff",
        )

    def set_diagnostics(self, items: list[DiagnosticItem]) -> None:
        self.diagnostics = list(items)
        self.listbox.delete(0, "end")
        self.title_lbl.configure(text=f"PROBLEMS ({len(self.diagnostics)})")

        if not self.diagnostics:
            self.listbox.configure(fg=self.theme["muted"])
            self.listbox.insert("end", "No problems detected.")
            return

        self.listbox.configure(fg=self.theme["error"])
        for diag in self.diagnostics:
            loc = ""
            if diag.line is not None:
                loc = f" (Ln {diag.line}" + (f", Col {diag.col})" if diag.col else ")")
            self.listbox.insert(
                "end",
                f"✖ [{diag.severity}] {diag.display_file}{loc}: {diag.message}",
            )

    def clear(self) -> None:
        self.set_diagnostics([])

    def _on_activate(self, _event=None) -> None:
        if not self.diagnostics:
            return
        cur = self.listbox.curselection()
        if not cur:
            return
        idx = cur[0]
        if 0 <= idx < len(self.diagnostics) and callable(self.on_select_diagnostic):
            self.on_select_diagnostic(self.diagnostics[idx])


# =============================================================================
# SEPARATE TERMINAL WINDOW
# =============================================================================

class TerminalWindow:
    """
    Separate Toplevel terminal window for displaying Nexion program output
    and execution diagnostics.
    """

    HEADER = "NEXION TERMINAL\n---------------------------------------------\n\n"
    FOOTER_OK = "\n[Process finished]\n"

    def __init__(
        self,
        root: tk.Tk,
        theme: dict[str, str],
        code_font: tuple[str, int],
        ui_font: tuple,
    ) -> None:
        self.root = root
        self.theme = theme
        self.code_font = code_font
        self.ui_font = ui_font
        self.window: tk.Toplevel | None = None
        self.top_bar: tk.Frame | None = None
        self.title_lbl: tk.Label | None = None
        self.output: tk.Text | None = None
        self.status_badge: tk.Label | None = None
        self.clear_btn: tk.Button | None = None
        self.close_btn: tk.Button | None = None

    def _ensure_window(self) -> None:
        if self.window is not None and self.window.winfo_exists():
            return

        win = tk.Toplevel(self.root)
        win.title("Nexion Terminal")
        win.configure(bg=self.theme["panel_dark"])
        try:
            win.geometry("760x480")
            win.minsize(340, 220)
        except tk.TclError:
            pass

        win.protocol("WM_DELETE_WINDOW", self.hide)

        top_bar = tk.Frame(
            win,
            bg=self.theme["toolbar"],
            highlightbackground=self.theme["border"],
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        top_bar.pack(side="top", fill="x")

        title_lbl = tk.Label(
            top_bar,
            text=">_ NEXION TERMINAL",
            bg=self.theme["toolbar"],
            fg=self.theme["fg"],
            font=(self.ui_font[0], self.ui_font[1], "bold"),
        )
        title_lbl.pack(side="left")

        status_badge = tk.Label(
            top_bar,
            text="Ready",
            bg=self.theme["toolbar"],
            fg=self.theme["muted"],
            font=self.ui_font,
        )
        status_badge.pack(side="left", padx=(12, 0))

        btn_cfg = {
            "bg": self.theme["panel"],
            "fg": self.theme["fg"],
            "activebackground": self.theme["accent"],
            "activeforeground": "#ffffff",
            "relief": "flat",
            "bd": 0,
            "padx": 10,
            "pady": 4,
            "font": self.ui_font,
            "cursor": "hand2",
        }

        close_btn = tk.Button(top_bar, text="Close", command=self.hide, **btn_cfg)
        close_btn.pack(side="right", padx=(6, 0))

        clear_btn = tk.Button(
            top_bar, text="Clear Terminal", command=self.clear, **btn_cfg
        )
        clear_btn.pack(side="right")

        body = tk.Frame(win, bg=self.theme["panel_dark"])
        body.pack(side="top", fill="both", expand=True)

        v_scroll = ttk.Scrollbar(body, orient="vertical")
        v_scroll.pack(side="right", fill="y")

        text = tk.Text(
            body,
            bg=self.theme["panel_dark"],
            fg=self.theme["fg"],
            insertbackground=self.theme["panel_dark"],
            selectbackground=self.theme["selection_bg"],
            selectforeground=self.theme["selection_fg"],
            font=self.code_font,
            wrap="word",
            state="disabled",
            relief="flat",
            bd=0,
            padx=12,
            pady=10,
            yscrollcommand=v_scroll.set,
        )
        text.pack(side="left", fill="both", expand=True)
        v_scroll.configure(command=text.yview)

        self.window = win
        self.top_bar = top_bar
        self.title_lbl = title_lbl
        self.output = text
        self.status_badge = status_badge
        self.clear_btn = clear_btn
        self.close_btn = close_btn
        self.apply_theme(self.theme)

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        if self.window is None or not self.window.winfo_exists():
            return
        self.window.configure(bg=theme["panel_dark"])
        if self.top_bar:
            self.top_bar.configure(
                bg=theme["toolbar"], highlightbackground=theme["border"]
            )
        if self.title_lbl:
            self.title_lbl.configure(bg=theme["toolbar"], fg=theme["fg"])
        if self.status_badge:
            self.status_badge.configure(bg=theme["toolbar"])
        for btn in (self.clear_btn, self.close_btn):
            if btn:
                btn.configure(
                    bg=theme["panel"],
                    fg=theme["fg"],
                    activebackground=theme["accent"],
                    activeforeground="#ffffff",
                )
        if self.output:
            self.output.configure(
                bg=theme["panel_dark"],
                fg=theme["fg"],
                selectbackground=theme["selection_bg"],
                selectforeground=theme["selection_fg"],
            )
            self.output.tag_configure("header", foreground=theme["syn_boolean"])
            self.output.tag_configure("stdout", foreground=theme["fg"])
            self.output.tag_configure("stderr", foreground=theme["error"])
            self.output.tag_configure("error", foreground=theme["error"])
            self.output.tag_configure("footer", foreground=theme["ok"])

    def apply_font(self, code_font: tuple[str, int]) -> None:
        self.code_font = code_font
        if self.output is not None and self.output.winfo_exists():
            self.output.configure(font=code_font)

    def show(self) -> None:
        self._ensure_window()
        assert self.window is not None
        try:
            self.window.deiconify()
            self.window.lift()
            self.window.focus_set()
        except tk.TclError:
            pass

    def hide(self) -> None:
        if self.window is not None and self.window.winfo_exists():
            try:
                self.window.withdraw()
            except tk.TclError:
                pass
        try:
            self.root.deiconify()
            self.root.lift()
        except tk.TclError:
            pass

    def clear(self) -> None:
        self._ensure_window()
        assert self.output is not None
        try:
            self.output.configure(state="normal")
            self.output.delete("1.0", "end")
        finally:
            self.output.configure(state="disabled")
        self._set_status("Cleared", self.theme["muted"])

    def _append(self, text: str, tag: str = "stdout") -> None:
        if not text:
            return
        self._ensure_window()
        assert self.output is not None
        try:
            self.output.configure(state="normal")
            self.output.insert("end", text, tag)
            self.output.see("end")
        finally:
            self.output.configure(state="disabled")

    def _set_status(self, label: str, color: str) -> None:
        if self.status_badge is not None and self.status_badge.winfo_exists():
            self.status_badge.configure(text=label, fg=color)

    def begin_run(self) -> None:
        self.show()
        self.clear()
        self._set_status("Running...", self.theme["warning"])
        self._append(self.HEADER, "header")

    def finish_success(self, stdout_text: str, stderr_text: str) -> None:
        if stdout_text:
            self._append(stdout_text, "stdout")
            if not stdout_text.endswith("\n"):
                self._append("\n", "stdout")
        if stderr_text:
            self._append(stderr_text, "stderr")
            if not stderr_text.endswith("\n"):
                self._append("\n", "stderr")

        self._append(self.FOOTER_OK, "footer")
        self._set_status("Finished", self.theme["ok"])

    def finish_error(
        self, stdout_text: str, stderr_text: str, exc: BaseException
    ) -> None:
        if stdout_text:
            self._append(stdout_text, "stdout")
            if not stdout_text.endswith("\n"):
                self._append("\n", "stdout")
        if stderr_text:
            self._append(stderr_text, "stderr")
            if not stderr_text.endswith("\n"):
                self._append("\n", "stderr")

        err_type = type(exc).__name__
        err_msg = str(exc).strip()
        formatted = f"\n[{err_type}] {err_msg}\n" if err_msg else f"\n[{err_type}]\n"
        self._append(formatted, "error")
        self._set_status("Error", self.theme["error"])


# =============================================================================
# APPEARANCE DIALOG (THEME, FONT FAMILY & FONT SIZE)
# =============================================================================

class AppearanceDialog(tk.Toplevel):
    """Live-preview Theme, Font Family, and Font Size selector dialog."""

    def __init__(
        self,
        parent: tk.Tk,
        theme: dict[str, str],
        ui_font: tuple,
        ui_bold_font: tuple,
        available_fonts: list[str],
        current_theme_name: str,
        current_font_family: str,
        current_font_size: int,
        on_apply,
    ) -> None:
        super().__init__(parent)
        self.title("Appearance — Theme & Fonts")
        self.theme = theme
        self.ui_font = ui_font
        self.ui_bold_font = ui_bold_font
        self.available_fonts = available_fonts
        self.on_apply = on_apply

        self.selected_theme = current_theme_name
        self.selected_family = current_font_family
        self.size_var = tk.IntVar(value=current_font_size)

        try:
            self.geometry("500x430")
            self.minsize(340, 340)
            self.transient(parent)
        except tk.TclError:
            pass

        self._build_ui()
        self._apply_dialog_theme(theme)

        self.bind("<Escape>", lambda _e: self.destroy())
        try:
            self.grab_set()
        except tk.TclError:
            pass

    def _build_ui(self) -> None:
        self.container = tk.Frame(self, padx=14, pady=12)
        self.container.pack(fill="both", expand=True)

        # Two-column selector area (Themes on left, Font Families on right)
        columns = tk.Frame(self.container)
        columns.pack(side="top", fill="both", expand=True)
        self.columns = columns

        # Left: Themes
        left_col = tk.Frame(columns)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.left_col = left_col

        self.theme_lbl = tk.Label(
            left_col, text="Color Theme", font=self.ui_bold_font, anchor="w"
        )
        self.theme_lbl.pack(side="top", fill="x", pady=(0, 4))

        self.theme_list = tk.Listbox(
            left_col,
            activestyle="none",
            relief="flat",
            highlightthickness=1,
            font=self.ui_font,
            exportselection=False,
        )
        self.theme_list.pack(side="top", fill="both", expand=True)

        theme_names = list(THEMES.keys())
        for t_name in theme_names:
            self.theme_list.insert("end", t_name)
        if self.selected_theme in theme_names:
            idx = theme_names.index(self.selected_theme)
            self.theme_list.selection_set(idx)
            self.theme_list.see(idx)

        self.theme_list.bind("<<ListboxSelect>>", self._on_theme_picked)

        # Right: Font Families
        right_col = tk.Frame(columns)
        right_col.pack(side="left", fill="both", expand=True, padx=(6, 0))
        self.right_col = right_col

        self.font_lbl = tk.Label(
            right_col, text="Editor Font", font=self.ui_bold_font, anchor="w"
        )
        self.font_lbl.pack(side="top", fill="x", pady=(0, 4))

        font_wrap = tk.Frame(right_col)
        font_wrap.pack(side="top", fill="both", expand=True)
        self.font_wrap = font_wrap

        f_scroll = ttk.Scrollbar(font_wrap, orient="vertical")
        f_scroll.pack(side="right", fill="y")

        self.font_list = tk.Listbox(
            font_wrap,
            activestyle="none",
            relief="flat",
            highlightthickness=1,
            font=self.ui_font,
            exportselection=False,
            yscrollcommand=f_scroll.set,
        )
        self.font_list.pack(side="left", fill="both", expand=True)
        f_scroll.configure(command=self.font_list.yview)

        for fam in self.available_fonts:
            self.font_list.insert("end", fam)
        if self.selected_family in self.available_fonts:
            f_idx = self.available_fonts.index(self.selected_family)
            self.font_list.selection_set(f_idx)
            self.font_list.see(f_idx)

        self.font_list.bind("<<ListboxSelect>>", self._on_font_picked)

        # Font Size Bar
        self.size_bar = tk.Frame(self.container, pady=10)
        self.size_bar.pack(side="top", fill="x")

        self.size_lbl = tk.Label(
            self.size_bar, text="Font Size (pt):", font=self.ui_bold_font
        )
        self.size_lbl.pack(side="left", padx=(0, 8))

        btn_cfg = {
            "relief": "flat",
            "bd": 0,
            "padx": 10,
            "pady": 3,
            "font": self.ui_bold_font,
            "cursor": "hand2",
        }
        self.dec_btn = tk.Button(
            self.size_bar, text="-", command=lambda: self._step_size(-1), **btn_cfg
        )
        self.dec_btn.pack(side="left")

        self.size_value_lbl = tk.Label(
            self.size_bar,
            textvariable=self.size_var,
            font=self.ui_bold_font,
            width=4,
            anchor="center",
        )
        self.size_value_lbl.pack(side="left", padx=4)

        self.inc_btn = tk.Button(
            self.size_bar, text="+", command=lambda: self._step_size(1), **btn_cfg
        )
        self.inc_btn.pack(side="left")

        # Bottom Actions
        self.bottom_bar = tk.Frame(self.container)
        self.bottom_bar.pack(side="bottom", fill="x", pady=(4, 0))

        self.reset_btn = tk.Button(
            self.bottom_bar,
            text="Reset Defaults",
            command=self._reset_defaults,
            relief="flat",
            bd=0,
            padx=12,
            pady=5,
            font=self.ui_font,
            cursor="hand2",
        )
        self.reset_btn.pack(side="left")

        self.close_btn = tk.Button(
            self.bottom_bar,
            text="Done",
            command=self.destroy,
            relief="flat",
            bd=0,
            padx=16,
            pady=5,
            font=self.ui_bold_font,
            cursor="hand2",
        )
        self.close_btn.pack(side="right")

    def _apply_dialog_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["panel"])
        for frame in (
            self.container,
            self.columns,
            self.left_col,
            self.right_col,
            self.font_wrap,
            self.size_bar,
            self.bottom_bar,
        ):
            frame.configure(bg=theme["panel"])
        for lbl in (self.theme_lbl, self.font_lbl, self.size_lbl, self.size_value_lbl):
            lbl.configure(bg=theme["panel"], fg=theme["fg"])
        for lb in (self.theme_list, self.font_list):
            lb.configure(
                bg=theme["bg"],
                fg=theme["fg"],
                selectbackground=theme["accent"],
                selectforeground="#ffffff",
                highlightbackground=theme["border"],
            )
        for btn in (self.dec_btn, self.inc_btn, self.reset_btn):
            btn.configure(
                bg=theme["toolbar"],
                fg=theme["fg"],
                activebackground=theme["accent"],
                activeforeground="#ffffff",
            )
        self.close_btn.configure(
            bg=theme["accent"],
            fg="#ffffff",
            activebackground=theme["accent_hover"],
            activeforeground="#ffffff",
        )

    def _emit_change(self) -> None:
        if callable(self.on_apply):
            new_theme = self.on_apply(
                self.selected_theme,
                self.selected_family,
                self.size_var.get(),
            )
            if isinstance(new_theme, dict):
                self._apply_dialog_theme(new_theme)

    def _on_theme_picked(self, _event=None) -> None:
        cur = self.theme_list.curselection()
        if cur:
            self.selected_theme = self.theme_list.get(cur[0])
            self._emit_change()

    def _on_font_picked(self, _event=None) -> None:
        cur = self.font_list.curselection()
        if cur:
            self.selected_family = self.font_list.get(cur[0])
            self._emit_change()

    def _step_size(self, delta: int) -> None:
        new_size = max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, self.size_var.get() + delta))
        self.size_var.set(new_size)
        self._emit_change()

    def _reset_defaults(self) -> None:
        self.selected_theme = DEFAULT_THEME_NAME
        if self.available_fonts:
            self.selected_family = self.available_fonts[0]
        self.size_var.set(DEFAULT_FONT_SIZE)

        theme_names = list(THEMES.keys())
        self.theme_list.selection_clear(0, "end")
        if self.selected_theme in theme_names:
            idx = theme_names.index(self.selected_theme)
            self.theme_list.selection_set(idx)
            self.theme_list.see(idx)

        self.font_list.selection_clear(0, "end")
        if self.selected_family in self.available_fonts:
            f_idx = self.available_fonts.index(self.selected_family)
            self.font_list.selection_set(f_idx)
            self.font_list.see(f_idx)

        self._emit_change()


# =============================================================================
# DARK MODAL DIALOGS (ABOUT & LANGUAGE REFERENCE)
# =============================================================================

class InfoDialog(tk.Toplevel):
    """Theme-aware modal dialog for About and Language Information."""

    def __init__(
        self,
        parent: tk.Tk,
        title: str,
        body_text: str,
        theme: dict[str, str],
        ui_font: tuple,
        code_font: tuple[str, int],
        width: int = 460,
        height: int = 340,
    ) -> None:
        super().__init__(parent)
        self.title(title)
        self.configure(bg=theme["panel"])
        try:
            self.geometry(f"{width}x{height}")
            self.resizable(True, True)
            self.transient(parent)
        except tk.TclError:
            pass

        container = tk.Frame(self, bg=theme["panel"], padx=18, pady=16)
        container.pack(fill="both", expand=True)

        text_frame = tk.Frame(
            container,
            bg=theme["bg"],
            highlightbackground=theme["border"],
            highlightthickness=1,
        )
        text_frame.pack(fill="both", expand=True)

        scroll = ttk.Scrollbar(text_frame, orient="vertical")
        scroll.pack(side="right", fill="y")

        text_box = tk.Text(
            text_frame,
            bg=theme["bg"],
            fg=theme["fg"],
            font=code_font,
            wrap="word",
            relief="flat",
            bd=0,
            padx=14,
            pady=12,
            yscrollcommand=scroll.set,
        )
        text_box.insert("1.0", body_text)
        text_box.configure(state="disabled")
        text_box.pack(side="left", fill="both", expand=True)
        scroll.configure(command=text_box.yview)

        btn_bar = tk.Frame(container, bg=theme["panel"])
        btn_bar.pack(fill="x", pady=(12, 0))

        close_btn = tk.Button(
            btn_bar,
            text="Close",
            command=self.destroy,
            bg=theme["accent"],
            fg="#ffffff",
            activebackground=theme["accent_hover"],
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=16,
            pady=5,
            font=ui_font,
            cursor="hand2",
        )
        close_btn.pack(side="right")

        self.bind("<Escape>", lambda _e: self.destroy())
        self.bind("<Return>", lambda _e: self.destroy())
        try:
            self.grab_set()
            close_btn.focus_set()
        except tk.TclError:
            pass


# =============================================================================
# STATUS BAR
# =============================================================================

class StatusBar(tk.Frame):
    """Bottom status bar showing file, dirty state, problems badge, theme, and cursor."""

    def __init__(
        self,
        parent: tk.Widget,
        theme: dict[str, str],
        ui_font: tuple,
        on_click_problems=None,
        on_click_appearance=None,
        pack_before: tk.Widget | None = None,
    ) -> None:
        super().__init__(
            parent,
            bg=theme["panel"],
            highlightbackground=theme["border"],
            highlightthickness=1,
            padx=8,
            pady=3,
        )
        self.theme = theme
        self.ui_font = ui_font
        self.visible = True
        self._pack_before = pack_before

        self.file_label = tk.Label(self, text="Untitled-1.nxn", font=self.ui_font)
        self.file_label.pack(side="left")

        self.state_label = tk.Label(self, text="Saved", font=self.ui_font)
        self.state_label.pack(side="left", padx=(10, 0))

        self.problems_label = tk.Label(
            self,
            text="✖ 0",
            font=self.ui_font,
            cursor="hand2",
            padx=6,
        )
        self.problems_label.pack(side="left", padx=(10, 0))
        if callable(on_click_problems):
            self.problems_label.bind("<Button-1>", lambda _e: on_click_problems())

        self.appearance_label = tk.Label(
            self,
            text="",
            font=self.ui_font,
            cursor="hand2",
            padx=6,
        )
        self.appearance_label.pack(side="right")
        if callable(on_click_appearance):
            self.appearance_label.bind("<Button-1>", lambda _e: on_click_appearance())

        self.cursor_label = tk.Label(self, text="Ln 1, Col 1", font=self.ui_font)
        self.cursor_label.pack(side="right", padx=(0, 12))

        self.apply_theme(theme)

    def apply_theme(self, theme: dict[str, str]) -> None:
        self.theme = theme
        self.configure(bg=theme["panel"], highlightbackground=theme["border"])
        for lbl in (
            self.file_label,
            self.state_label,
            self.problems_label,
            self.appearance_label,
            self.cursor_label,
        ):
            lbl.configure(bg=theme["panel"], fg=theme["fg"])
        self.appearance_label.configure(fg=theme["muted"])

    def update_info(
        self,
        filename: str,
        is_dirty: bool,
        line: int,
        col: int,
        error_count: int,
        theme_name: str,
        font_size: int,
    ) -> None:
        self.file_label.configure(text=filename)
        if is_dirty:
            self.state_label.configure(text="Unsaved *", fg=self.theme["warning"])
        else:
            self.state_label.configure(text="Saved", fg=self.theme["ok"])

        self.problems_label.configure(
            text=f"✖ {error_count}",
            fg=self.theme["error"] if error_count > 0 else self.theme["muted"],
        )
        self.cursor_label.configure(text=f"Ln {line}, Col {col}")
        self.appearance_label.configure(text=f"{theme_name}  |  {font_size}pt")

    def toggle(self) -> bool:
        self.visible = not self.visible
        if self.visible:
            if self._pack_before is not None and self._pack_before.winfo_exists():
                self.pack(side="bottom", fill="x", before=self._pack_before)
            else:
                self.pack(side="bottom", fill="x")
        else:
            self.pack_forget()
        return self.visible


# =============================================================================
# MAIN APPLICATION CONTROLLER
# =============================================================================

class NexionIDE:
    """Main Nexion IDE controller coordinating UI, tabs, explorer, themes, and execution."""

    FILE_TYPES = [
        ("Nexion Files", "*.nxn"),
        ("Text Files", "*.txt"),
        ("All Files", "*.*"),
    ]

    STARTER_CODE = (
        "// Welcome to Nexion IDE\n"
        'let language = "Nexion";\n'
        "let year = 2026;\n\n"
        "fun greet(name) {\n"
        '    say("Hello, " + name + "!");\n'
        "}\n\n"
        "greet(language);\n"
        'say("Year: " + toString(year));\n'
    )

    ABOUT_TEXT = (
        "Nexion IDE\n\n"
        "A graphical development environment\n"
        "for the Nexion programming language.\n\n"
        "Powered by Python and Tkinter."
    )

    LANGUAGE_INFO_TEXT = (
        "NEXION LANGUAGE REFERENCE\n"
        "=============================================\n\n"
        "Variables & Assignment\n"
        '  let name = "Nexion";\n'
        "  let count = 10;\n"
        "  count = count + 1;\n\n"
        "Data Types\n"
        "  - Integers & Floating-point numbers\n"
        "  - Strings\n"
        "  - Booleans: true, false\n"
        "  - Null value: none\n"
        "  - Lists & Dictionaries\n\n"
        "Output & Built-in Functions\n"
        "  say(value)      Print value to output\n"
        "  length(item)    Length of string or collection\n"
        "  typeOf(value)   Type name of a value\n"
        "  toString(value) Convert value to string\n\n"
        "Operators\n"
        "  Arithmetic : +  -  *  /  %  **\n"
        "  Comparison : ==  !=  >  <  >=  <=\n"
        "  Logical    : and  or  not\n"
        "  Membership : in\n\n"
        "Conditionals\n"
        "  if x > 0 {\n"
        '      say("Positive");\n'
        "  } else if x == 0 {\n"
        '      say("Zero");\n'
        "  } else {\n"
        '      say("Negative");\n'
        "  }\n\n"
        "Loops\n"
        "  while condition {\n"
        "      // Use 'next' to continue, 'exit' to break\n"
        "  }\n\n"
        "Functions\n"
        "  fun add(a, b) {\n"
        "      return a + b;\n"
        "  }\n\n"
        "Collections\n"
        "  Supports lists, nested lists, dictionaries,\n"
        "  indexing, indexed assignment, chained indexing,\n"
        "  slicing, and 'in' membership checks.\n\n"
        "Comments\n"
        "  // Single-line comment\n"
    )

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.settings = SettingsStore()
        self.available_fonts = discover_monospace_fonts(self.root)

        self.theme_name: str = self.settings.theme_name
        self.theme: dict[str, str] = THEMES[self.theme_name]

        saved_family = self.settings.font_family
        self.font_family: str = (
            saved_family
            if saved_family in self.available_fonts
            else self.available_fonts[0]
        )
        self.font_size: int = self.settings.font_size
        self.code_font: tuple[str, int] = (self.font_family, self.font_size)

        self.ui_font = resolve_ui_font(self.root, size=10)
        self.ui_bold_font = resolve_ui_font(self.root, size=10, bold=True)

        self._is_running: bool = False
        self.explorer_visible: bool = False
        self.problems_visible: bool = False
        self._appearance_dialog: AppearanceDialog | None = None
        self._info_dialog: InfoDialog | None = None

        self._configure_root()
        self._configure_ttk_theme()
        self._build_menu_bar()
        self._build_toolbar()
        self._build_main_layout()

        self.status_bar = StatusBar(
            self.root,
            theme=self.theme,
            ui_font=self.ui_font,
            on_click_problems=self.toggle_problems_panel,
            on_click_appearance=self.open_appearance_dialog,
            pack_before=self.h_paned,
        )
        self.status_bar.pack(side="bottom", fill="x", before=self.h_paned)

        self.terminal = TerminalWindow(
            self.root,
            theme=self.theme,
            code_font=self.code_font,
            ui_font=self.ui_font,
        )

        self._bind_shortcuts()

        # Open starter sample in initial tab
        self.workspace.create_tab(
            content=self.STARTER_CODE, file_path=None, select=True
        )
        self._sync_ui_state()

    def _configure_root(self) -> None:
        self.root.title("Nexion IDE")
        self.root.configure(bg=self.theme["bg"])
        try:
            self.root.geometry("1160x760")
            self.root.minsize(360, 300)
        except tk.TclError:
            pass
        self.root.protocol("WM_DELETE_WINDOW", self.exit_ide)

    def _configure_ttk_theme(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Vertical.TScrollbar",
            background=self.theme["toolbar"],
            troughcolor=self.theme["bg"],
            bordercolor=self.theme["border"],
            arrowcolor=self.theme["fg"],
            relief="flat",
        )
        style.configure(
            "Horizontal.TScrollbar",
            background=self.theme["toolbar"],
            troughcolor=self.theme["bg"],
            bordercolor=self.theme["border"],
            arrowcolor=self.theme["fg"],
            relief="flat",
        )
        style.map(
            "Vertical.TScrollbar",
            background=[("active", self.theme["muted"])],
        )
        style.map(
            "Horizontal.TScrollbar",
            background=[("active", self.theme["muted"])],
        )
        style.configure(
            "Nexion.Treeview",
            background=self.theme["panel"],
            fieldbackground=self.theme["panel"],
            foreground=self.theme["fg"],
            borderwidth=0,
            font=self.ui_font,
            rowheight=24,
        )
        style.map(
            "Nexion.Treeview",
            background=[("selected", self.theme["selection_bg"])],
            foreground=[("selected", "#ffffff")],
        )

    # -------------------------------------------------------------------------
    # Menu Bar, Toolbar & Main Paned Layout
    # -------------------------------------------------------------------------

    def _build_menu_bar(self) -> None:
        self.menubar = tk.Menu(
            self.root,
            bg=self.theme["panel"],
            fg=self.theme["fg"],
            activebackground=self.theme["accent"],
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
        )

        menu_cfg = {
            "tearoff": 0,
            "bg": self.theme["panel"],
            "fg": self.theme["fg"],
            "activebackground": self.theme["accent"],
            "activeforeground": "#ffffff",
            "bd": 0,
        }

        # File menu
        self.file_menu = tk.Menu(self.menubar, **menu_cfg)
        self.file_menu.add_command(
            label="New File", accelerator="Ctrl+N", command=self.new_file
        )
        self.file_menu.add_command(
            label="Open File...", accelerator="Ctrl+O", command=self.open_file
        )
        self.file_menu.add_command(
            label="Open Folder...", command=self.open_project_folder
        )

        self.recent_menu = tk.Menu(self.file_menu, **menu_cfg)
        self.file_menu.add_cascade(label="Open Recent", menu=self.recent_menu)
        self._rebuild_recent_menu()

        self.file_menu.add_separator()
        self.file_menu.add_command(
            label="Save", accelerator="Ctrl+S", command=self.save_file
        )
        self.file_menu.add_command(
            label="Save As...", accelerator="Ctrl+Shift+S", command=self.save_file_as
        )
        self.file_menu.add_command(
            label="Close Tab", accelerator="Ctrl+W", command=self.close_active_tab
        )
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Exit", command=self.exit_ide)
        self.menubar.add_cascade(label="File", menu=self.file_menu)

        # Edit menu
        self.edit_menu = tk.Menu(self.menubar, **menu_cfg)
        self.edit_menu.add_command(
            label="Undo", accelerator="Ctrl+Z", command=self._action_undo
        )
        self.edit_menu.add_command(
            label="Redo", accelerator="Ctrl+Y", command=self._action_redo
        )
        self.edit_menu.add_separator()
        self.edit_menu.add_command(
            label="Cut", accelerator="Ctrl+X", command=self._action_cut
        )
        self.edit_menu.add_command(
            label="Copy", accelerator="Ctrl+C", command=self._action_copy
        )
        self.edit_menu.add_command(
            label="Paste", accelerator="Ctrl+V", command=self._action_paste
        )
        self.edit_menu.add_separator()
        self.edit_menu.add_command(
            label="Select All", accelerator="Ctrl+A", command=self._action_select_all
        )
        self.edit_menu.add_command(
            label="Toggle Comment",
            accelerator="Ctrl+/",
            command=self._action_toggle_comment,
        )
        self.edit_menu.add_command(
            label="Trigger Autocomplete",
            accelerator="Ctrl+Space",
            command=self._action_trigger_autocomplete,
        )
        self.edit_menu.add_separator()
        self.edit_menu.add_command(
            label="Find...", accelerator="Ctrl+F", command=self.open_find
        )
        self.edit_menu.add_command(
            label="Replace...", accelerator="Ctrl+H", command=self.open_replace
        )
        self.edit_menu.add_command(
            label="Go to Line...", accelerator="Ctrl+G", command=self.open_goto_line
        )
        self.menubar.add_cascade(label="Edit", menu=self.edit_menu)

        # Run menu
        self.run_menu = tk.Menu(self.menubar, **menu_cfg)
        self.run_menu.add_command(
            label="Run Program", accelerator="Ctrl+R", command=self.run_program
        )
        self.run_menu.add_command(
            label="Open Terminal",
            accelerator="Ctrl+Shift+T",
            command=self.open_terminal,
        )
        self.run_menu.add_command(
            label="Clear Terminal", command=self.clear_terminal
        )
        self.menubar.add_cascade(label="Run", menu=self.run_menu)

        # View menu
        self.explorer_var = tk.BooleanVar(value=False)
        self.problems_var = tk.BooleanVar(value=False)
        self.line_numbers_var = tk.BooleanVar(value=True)
        self.word_wrap_var = tk.BooleanVar(value=False)
        self.status_bar_var = tk.BooleanVar(value=True)

        self.view_menu = tk.Menu(self.menubar, **menu_cfg)
        self.view_menu.add_checkbutton(
            label="Project Explorer",
            accelerator="Ctrl+B",
            variable=self.explorer_var,
            command=self.toggle_project_explorer,
        )
        self.view_menu.add_checkbutton(
            label="Problems Panel",
            variable=self.problems_var,
            command=self.toggle_problems_panel,
        )
        self.view_menu.add_separator()
        self.view_menu.add_checkbutton(
            label="Line Numbers",
            variable=self.line_numbers_var,
            command=self.toggle_line_numbers,
        )
        self.view_menu.add_checkbutton(
            label="Word Wrap",
            variable=self.word_wrap_var,
            command=self.toggle_word_wrap,
        )
        self.view_menu.add_checkbutton(
            label="Status Bar",
            variable=self.status_bar_var,
            command=self.toggle_status_bar,
        )
        self.menubar.add_cascade(label="View", menu=self.view_menu)

        # Appearance menu (Themes & Fonts)
        self.theme_radio_var = tk.StringVar(value=self.theme_name)
        self.appearance_menu = tk.Menu(self.menubar, **menu_cfg)
        self.appearance_menu.add_command(
            label="Theme & Fonts...", command=self.open_appearance_dialog
        )
        self.appearance_menu.add_separator()
        for t_name in THEMES:
            self.appearance_menu.add_radiobutton(
                label=t_name,
                variable=self.theme_radio_var,
                value=t_name,
                command=lambda n=t_name: self.set_appearance(
                    n, self.font_family, self.font_size
                ),
            )
        self.appearance_menu.add_separator()
        self.appearance_menu.add_command(
            label="Increase Font Size",
            accelerator="Ctrl+=",
            command=lambda: self.step_font_size(1),
        )
        self.appearance_menu.add_command(
            label="Decrease Font Size",
            accelerator="Ctrl+-",
            command=lambda: self.step_font_size(-1),
        )
        self.appearance_menu.add_command(
            label="Reset Font Size",
            accelerator="Ctrl+0",
            command=lambda: self.set_appearance(
                self.theme_name, self.font_family, DEFAULT_FONT_SIZE
            ),
        )
        self.menubar.add_cascade(label="Appearance", menu=self.appearance_menu)

        # Help menu
        self.help_menu = tk.Menu(self.menubar, **menu_cfg)
        self.help_menu.add_command(
            label="Language Information", command=self.show_language_info
        )
        self.help_menu.add_command(
            label="About Nexion IDE", command=self.show_about
        )
        self.menubar.add_cascade(label="Help", menu=self.help_menu)

        self.root.configure(menu=self.menubar)

    def _build_toolbar(self) -> None:
        self.toolbar = tk.Frame(
            self.root,
            bg=self.theme["toolbar"],
            highlightbackground=self.theme["border"],
            highlightthickness=1,
            padx=8,
            pady=5,
        )
        self.toolbar.pack(side="top", fill="x")

        self.brand_lbl = tk.Label(
            self.toolbar,
            text="✦ NEXION",
            bg=self.theme["accent"],
            fg="#ffffff",
            font=self.ui_bold_font,
            padx=8,
            pady=4,
        )
        self.brand_lbl.pack(side="left", padx=(0, 8))

        std_btn = {
            "bg": self.theme["panel"],
            "fg": self.theme["fg"],
            "activebackground": self.theme["accent"],
            "activeforeground": "#ffffff",
            "relief": "flat",
            "bd": 0,
            "padx": 8,
            "pady": 4,
            "font": self.ui_font,
            "cursor": "hand2",
        }

        self.files_btn = tk.Button(
            self.toolbar,
            text="Files",
            command=self.toggle_project_explorer,
            **std_btn,
        )
        self.files_btn.pack(side="left", padx=2)

        self.new_btn = tk.Button(
            self.toolbar, text="+ New", command=self.new_file, **std_btn
        )
        self.new_btn.pack(side="left", padx=2)

        self.open_btn = tk.Button(
            self.toolbar, text="Open", command=self.open_file, **std_btn
        )
        self.open_btn.pack(side="left", padx=2)

        self.save_btn = tk.Button(
            self.toolbar, text="Save", command=self.save_file, **std_btn
        )
        self.save_btn.pack(side="left", padx=2)

        self.div1 = tk.Frame(self.toolbar, bg=self.theme["border"], width=1, height=20)
        self.div1.pack(side="left", padx=6, fill="y")

        self.run_btn = tk.Button(
            self.toolbar,
            text="▶ Run",
            command=self.run_program,
            bg=self.theme["green"],
            fg="#ffffff",
            activebackground=self.theme["green_hover"],
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=12,
            pady=4,
            font=self.ui_bold_font,
            cursor="hand2",
        )
        self.run_btn.pack(side="left", padx=2)

        self.term_btn = tk.Button(
            self.toolbar, text=">_ Term", command=self.open_terminal, **std_btn
        )
        self.term_btn.pack(side="left", padx=2)

        self.style_btn = tk.Button(
            self.toolbar,
            text="Style",
            command=self.open_appearance_dialog,
            **std_btn,
        )
        self.style_btn.pack(side="right", padx=2)

        self.suggest_btn = tk.Button(
            self.toolbar,
            text="Suggest",
            command=self._action_trigger_autocomplete,
            **std_btn,
        )
        self.suggest_btn.pack(side="right", padx=2)

    def _build_main_layout(self) -> None:
        # Horizontal PanedWindow: [ProjectExplorer] | [Right Area]
        self.h_paned = tk.PanedWindow(
            self.root,
            orient="horizontal",
            bg=self.theme["border"],
            sashwidth=4,
            bd=0,
            relief="flat",
        )
        self.h_paned.pack(side="top", fill="both", expand=True)

        self.explorer = ProjectExplorer(
            self.h_paned,
            theme=self.theme,
            ui_font=self.ui_font,
            ui_bold_font=self.ui_bold_font,
            initial_dir=self.settings.project_dir,
            on_open_file=self.open_file_path,
            on_create_file_in_dir=self.create_file_in_directory,
            on_dir_change=self._on_explorer_dir_changed,
        )

        # Vertical PanedWindow on right: [EditorWorkspace] / [ProblemsPanel]
        self.v_paned = tk.PanedWindow(
            self.h_paned,
            orient="vertical",
            bg=self.theme["border"],
            sashwidth=4,
            bd=0,
            relief="flat",
        )
        self.h_paned.add(self.v_paned, stretch="always")

        self.workspace = EditorWorkspace(
            self.v_paned,
            theme=self.theme,
            code_font=self.code_font,
            ui_font=self.ui_font,
            on_active_change=self._sync_ui_state,
            on_close_tab=self.close_tab,
            on_new_tab=self.new_file,
        )
        self.v_paned.add(self.workspace, stretch="always")

        self.problems_panel = ProblemsPanel(
            self.v_paned,
            theme=self.theme,
            ui_font=self.ui_font,
            ui_bold_font=self.ui_bold_font,
            on_select_diagnostic=self._jump_to_diagnostic,
            on_close=lambda: self._set_problems_visible(False),
        )

    def _on_explorer_dir_changed(self, new_dir: str) -> None:
        self.settings.project_dir = new_dir

    # -------------------------------------------------------------------------
    # Appearance (Themes & Fonts)
    # -------------------------------------------------------------------------

    def open_appearance_dialog(self) -> None:
        if (
            self._appearance_dialog is not None
            and self._appearance_dialog.winfo_exists()
        ):
            try:
                self._appearance_dialog.deiconify()
                self._appearance_dialog.lift()
                self._appearance_dialog.focus_set()
            except tk.TclError:
                pass
            return

        self._appearance_dialog = AppearanceDialog(
            self.root,
            theme=self.theme,
            ui_font=self.ui_font,
            ui_bold_font=self.ui_bold_font,
            available_fonts=self.available_fonts,
            current_theme_name=self.theme_name,
            current_font_family=self.font_family,
            current_font_size=self.font_size,
            on_apply=self.set_appearance,
        )

    def step_font_size(self, delta: int) -> None:
        new_size = max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, self.font_size + delta))
        self.set_appearance(self.theme_name, self.font_family, new_size)

    def set_appearance(
        self, theme_name: str, font_family: str, font_size: int
    ) -> dict[str, str]:
        if theme_name in THEMES:
            self.theme_name = theme_name
            self.theme = THEMES[theme_name]
            self.theme_radio_var.set(theme_name)
            self.settings.theme_name = theme_name

        if font_family:
            self.font_family = font_family
            self.settings.font_family = font_family

        self.font_size = max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, int(font_size)))
        self.settings.font_size = self.font_size
        self.code_font = (self.font_family, self.font_size)

        self._apply_theme_everywhere()
        self.workspace.apply_font(self.code_font)
        self.terminal.apply_font(self.code_font)
        self._sync_ui_state()
        return self.theme

    def _apply_theme_everywhere(self) -> None:
        t = self.theme
        self.root.configure(bg=t["bg"])
        self._configure_ttk_theme()

        self.toolbar.configure(bg=t["toolbar"], highlightbackground=t["border"])
        self.brand_lbl.configure(bg=t["accent"], fg="#ffffff")
        self.div1.configure(bg=t["border"])
        self.run_btn.configure(
            bg=t["green"],
            fg="#ffffff",
            activebackground=t["green_hover"],
            activeforeground="#ffffff",
        )
        for btn in (
            self.files_btn,
            self.new_btn,
            self.open_btn,
            self.save_btn,
            self.term_btn,
            self.style_btn,
            self.suggest_btn,
        ):
            btn.configure(
                bg=t["panel"],
                fg=t["fg"],
                activebackground=t["accent"],
                activeforeground="#ffffff",
            )

        for menu in (
            self.menubar,
            self.file_menu,
            self.recent_menu,
            self.edit_menu,
            self.run_menu,
            self.view_menu,
            self.appearance_menu,
            self.help_menu,
        ):
            menu.configure(
                bg=t["panel"],
                fg=t["fg"],
                activebackground=t["accent"],
                activeforeground="#ffffff",
            )

        self.h_paned.configure(bg=t["border"])
        self.v_paned.configure(bg=t["border"])
        self.explorer.apply_theme(t)
        self.workspace.apply_theme(t)
        self.problems_panel.apply_theme(t)
        self.status_bar.apply_theme(t)
        self.terminal.apply_theme(t)

    # -------------------------------------------------------------------------
    # Keyboard Shortcuts
    # -------------------------------------------------------------------------

    def _bind_shortcuts(self) -> None:
        bindings = [
            ("<Control-n>", lambda _e: self._run_shortcut(self.new_file)),
            ("<Control-N>", lambda _e: self._run_shortcut(self.new_file)),
            ("<Control-o>", lambda _e: self._run_shortcut(self.open_file)),
            ("<Control-O>", lambda _e: self._run_shortcut(self.open_file)),
            ("<Control-s>", lambda _e: self._run_shortcut(self.save_file)),
            ("<Control-S>", lambda _e: self._run_shortcut(self.save_file)),
            ("<Control-Shift-s>", lambda _e: self._run_shortcut(self.save_file_as)),
            ("<Control-Shift-S>", lambda _e: self._run_shortcut(self.save_file_as)),
            ("<Control-w>", lambda _e: self._run_shortcut(self.close_active_tab)),
            ("<Control-W>", lambda _e: self._run_shortcut(self.close_active_tab)),
            ("<Control-Tab>", lambda _e: self._run_shortcut(lambda: self.workspace.cycle_tab(1))),
            ("<Control-Shift-Tab>", lambda _e: self._run_shortcut(lambda: self.workspace.cycle_tab(-1))),
            ("<Control-b>", lambda _e: self._run_shortcut(self.toggle_project_explorer)),
            ("<Control-B>", lambda _e: self._run_shortcut(self.toggle_project_explorer)),
            ("<Control-r>", lambda _e: self._run_shortcut(self.run_program)),
            ("<Control-R>", lambda _e: self._run_shortcut(self.run_program)),
            ("<F5>", lambda _e: self._run_shortcut(self.run_program)),
            ("<Control-Shift-t>", lambda _e: self._run_shortcut(self.open_terminal)),
            ("<Control-Shift-T>", lambda _e: self._run_shortcut(self.open_terminal)),
            ("<Control-f>", lambda _e: self._run_shortcut(self.open_find)),
            ("<Control-F>", lambda _e: self._run_shortcut(self.open_find)),
            ("<Control-h>", lambda _e: self._run_shortcut(self.open_replace)),
            ("<Control-H>", lambda _e: self._run_shortcut(self.open_replace)),
            ("<Control-g>", lambda _e: self._run_shortcut(self.open_goto_line)),
            ("<Control-G>", lambda _e: self._run_shortcut(self.open_goto_line)),
            ("<Control-slash>", lambda _e: self._run_shortcut(self._action_toggle_comment)),
            ("<Control-KP_Divide>", lambda _e: self._run_shortcut(self._action_toggle_comment)),
            ("<Control-z>", lambda _e: self._run_shortcut(self._action_undo)),
            ("<Control-Z>", lambda _e: self._run_shortcut(self._action_undo)),
            ("<Control-y>", lambda _e: self._run_shortcut(self._action_redo)),
            ("<Control-Y>", lambda _e: self._run_shortcut(self._action_redo)),
            ("<Control-Shift-z>", lambda _e: self._run_shortcut(self._action_redo)),
            ("<Control-Shift-Z>", lambda _e: self._run_shortcut(self._action_redo)),
            ("<Control-a>", lambda _e: self._run_shortcut(self._action_select_all)),
            ("<Control-A>", lambda _e: self._run_shortcut(self._action_select_all)),
            ("<Control-c>", lambda _e: self._run_shortcut(self._action_copy)),
            ("<Control-C>", lambda _e: self._run_shortcut(self._action_copy)),
            ("<Control-v>", lambda _e: self._run_shortcut(self._action_paste)),
            ("<Control-V>", lambda _e: self._run_shortcut(self._action_paste)),
            ("<Control-x>", lambda _e: self._run_shortcut(self._action_cut)),
            ("<Control-X>", lambda _e: self._run_shortcut(self._action_cut)),
            ("<Control-equal>", lambda _e: self._run_shortcut(lambda: self.step_font_size(1))),
            ("<Control-plus>", lambda _e: self._run_shortcut(lambda: self.step_font_size(1))),
            ("<Control-minus>", lambda _e: self._run_shortcut(lambda: self.step_font_size(-1))),
            (
                "<Control-0>",
                lambda _e: self._run_shortcut(
                    lambda: self.set_appearance(
                        self.theme_name, self.font_family, DEFAULT_FONT_SIZE
                    )
                ),
            ),
        ]
        for sequence, callback in bindings:
            self.root.bind(sequence, callback)

    @staticmethod
    def _run_shortcut(func) -> str:
        func()
        return "break"

    # -------------------------------------------------------------------------
    # Active Editor Helpers & Edit Actions
    # -------------------------------------------------------------------------

    @property
    def current_tab(self) -> DocumentTab:
        assert self.workspace.active_tab is not None
        return self.workspace.active_tab

    @property
    def current_editor(self) -> CodeEditor:
        return self.current_tab.editor

    def _focused_input(self) -> tk.Entry | tk.Text | None:
        try:
            widget = self.root.focus_get()
        except (KeyError, tk.TclError):
            return None
        return widget if isinstance(widget, (tk.Entry, tk.Text)) else None

    def _action_undo(self) -> None:
        self.current_editor.undo()

    def _action_redo(self) -> None:
        self.current_editor.redo()

    def _action_cut(self) -> None:
        target = self._focused_input() or self.current_editor.text
        if isinstance(target, tk.Entry):
            if target.selection_present():
                target.event_generate("<<Cut>>")
        elif target.tag_ranges("sel"):
            target.event_generate("<<Cut>>")

    def _action_copy(self) -> None:
        target = self._focused_input() or self.current_editor.text
        if isinstance(target, tk.Entry):
            if target.selection_present():
                target.event_generate("<<Copy>>")
        elif target.tag_ranges("sel"):
            target.event_generate("<<Copy>>")

    def _action_paste(self) -> None:
        target = self._focused_input() or self.current_editor.text
        try:
            target.event_generate("<<Paste>>")
        except tk.TclError:
            pass

    def _action_select_all(self) -> None:
        target = self._focused_input()
        if isinstance(target, tk.Entry):
            target.select_range(0, "end")
            target.icursor("end")
        elif isinstance(target, tk.Text) and target is not self.current_editor.text:
            target.tag_add("sel", "1.0", "end-1c")
        else:
            self.current_editor.select_all()

    def _action_toggle_comment(self) -> None:
        self.current_editor.toggle_comment()

    def _action_trigger_autocomplete(self) -> None:
        self.current_editor.text.focus_set()
        self.current_editor.trigger_autocomplete(manual=True)

    def open_find(self) -> None:
        self.current_editor.find_bar.show(show_replace=False)

    def open_replace(self) -> None:
        self.current_editor.find_bar.show(show_replace=True)

    def open_goto_line(self) -> None:
        self.current_editor.goto_bar.show()

    # -------------------------------------------------------------------------
    # View & Panel Toggles
    # -------------------------------------------------------------------------

    def toggle_project_explorer(self) -> None:
        self._set_explorer_visible(not self.explorer_visible)

    def _set_explorer_visible(self, visible: bool) -> None:
        self.explorer_visible = visible
        self.explorer_var.set(visible)
        if visible:
            if self.explorer not in self.h_paned.panes():
                self.h_paned.add(self.explorer, before=self.v_paned, width=220)
        else:
            if self.explorer in self.h_paned.panes():
                self.h_paned.forget(self.explorer)

    def toggle_problems_panel(self) -> None:
        self._set_problems_visible(not self.problems_visible)

    def _set_problems_visible(self, visible: bool) -> None:
        self.problems_visible = visible
        self.problems_var.set(visible)
        if visible:
            if self.problems_panel not in self.v_paned.panes():
                self.v_paned.add(self.problems_panel, height=135)
        else:
            if self.problems_panel in self.v_paned.panes():
                self.v_paned.forget(self.problems_panel)

    def toggle_line_numbers(self) -> None:
        new_state = not self.workspace.line_numbers_visible
        self.line_numbers_var.set(new_state)
        self.workspace.set_line_numbers_visible(new_state)

    def toggle_word_wrap(self) -> None:
        new_state = not self.workspace.word_wrap_enabled
        self.word_wrap_var.set(new_state)
        self.workspace.set_word_wrap(new_state)

    def toggle_status_bar(self) -> None:
        visible = self.status_bar.toggle()
        self.status_bar_var.set(visible)

    # -------------------------------------------------------------------------
    # State Synchronization (Title & Status Bar)
    # -------------------------------------------------------------------------

    def _sync_ui_state(self) -> None:
        if self.workspace.active_tab is None:
            return
        tab = self.current_tab
        filename = tab.display_name
        dirty_suffix = " *" if tab.is_dirty else ""
        self.root.title(f"Nexion IDE — {filename}{dirty_suffix}")

        line, col = tab.editor.get_cursor_position()
        self.status_bar.update_info(
            filename=filename,
            is_dirty=tab.is_dirty,
            line=line,
            col=col,
            error_count=len(self.problems_panel.diagnostics),
            theme_name=self.theme_name,
            font_size=self.font_size,
        )

    # -------------------------------------------------------------------------
    # File, Tab & Project Management
    # -------------------------------------------------------------------------

    def _rebuild_recent_menu(self) -> None:
        self.recent_menu.delete(0, "end")
        recents = self.settings.recent_files
        if not recents:
            self.recent_menu.add_command(label="(No recent files)", state="disabled")
            return
        for path in recents:
            label = f"{os.path.basename(path)}  —  {path}"
            self.recent_menu.add_command(
                label=label,
                command=lambda p=path: self.open_file_path(p),
            )

    def _confirm_tab_discard(self, tab: DocumentTab) -> bool:
        if not tab.is_dirty:
            return True

        self.workspace.select_tab(tab)
        choice = messagebox.askyesnocancel(
            "Unsaved Changes",
            f"Do you want to save changes to {tab.display_name}?",
            parent=self.root,
        )
        if choice is None:
            return False
        if choice is True:
            return self.save_tab(tab)
        return True

    def new_file(self) -> None:
        self.workspace.create_tab(content="", file_path=None, select=True)
        self._sync_ui_state()

    def create_file_in_directory(self, directory: str) -> None:
        name = simpledialog.askstring(
            "New Nexion File",
            "Enter file name (e.g. main.nxn):",
            parent=self.root,
        )
        if not name:
            return
        clean_name = name.strip()
        if not clean_name:
            return
        if not os.path.splitext(clean_name)[1]:
            clean_name = f"{clean_name}.nxn"

        full_path = os.path.join(directory, clean_name)
        if os.path.exists(full_path):
            self.open_file_path(full_path)
            return

        try:
            with open(full_path, "w", encoding="utf-8") as handle:
                handle.write("")
        except OSError as exc:
            messagebox.showerror(
                "Create File Error",
                f"Could not create file:\n{full_path}\n\n{exc}",
                parent=self.root,
            )
            return

        self.explorer.refresh()
        self.open_file_path(full_path)

    def open_project_folder(self) -> None:
        chosen = filedialog.askdirectory(
            title="Open Project Folder",
            initialdir=self.explorer.root_dir,
            parent=self.root,
        )
        if chosen and os.path.isdir(chosen):
            self.explorer.load_directory(chosen)
            self.settings.project_dir = chosen
            self._set_explorer_visible(True)

    def open_file(self) -> None:
        tab = self.current_tab
        initial_dir = (
            os.path.dirname(tab.file_path)
            if tab.file_path
            else self.explorer.root_dir
        )
        path = filedialog.askopenfilename(
            title="Open Nexion File",
            initialdir=initial_dir,
            filetypes=self.FILE_TYPES,
            parent=self.root,
        )
        if path:
            self.open_file_path(path)

    def open_file_path(self, path: str) -> None:
        existing = self.workspace.find_tab_by_path(path)
        if existing is not None:
            self.workspace.select_tab(existing)
            return

        if not os.path.isfile(path):
            self.settings.remove_recent_file(path)
            self._rebuild_recent_menu()
            messagebox.showerror(
                "Open File Error",
                f"File no longer exists:\n{path}",
                parent=self.root,
            )
            return

        try:
            with open(path, "r", encoding="utf-8") as handle:
                content = handle.read()
        except (OSError, UnicodeDecodeError) as exc:
            messagebox.showerror(
                "Open File Error",
                f"Could not open file:\n{path}\n\n{exc}",
                parent=self.root,
            )
            return

        # Reuse initial untouched blank tab if it's the only tab
        if (
            len(self.workspace.tabs) == 1
            and self.current_tab.file_path is None
            and not self.current_tab.is_dirty
            and self.current_tab.editor.get_code() == ""
        ):
            tab = self.current_tab
            tab.file_path = path
            tab.editor.set_code(content)
            tab.editor.set_modified(False)
            tab.is_dirty = False
            self.workspace.refresh_tab_strip()
        else:
            self.workspace.create_tab(content=content, file_path=path, select=True)

        self.settings.add_recent_file(path)
        self._rebuild_recent_menu()
        self._sync_ui_state()

    def save_file(self) -> bool:
        return self.save_tab(self.current_tab)

    def save_tab(self, tab: DocumentTab) -> bool:
        if not tab.file_path:
            return self.save_tab_as(tab)
        return self._write_tab_to_path(tab, tab.file_path)

    def save_file_as(self) -> bool:
        return self.save_tab_as(self.current_tab)

    def save_tab_as(self, tab: DocumentTab) -> bool:
        initial_dir = (
            os.path.dirname(tab.file_path)
            if tab.file_path
            else self.explorer.root_dir
        )
        initial_file = (
            os.path.basename(tab.file_path)
            if tab.file_path
            else tab.display_name.lower()
        )
        path = filedialog.asksaveasfilename(
            title="Save Nexion File",
            initialdir=initial_dir,
            initialfile=initial_file,
            defaultextension=".nxn",
            filetypes=self.FILE_TYPES,
            parent=self.root,
        )
        if not path:
            return False

        if not os.path.splitext(path)[1]:
            path = f"{path}.nxn"

        return self._write_tab_to_path(tab, path)

    def _write_tab_to_path(self, tab: DocumentTab, path: str) -> bool:
        content = tab.editor.get_code()
        try:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(content)
        except OSError as exc:
            messagebox.showerror(
                "Save File Error",
                f"Could not save file:\n{path}\n\n{exc}",
                parent=self.root,
            )
            return False

        tab.file_path = path
        tab.editor.set_modified(False)
        tab.is_dirty = False
        self.workspace.refresh_tab_strip()
        self.settings.add_recent_file(path)
        self._rebuild_recent_menu()
        if self.explorer_visible:
            self.explorer.refresh()
        self._sync_ui_state()
        return True

    def close_active_tab(self) -> None:
        self.close_tab(self.current_tab)

    def close_tab(self, tab: DocumentTab) -> None:
        if not self._confirm_tab_discard(tab):
            return
        self.workspace.remove_tab(tab)
        self._sync_ui_state()

    def exit_ide(self) -> None:
        for tab in list(self.workspace.tabs):
            if not self._confirm_tab_discard(tab):
                return
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    # -------------------------------------------------------------------------
    # Diagnostics Navigation
    # -------------------------------------------------------------------------

    def _jump_to_diagnostic(self, diag: DiagnosticItem) -> None:
        target_tab: DocumentTab | None = None
        if diag.file_path:
            target_tab = self.workspace.find_tab_by_path(diag.file_path)
        if target_tab is None:
            target_tab = self.current_tab

        self.workspace.select_tab(target_tab)
        if diag.line is not None:
            target_tab.editor.set_error_line(diag.line)
            target_tab.editor.jump_to(diag.line, diag.col or 1)

    # -------------------------------------------------------------------------
    # Terminal & Program Execution
    # -------------------------------------------------------------------------

    def open_terminal(self) -> None:
        self.terminal.show()

    def clear_terminal(self) -> None:
        self.terminal.clear()

    def run_program(self) -> None:
        """Execute the active tab's Nexion source code using `run_nexion`."""
        if self._is_running:
            return

        self._is_running = True
        tab = self.current_tab
        tab.editor.clear_error_line()
        self.problems_panel.clear()

        source_code = tab.editor.get_code()
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()

        try:
            self.terminal.begin_run()
            self.root.update_idletasks()

            try:
                with (
                    contextlib.redirect_stdout(stdout_buffer),
                    contextlib.redirect_stderr(stderr_buffer),
                ):
                    run_nexion(source_code)
            except (Exception, SystemExit) as exc:
                stderr_val = stderr_buffer.getvalue()
                self.terminal.finish_error(
                    stdout_buffer.getvalue(),
                    stderr_val,
                    exc,
                )
                diagnostics = ErrorParser.from_exception(
                    exc=exc,
                    stderr_text=stderr_val,
                    file_path=tab.file_path,
                    display_file=tab.display_name,
                )
                self.problems_panel.set_diagnostics(diagnostics)
                self._set_problems_visible(True)

                first_diag = diagnostics[0] if diagnostics else None
                if first_diag and first_diag.line is not None:
                    tab.editor.set_error_line(first_diag.line)
            else:
                self.terminal.finish_success(
                    stdout_buffer.getvalue(),
                    stderr_buffer.getvalue(),
                )
        finally:
            self._is_running = False
            self._sync_ui_state()

    # -------------------------------------------------------------------------
    # Help Dialogs
    # -------------------------------------------------------------------------

    def _show_info_dialog(
        self, title: str, body_text: str, width: int, height: int
    ) -> None:
        if self._info_dialog is not None and self._info_dialog.winfo_exists():
            try:
                self._info_dialog.destroy()
            except tk.TclError:
                pass
        self._info_dialog = InfoDialog(
            self.root,
            title=title,
            body_text=body_text,
            theme=self.theme,
            ui_font=self.ui_font,
            code_font=self.code_font,
            width=width,
            height=height,
        )

    def show_about(self) -> None:
        self._show_info_dialog(
            title="About Nexion IDE",
            body_text=self.ABOUT_TEXT,
            width=400,
            height=240,
        )

    def show_language_info(self) -> None:
        self._show_info_dialog(
            title="Nexion Language Information",
            body_text=self.LANGUAGE_INFO_TEXT,
            width=540,
            height=460,
        )


def main() -> None:
    root = tk.Tk()
    NexionIDE(root)
    root.mainloop()


if __name__ == "__main__":
    main()
