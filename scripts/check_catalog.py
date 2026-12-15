"""Validate canonical sources and downloaded contents without modifying them."""
import hashlib
import json
import re
from urllib.parse import unquote
from zipfile import ZipFile

from package_skills import ROOT, members


def require(condition, message):
    if not condition:
        raise SystemExit(message)


registry = json.loads((ROOT / "release-registry.json").read_text())["skills"]
paths = {s["path"] for s in registry}
actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("SKILL.md")}
require(len(paths) == len(registry) and paths == actual, f"Registry mismatch {paths ^ actual}")
index = (ROOT / "README.md").read_text()
names, bodies = set(), set()
private = re.compile(
    r"/Users/[\w.-]+/|\b(?:app|tbl|rec|fld|viw)[A-Za-z0-9]{14}\b|"
    r"\b(?:gh[pousr]_|sk-|xox[bap]-)[\w-]{20,}|BEGIN [A-Z ]*PRIVATE KEY|"
    r"hooks\.slack\.com/services/\w+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b"
)
for entry in registry:
    path = ROOT / entry["path"]
    folder = path.parent
    name = folder.name
    text = path.read_text()
    header, body = text.split("---", 2)[1:]
    match = re.search(r"(?m)^name:\s*['\"]?([\w-]+)", header)
    require(match and match[1] == name and name not in names, f"Invalid name {name}")
    names.add(name)
    digest = hashlib.sha256(" ".join(body.split()).encode()).digest()
    require(digest not in bodies, f"Repeated instructions in {name}")
    bodies.add(digest)
    require(entry["source"] == entry["path"] and (ROOT / entry["guide"]).is_file(),
            f"Missing canonical source or guide for {name}")
    require(sum(index.count(f"]({name}/{doc}.md)") for doc in ("README", "SKILL")) == 1 and f"/downloads/{name}.zip)" in index,
            f"Index mismatch for {name}")
    expected = dict(members(folder))
    with ZipFile(ROOT / "downloads" / (name + ".zip")) as archive:
        require(sorted(archive.namelist()) == sorted(expected), f"Wrong ZIP files for {name}")
        for member, data in expected.items():
            require(archive.read(member) == data, f"Stale {member} in {name}")
            if not member.startswith(name + "/") or b"\0" in data:
                continue
            content = data.decode()
            matches = private.findall(content)
            require(all(re.fullmatch(r"(?:app|tbl|rec|fld|viw)X{12,14}\d{0,2}", value)
                        or value.endswith("@example.org") for value in matches), f"Review possible private data in {member}")
            if not member.endswith(".md"):
                continue
            for link in re.findall(r"\]\(([^ )]+)", content):
                if ":" in link:
                    continue
                file, _, fragment = unquote(link).partition("#")
                target = (ROOT / member).parent / file if file else ROOT / member
                target = target.resolve()
                require(target.is_relative_to(ROOT) and target.exists(),
                        f"Missing link in {member} to {link}")
                if fragment and target.suffix == ".md":
                    headings = re.findall(r"^#+ +(.+)$", target.read_text(), re.M)
                    anchors = {re.sub(r"[^\w -]", "", h.lower()).strip().replace(" ", "-")
                               for h in headings}
                    require(fragment in anchors, f"Missing heading in {member} to {link}")
                local = target.relative_to(ROOT).as_posix()
                require(local in expected or any(k.startswith(local + "/") for k in expected),
                        f"Link outside ZIP in {member} to {link}")
            if member.endswith("/SKILL.md"):
                for ref in re.findall(r"(scripts/[\w./-]+\.py)\b", content) + re.findall(r"`((?:scripts|references|assets|templates)/[\w./-]+\.\w+)`", content):
                    if ref == "scripts/run_applicant_airtable_sync.py" and name == "applicant-csv-to-airtable-sync":
                        continue  # Supplied by the user's project, as documented.
                    require(f"{name}/{ref}" in expected, f"Missing {ref} in {name}")
require({p.stem for p in (ROOT / "downloads").glob("*.zip")} == names, "Unexpected downloads")
print(f"Verified {len(names)} folders and ZIPs")
