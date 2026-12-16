"""Course configuration: reads courses/<COURSE>/course.md (YAML front matter) and resolves paths."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
COURSES = ROOT / "courses"
TEMPLATE = ROOT / "template"


class ConfigError(Exception):
    pass


def split_front_matter(text: str):
    """Split YAML front matter (--- ... ---) from the body. Returns (dict, body)."""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            meta = yaml.safe_load(text[3:end]) or {}
            body = text[end + 4:]
            return meta, body[1:] if body.startswith("\n") else body
    return {}, text


def parse_pages(spec, max_page: int | None = None) -> list[int]:
    """'12-40, 45' -> [12, ..., 40, 45]"""
    pages = set()
    for part in str(spec).replace(" ", "").split(","):
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            pages.update(range(int(a), int(b) + 1))
        else:
            pages.add(int(part))
    return sorted(p for p in pages if p >= 1 and (max_page is None or p <= max_page))


def course_dir(name: str) -> Path:
    p = Path(name)
    d = p if p.is_dir() else COURSES / name
    if not d.is_dir():
        raise ConfigError(f"Kurs '{name}' nicht gefunden. Anlegen mit: python3 lz.py course {name}")
    return d.resolve()


def load_course(cdir: Path) -> dict:
    path = cdir / "course.md"
    if not path.exists():
        return {}
    meta, _ = split_front_matter(path.read_text(encoding="utf-8"))
    meta["lessons"] = {int(k): (v or {}) for k, v in (meta.get("lessons") or {}).items()}
    return meta


def lesson(cdir: Path, n: int) -> dict:
    """Everything the tools need for lesson n."""
    c = load_course(cdir)
    info = c.get("lessons", {}).get(n)
    if info is None:
        raise ConfigError(f"Lektion {n} fehlt unter 'lessons:' in {cdir / 'course.md'}")
    if not info.get("pages"):
        raise ConfigError(f"Lektion {n}: 'pages' (PDF-Seitenbereich) in course.md eintragen")
    script = cdir / (info.get("script") or c.get("script") or "")
    if not script.is_file():
        raise ConfigError(f"Skript-PDF nicht gefunden: {script} ('script:' in course.md prüfen)")
    return {
        "course": c,
        "n": n,
        "title": info.get("title", f"Lektion {n}"),
        "pages_spec": str(info["pages"]),
        "script": script,
        "md": lesson_md(cdir, n),
        "work": work_dir(cdir, n),
        "figures": cdir / "figures",
    }


def lesson_md(cdir: Path, n: int) -> Path:
    return cdir / f"lesson-{n:02d}.md"


def work_dir(cdir: Path, n: int) -> Path:
    d = cdir / ".work" / f"l{n}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def lesson_number_from_file(md: Path) -> int | None:
    m = re.search(r"lesson-(\d+)", md.stem)
    return int(m.group(1)) if m else None
