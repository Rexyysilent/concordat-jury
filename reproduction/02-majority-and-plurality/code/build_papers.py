"""Build and validate both PDFs; use only installed TeX files and Python's stdlib.

Run from any directory: python code/build_papers.py
No TeX packages are downloaded and no system/user TeX configuration is changed.
Missing format/font-map caches are created in a temporary directory and removed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

PAPERS = ("log_concave_voting", "collision_aware_voting")
DEFAULT_ROOT = Path(__file__).resolve().parents[1]


def command_output(command: list[str], env: dict[str, str]) -> str:
    result = subprocess.run(command, env=env, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, timeout=30, check=False)
    return result.stdout.strip() if result.returncode == 0 else ""


def locate_tex(name: str, env: dict[str, str], kind: str | None = None) -> Path | None:
    command = ["kpsewhich", "-progname=pdflatex", "-engine=pdftex"]
    if kind:
        command.append("-format=" + kind)
    command.append(name)
    value = command_output(command, env)
    if value:
        path = Path(value.splitlines()[0])
        if path.is_file():
            return path.resolve()
    return None


def prepend_search(env: dict[str, str], name: str, directory: Path) -> None:
    # An empty final element keeps kpathsea's normal default search path.
    env[name] = str(directory) + os.pathsep + env.get(name, "")


def run_logged(command: list[str], cwd: Path, env: dict[str, str], log: Path) -> None:
    with log.open("w", encoding="utf-8") as stream:
        result = subprocess.run(command, cwd=cwd, env=env, stdout=stream,
                                stderr=subprocess.STDOUT, timeout=180, check=False)
    if result.returncode:
        raise RuntimeError(f"{Path(command[0]).name} exited {result.returncode}; see {log}")


def configure_tex(env: dict[str, str], cache: Path, results: Path) -> dict[str, bool]:
    """Use an existing TeX installation, filling only absent generated caches."""
    for executable in ("pdflatex", "kpsewhich"):
        if shutil.which(executable, path=env.get("PATH")) is None:
            raise RuntimeError(f"Required executable '{executable}' was not found. "
                               "Install TeX Live with the manuscript's packages.")
    needs_format = locate_tex("pdflatex.fmt", env, "fmt") is None
    needs_map = locate_tex("pdftex.map", env, "map") is None
    status = {"temporary_format": False, "temporary_font_map": False}
    if not (needs_format or needs_map):
        return status

    # Some minimal distributions ship the trees but omit generated ls-R databases.
    # Search those installed trees directly, without the database-only '!!' prefix.
    roots: list[Path] = []
    for variable in ("TEXMFDIST", "TEXMFLOCAL"):
        value = command_output(["kpsewhich", "-var-value=" + variable], env)
        if value and Path(value).is_dir():
            roots.append(Path(value).resolve())
    roots.extend(path for path in (Path("/usr/share/texlive/texmf-dist"),
                                  Path("/usr/share/texmf")) if path.is_dir())
    roots = list(dict.fromkeys(roots))
    if roots:
        components = ([env["TEXMF"]] if env.get("TEXMF") else []) + [str(p) for p in roots]
        env["TEXMF"] = "{" + ",".join(components) + "}"

    # A source-tree search may reveal a working cache that the default database hid.
    if locate_tex("pdflatex.fmt", env, "fmt") is None:
        if shutil.which("pdftex", path=env.get("PATH")) is None:
            raise RuntimeError("pdflatex.fmt is missing, and pdftex is unavailable to build it.")
        if locate_tex("pdflatex.ini", env) is None:
            raise RuntimeError("The installed TeX trees do not contain pdflatex.ini. "
                               "Install the LaTeX base package; this helper does not download it.")
        prepend_search(env, "TEXFORMATS", cache)
        run_logged(["pdftex", "-ini", "-etex", "-interaction=nonstopmode",
                    "-halt-on-error", "-jobname=pdflatex", "-progname=pdflatex",
                    "pdflatex.ini"], cache, env, results / "tex_format_build.log")
        if not (cache / "pdflatex.fmt").is_file():
            raise RuntimeError("Format initialization completed without producing pdflatex.fmt.")
        status["temporary_format"] = True

    if locate_tex("pdftex.map", env, "map") is None:
        names = ("cm.map", "cmextra.map", "cyrillic.map", "euler.map",
                 "latxfont.map", "symbols.map", "lm.map")
        maps: dict[str, Path] = {}
        for name in names:
            path = locate_tex(name, env, "map")
            if path is None:
                for root in roots:
                    candidates = sorted((root / "fonts" / "map").glob("**/" + name))
                    if candidates:
                        path = candidates[0]
                        break
            if path is not None:
                maps[name] = path
        missing = {"cm.map", "symbols.map", "lm.map"}.difference(maps)
        if missing:
            raise RuntimeError("Missing installed font-map sources: " + ", ".join(sorted(missing))
                               + ". Install AMS fonts and Latin Modern.")
        chunks = ["% Temporary pdfTeX map assembled from installed AMS/Latin Modern maps.\n"]
        for name, path in maps.items():
            chunks.append(f"% Source: {name}\n")
            chunks.append(path.read_text(encoding="utf-8", errors="strict").rstrip() + "\n")
        (cache / "pdftex.map").write_text("".join(chunks), encoding="utf-8")
        prepend_search(env, "TEXFONTMAPS", cache)
        status["temporary_font_map"] = True
    return status


def check_log(log: Path) -> None:
    """Fail on unresolved references, unclosed rerun requests, or clipped text."""
    text = log.read_text(encoding="utf-8", errors="replace")
    patterns = {
        "overfull box": r"Overfull \\[hv]box\b",
        "undefined reference or citation": r"(?:Reference|Citation)[^\n]*undefined|"
                                           r"There were undefined (?:references|citations)",
        "references still require a rerun": r"Label\(s\) may have changed|"
                                           r"Rerun to get (?:cross-references|outlines) right",
        "missing glyph": r"Missing character:",
    }
    issues = [name for name, pattern in patterns.items() if re.search(pattern, text)]
    if issues:
        raise RuntimeError(f"{log.stem}: {', '.join(issues)}; see {log}")


def build_papers(root: Path = DEFAULT_ROOT) -> dict[str, object]:
    root = root.resolve()
    manuscripts, results = root / "manuscripts", root / "results"
    results.mkdir(parents=True, exist_ok=True)
    receipt: dict[str, object] = {"status": "building", "papers": []}
    (results / "pdf_build.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    sources: dict[str, bytes] = {}
    for name in PAPERS:
        source = manuscripts / (name + ".tex")
        if not source.is_file():
            raise RuntimeError(f"Missing manuscript: {source}")
        sources[name] = source.read_bytes()
    env = dict(os.environ)
    with tempfile.TemporaryDirectory(prefix="voting-papers-") as directory:
        temporary = Path(directory)
        cache = temporary / "tex-cache"
        cache.mkdir()
        receipt["tex_setup"] = configure_tex(env, cache, results)
        prepared: list[tuple[str, Path]] = []
        for name in PAPERS:
            output = temporary / name
            output.mkdir()
            snapshot = output / (name + ".tex")
            snapshot.write_bytes(sources[name])
            command = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                       "-file-line-error", "-no-shell-escape",
                       "-output-directory=" + str(output), str(snapshot)]
            for run in (1, 2):
                run_logged(command, manuscripts, env,
                           results / f"{name}_latex_{run}.log")
            final_log = results / f"{name}_latex.log"
            shutil.copy2(output / (name + ".log"), final_log)
            check_log(final_log)
            pdf = output / (name + ".pdf")
            if not pdf.is_file() or pdf.stat().st_size == 0:
                raise RuntimeError(f"No nonempty PDF was produced for {name}.")
            prepared.append((name, pdf))
            receipt["papers"].append({"name": name, "passes": 2,
                                      "references_resolved": True, "overfull_boxes": 0,
                                      "pdf_bytes": pdf.stat().st_size,
                                      "source_sha256": hashlib.sha256(sources[name]).hexdigest()})
            print(name + ": two LaTeX passes and log checks passed", flush=True)
        # Publish the new pair only after both documents pass all checks.
        for name, pdf in prepared:
            shutil.copy2(pdf, manuscripts / (name + ".pdf"))
    receipt["status"] = "passed"
    (results / "pdf_build.json").write_text(json.dumps(receipt, indent=2) + "\n",
                                            encoding="utf-8")
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT,
                        help="Package directory containing manuscripts/ and results/.")
    args = parser.parse_args()
    try:
        build_papers(args.root)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        try:
            receipt_path = args.root.resolve() / "results" / "pdf_build.json"
            receipt_path.write_text(json.dumps({"status": "failed", "error": str(error)}, indent=2) + "\n", encoding="utf-8")
        except OSError:
            pass
        print(f"PDF build failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
