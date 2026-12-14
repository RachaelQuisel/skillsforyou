"""Build repeatable, self-contained skill ZIPs using only the standard library."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "downloads"
EXCLUDED = {"__pycache__", "node_modules"}


def add_file(archive, name, data):
    info = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    info.compress_type = ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    archive.writestr(info, data)


DEPENDENCIES = {
    "automation-opportunity-scout": ["grill-me-workflow", "eval-creation"],
    "grill-me-workflow": ["eval-creation"],
    "setup-weekly-rewind": ["week-in-rewind"],
}


def members(skill):
    for name in [skill.name, *DEPENDENCIES.get(skill.name, [])]:
        folder = ROOT / name
        if not (folder / "SKILL.md").is_file():
            raise ValueError(f"Missing skill {name}")
        for path in sorted(folder.rglob("*")):
            if any(p.startswith(".") or p in EXCLUDED for p in path.relative_to(folder).parts):
                continue
            if path.is_symlink():
                raise ValueError(f"Unexpected link {path}")
            if path.is_file() and path.suffix != ".pyc":
                yield path.relative_to(ROOT).as_posix(), path.read_bytes()
        if not (folder / "LICENSE").exists():
            yield f"{name}/LICENSE", (ROOT / "LICENSE").read_bytes()


def main():
    OUT.mkdir(exist_ok=True)
    skills = sorted(p.parent for p in ROOT.glob("*/SKILL.md"))
    if not skills:
        raise SystemExit("No top-level skill folders found.")
    for skill in skills:
        target = OUT / f"{skill.name}.zip"
        with ZipFile(target, "w") as archive:
            for name, data in members(skill):
                add_file(archive, name, data)
        print(f"Built {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
