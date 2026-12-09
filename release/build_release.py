"""Build the offline scorecard kit and a static website from the same sources."""
import argparse
from hashlib import sha256
import json
import re
from pathlib import Path
import shutil
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from prepare_collection import CASES, refresh_or_verify

ROOT = Path(__file__).resolve().parents[1]
KIT = "Forensic_Scorecard_Kit.zip"
TEACHING_KIT = "Forensic_Scorecard_Teaching_Kit.zip"
TEACHING_CHECKSUM = "Forensic_Teaching_Kit_SHA256.txt"
FILES = ("LICENSE", "README.md", "START_HERE.md", "CHANGELOG.md", "RELEASE_NOTES.md", "requirements.txt", "PUBLIC_DISCLOSURE_POLICY.md")
FOLDERS = ("src", "examples", "site", "docs", "tests", "validation", "release")
DOWNLOAD_LINK = (
    f'<a class="button primary" data-kit href="downloads/{TEACHING_KIT}" download>Complete teaching kit</a>'
    f'<a href="downloads/{TEACHING_CHECKSUM}">Teaching kit checksum (SHA-256)</a>'
)
OFFLINE_LINK = '<a class="button primary" href="../docs/RUN_PROCEDURES.md">Open the Python run guide</a><a href="../KIT_SHA256SUMS.txt">Checksums for the extracted files</a>'

# On GitHub the two reading guides link project names to live exhibits. The
# v1.0.0 offline edition keeps those labels as plain text and its existing source links.
LIVE_PROJECT_LINK = re.compile(
    rb"\[([^\]\n]+)\]\(https://andrew-goad\.github\.io/"
    rb"(?:merchant-sales-based-financing-strategy-simulator|credit_decisioning_strategy|"
    rb"metro2-remediation-sandbox|survival-strategy-framework)/[^)\s]*\)"
)

# The inline comments bound the repository-only link and its preceding separator.
REPO_HISTORY = re.compile(
    rb"<!-- repo-history:start -->[^\[\]|\r\n]*"
    rb"\[[^\[\]|\r\n]+\]\(AI_COLLABORATION\.md\)[ \t]*<!-- repo-history:end -->"
)

def offline_readme(data):
    region = REPO_HISTORY.search(data)
    if not region or data.count(b"<!-- repo-history:") != 2:
        raise ValueError("Expected one marked collaboration history link in README.md")
    offline = data[:region.start()] + data[region.end():]
    if b"ai_collaboration.md" in offline.lower():
        raise ValueError("Offline README.md still references the repository-only collaboration history")
    return offline.replace(" · [All six portfolios](https://andrew-goad.github.io/)".encode("utf-8"), b"")

def digest(data):
    return sha256(data).hexdigest()

def manifest(entries):
    return "".join(f"{digest(entries[k])}  {k}\n" for k in sorted(entries)).encode("utf-8")

def collect(source):
    entries = {}
    paths = [source / name for name in FILES]
    for folder in FOLDERS:
        directory = source / folder
        if not directory.is_dir():
            raise ValueError(f"Missing release folder: {folder}")
        paths.extend(p for p in directory.rglob("*") if p.is_file())
    for path in paths:
        name = path.relative_to(source)
        if any(part.startswith(".") or part == "__pycache__" for part in name.parts) or path.suffix == ".pyc":
            continue
        if path.is_symlink() or name.parts[:2] == ("site", "downloads"):
            raise ValueError(f"Unexpected source member: {name}")
        # Mutable release publication text contains the enclosing ZIP identity.
        # It must stay outside future archive inputs to avoid checksum self-reference.
        # Existing released archives are frozen and are not rebuilt by this correction.
        if name.as_posix() == "release/v1.0.0-public-page.md":
            continue
        # Keep the historical graphic in Git. The operator kit ships measured outputs.
        if name.as_posix() == "docs/executive_dashboard_preview.png":
            continue
        data = path.read_bytes()
        if name.as_posix() in ("README.md", "docs/PORTFOLIO_COVERAGE.md"):
            data = LIVE_PROJECT_LINK.sub(rb"\1", data)
        if name.as_posix() == "README.md":
            data = offline_readme(data)
        if name.as_posix() == "site/index.html":
            if data.count(DOWNLOAD_LINK.encode()) != 1:
                raise ValueError("Expected exactly one website kit link to adapt for the offline kit")
            data = data.replace(DOWNLOAD_LINK.encode(), OFFLINE_LINK.encode())
        entries[name.as_posix()] = data
    if len({name.casefold() for name in entries}) != len(entries):
        raise ValueError("Case-ambiguous filenames in the kit")
    return entries

def link_hosted_studies(source, website):
    script = "portfolio-links.js"
    shutil.copyfile(source / "release" / script, website / script)
    home = website / "index.html"
    pages = [home, *(website / "collection" / slug / "evidence.html" for slug, _ in CASES)]
    for page in pages:
        html = page.read_text(encoding="utf-8")
        owner_home = '<a class="portfolio-home" href="https://andrew-goad.github.io/">Andrew R. Goad</a>'
        project_home = ('<a class="portfolio-title" href="index.html">Forensic Data Integrity</a>' if page == home else
                        '<a class="portfolio-title" href="../../index.html">Forensic Data Integrity</a>')
        if html.count(owner_home) != 1 or html.count(project_home) != 1:
            raise ValueError(f"Expected one shared author and local project link in {page.relative_to(website)}")
        if page == home:
            # Adapt the share card only in the hosted copy, after the kit is sealed.
            preview = {
                "title": "Forensic Data Integrity | Test whether your data supports the decision",
                "description": (
                    "Profile fields, check declared rules, and trace suspect results to the records and definitions behind them. "
                    "Inspect anomalies in your browser, then reproduce the checks with the Python kit."
                ),
            }
            for field, value in preview.items():
                social_tags = (f'<meta property="og:{field}" content="{value}">\n'
                               f'<meta name="twitter:{field}" content="{value}">')
                html, count = re.subn(rf'<meta property="og:{field}" content="[^"]*">', social_tags, html)
                if count != 1:
                    raise ValueError(f"Expected one og:{field} tag in the landing page")
            if html.count("</footer>") != 1:
                raise ValueError("Expected one footer on the hosted landing page")
            history = '<a href="https://github.com/andrew-goad/forensic-data-integrity/blob/main/AI_COLLABORATION.md">Selected AI collaboration excerpts</a>'
            portfolio = '<a href="https://andrew-goad.github.io/">All six portfolios</a>'
            html = html.replace("</footer>", portfolio + history + "</footer>")
            shutil.copyfile(source / "release" / "workbench.css", website / "workbench.css")
            shell_style = '<link rel="stylesheet" href="portfolio-shell.css">'
            if html.count(shell_style) != 1:
                raise ValueError("Expected the shared stylesheet once on the landing page")
            html = html.replace(shell_style, '<link rel="stylesheet" href="workbench.css">\n' + shell_style)
        if html.count("</head>") != 1:
            raise ValueError(f"Expected one document head in {page.name}")
        if page.parent.name != "flights":
            src = script if page == home else "../../" + script
            html = html.replace("</head>", f'<script src="{src}" defer></script></head>')
        page.write_text(html, encoding="utf-8")

def build(source, output):
    if output == source or any(output.is_relative_to(source / folder) for folder in (*FOLDERS, 'release', '.git', '.github')):
        raise ValueError('Choose an output folder outside the release inputs')
    if output.exists():
        raise ValueError(f"Choose a new output folder: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    refresh_or_verify(source / "site")
    entries = collect(source)
    entries["KIT_SHA256SUMS.txt"] = manifest(entries)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "stage"
        downloads = stage / "downloads"
        downloads.mkdir(parents=True)
        with ZipFile(downloads / KIT, "w") as archive:
            for name, data in sorted(entries.items()):
                info = ZipInfo(name, (2000, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        (downloads / "SHA256SUMS.txt").write_bytes(manifest({KIT: (downloads / KIT).read_bytes()}))
        website = stage / "pages"
        shutil.copytree(source / "site", website)
        link_hosted_studies(source, website)
        # Keep existing Pages bookmarks while giving the current edition its own download name and digest.
        hosted_downloads = website / "downloads"
        shutil.copytree(downloads, hosted_downloads)
        shutil.copyfile(downloads / KIT, hosted_downloads / TEACHING_KIT)
        (hosted_downloads / TEACHING_CHECKSUM).write_bytes(manifest({TEACHING_KIT: (downloads / KIT).read_bytes()}))
        result = verify(stage, entries)
        stage.rename(output)
    return result

def verify(output, entries):
    downloads = output / "downloads"
    path = downloads / KIT
    with ZipFile(path) as archive:
        names = archive.namelist()
        if archive.testzip() or sorted(names) != sorted(entries):
            raise ValueError("The ZIP contents differ from the source inventory")
        for name, expected in entries.items():
            if archive.read(name) != expected:
                raise ValueError(f"ZIP bytes differ for {name}")
    kit = path.read_bytes()
    if (downloads / "SHA256SUMS.txt").read_bytes() != manifest({KIT: kit}):
        raise ValueError("Incorrect release checksum")
    for p in downloads.iterdir():
        if (output / "pages" / "downloads" / p.name).read_bytes() != p.read_bytes():
            raise ValueError(f"Website download differs: {p.name}")
    hosted = output / "pages" / "downloads"
    if (hosted / TEACHING_KIT).read_bytes() != kit or (hosted / TEACHING_CHECKSUM).read_bytes() != manifest({TEACHING_KIT: kit}):
        raise ValueError("The teaching download or its named checksum differs from the built kit")
    return {"operator_kit": KIT, "sha256": digest(kit), "members": len(entries),
            "pages_files": sum(1 for p in (output / "pages").rglob("*") if p.is_file())}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New folder for downloads/ and pages/")
    args = parser.parse_args()
    try:
        print(json.dumps(build(ROOT, args.output.resolve()), indent=2))
    except (OSError, ValueError) as err:
        parser.exit(2, f"Release build failed: {err}\n")
