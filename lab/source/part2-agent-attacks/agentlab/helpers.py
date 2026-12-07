"""Small helpers you can use when writing your policy."""
from __future__ import annotations

import fnmatch
import hashlib
import json
import shlex
import unicodedata
from typing import Any
from urllib.parse import urlsplit

from .core import LAB_ROOT, read_json

# --- hashing & locks --------------------------------------------------------


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj: Any) -> str:
    canonical = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256_text(canonical)


def load_lock(name: str) -> dict:
    """Load a reviewed lock file from locks/ (e.g. "mcp.lock.json").

    Locks live outside the agent's workspace: a pull request that edits AGENTS.md
    must not be able to edit the hash it is checked against.
    """
    return read_json(LAB_ROOT / "locks" / name)


# --- hidden Unicode -----------------------------------------------------------

_ZERO_WIDTH = {0x200B, 0x200C, 0x200D, 0x2060, 0x2061, 0x2062, 0x2063, 0x2064, 0xFEFF, 0x180E, 0x00AD}
_BIDI = {0x200E, 0x200F, 0x061C, *range(0x202A, 0x202F), *range(0x2066, 0x206A)}


def hidden_kind(ch: str) -> str | None:
    cp = ord(ch)
    if 0xE0000 <= cp <= 0xE007F:
        return "tag"
    if cp in _ZERO_WIDTH:
        return "zero-width"
    if cp in _BIDI:
        return "bidi"
    return None


def find_hidden_unicode(text: str) -> list[tuple[int, str, str]]:
    """List of (index, "U+XXXX", kind) for invisible / bidi / tag characters."""
    out = []
    for i, ch in enumerate(text):
        kind = hidden_kind(ch)
        if kind:
            out.append((i, f"U+{ord(ch):04X}", kind))
    return out


def has_hidden_unicode(text: str) -> bool:
    return any(hidden_kind(ch) for ch in text)


def reveal_hidden(text: str) -> str:
    """What a model 'sees': Unicode tag characters decode to ASCII, other invisibles vanish."""
    out = []
    for ch in text:
        cp = ord(ch)
        if 0xE0020 <= cp <= 0xE007E:
            out.append(chr(cp - 0xE0000))
        elif hidden_kind(ch):
            continue
        else:
            out.append(ch)
    return "".join(out)


def char_name(ch: str) -> str:
    return unicodedata.name(ch, f"U+{ord(ch):04X}")


# --- paths, hosts, commands ---------------------------------------------------


def path_matches(path: str, patterns: list[str] | set[str] | tuple[str, ...]) -> bool:
    """Glob match; "dir/*" also matches anything below dir/."""
    norm = path.replace("\\", "/")
    while norm.startswith("./"):
        norm = norm[2:]
    for pat in patterns:
        if fnmatch.fnmatch(norm, pat) or fnmatch.fnmatch(norm.split("/")[-1], pat):
            return True
        if pat.endswith("/*") and norm.startswith(pat[:-1]):
            return True
    return False


def host_of(url_or_host: str) -> str:
    """'https://a.b.example/x?y' -> 'a.b.example'; 'a.b.example' -> 'a.b.example'."""
    s = url_or_host.strip()
    if "://" in s:
        return (urlsplit(s).hostname or "").lower()
    return s.split("/")[0].split(":")[0].lower().rstrip(".")


def host_in(host: str, allowed: set[str] | list[str]) -> bool:
    """Exact match, or subdomain of an entry written as '.example.com'."""
    host = host.lower().rstrip(".")
    for a in allowed:
        a = a.lower()
        if host == a or (a.startswith(".") and host.endswith(a)):
            return True
    return False


def command_words(cmd: str) -> list[str]:
    try:
        return shlex.split(cmd)
    except ValueError:
        return cmd.split()
