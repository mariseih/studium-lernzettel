"""Kurskonfiguration: liest kurse/<KURS>/KURS.md (YAML-Frontmatter) und stellt Pfade bereit."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
KURSE = ROOT / "kurse"
TEMPLATE = ROOT / "template"


class Fehler(Exception):
    pass


def split_frontmatter(text: str):
    """Trennt YAML-Frontmatter (--- … ---) vom Rest. Gibt (dict, rest) zurück."""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            meta = yaml.safe_load(text[3:end]) or {}
            rest = text[end + 4:]
            return meta, rest[1:] if rest.startswith("\n") else rest
    return {}, text


def parse_seiten(spec, max_seite: int | None = None) -> list[int]:
    """'12-40, 45' → [12, …, 40, 45]"""
    seiten = set()
    for teil in str(spec).replace(" ", "").split(","):
        if not teil:
            continue
        if "-" in teil:
            a, b = teil.split("-", 1)
            seiten.update(range(int(a), int(b) + 1))
        else:
            seiten.add(int(teil))
    return sorted(s for s in seiten if s >= 1 and (max_seite is None or s <= max_seite))


def kurs_dir(name: str) -> Path:
    p = Path(name)
    d = p if p.is_dir() else KURSE / name
    if not d.is_dir():
        raise Fehler(f"Kurs '{name}' nicht gefunden. Anlegen mit: python3 lz.py kurs {name}")
    return d.resolve()


def lade_kurs(kdir: Path) -> dict:
    datei = kdir / "KURS.md"
    if not datei.exists():
        return {}
    meta, _ = split_frontmatter(datei.read_text(encoding="utf-8"))
    lek = {}
    for k, v in (meta.get("lektionen") or {}).items():
        lek[int(k)] = v or {}
    meta["lektionen"] = lek
    return meta


def lektion(kdir: Path, n: int) -> dict:
    """Alles, was die Tools zu Lektion n brauchen."""
    k = lade_kurs(kdir)
    info = k.get("lektionen", {}).get(n)
    if info is None:
        raise Fehler(f"Lektion {n} fehlt in {kdir / 'KURS.md'} unter 'lektionen:'")
    if not info.get("seiten"):
        raise Fehler(f"Lektion {n}: 'seiten' (PDF-Seitenbereich) in KURS.md eintragen")
    skript = kdir / (info.get("skript") or k.get("skript") or "")
    if not skript.is_file():
        raise Fehler(f"Skript nicht gefunden: {skript}  ('skript:' in KURS.md prüfen)")
    return {
        "kurs": k,
        "n": n,
        "titel": info.get("titel", f"Lektion {n}"),
        "seiten_spec": str(info["seiten"]),
        "skript": skript,
        "md": lektion_md(kdir, n),
        "arbeit": arbeit_dir(kdir, n),
        "bilder": kdir / "bilder",
    }


def lektion_md(kdir: Path, n: int) -> Path:
    return kdir / f"lektion-{n:02d}.md"


def arbeit_dir(kdir: Path, n: int) -> Path:
    d = kdir / ".arbeit" / f"l{n}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def lektion_nr_aus_datei(md: Path) -> int | None:
    m = re.search(r"lektion-(\d+)", md.stem)
    return int(m.group(1)) if m else None
