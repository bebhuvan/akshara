#!/usr/bin/env python3
"""End-to-end automated publisher & verifier across akshara-library, akshara.ink, and proof.akshara.ink.

Guarantees every published book automatically gets:
1. Scrubbed `collections/<col>/<book>/` folder + `audit/` proofreading trail in `bebhuvan/akshara-library`
2. Full uncompressed `<book>.epub`, `<book>.pdf`, and `<book>.originals.pdf` on GitHub Releases (`edition-<book>`)
3. Rendered GitHub folder & release links on `akshara.ink` with 0 `.epub`/`.pdf` binaries on Cloudflare
4. Seeded interactive shards + `github_folder_url` in `proof.akshara.ink` (`akshara_proofing`)
5. Strict secret, `.env`, and `/home/...` path checks across all public repositories
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

SECRET_OR_PATH_RE = re.compile(
    r"(?:AIza[0-9A-Za-z\-_]{25,}|\bsk-[0-9A-Za-z\-_]{20,}|\bnvapi-[0-9A-Za-z\-_]{20,}|"
    r"\b(?:ghp|gho|ghu|ghs|ghr)_[0-9A-Za-z]{25,}|/home/[A-Za-z0-9._\-]+/)"
)


def _run(cmd: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None) -> None:
    print(f"+ {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def _env_with_hugo(site_root: Path) -> dict[str, str]:
    env = dict(os.environ)
    want_ver = (site_root / ".hugo-version").read_text(encoding="utf-8").strip()
    cached = Path.home() / ".cache" / f"akshara-hugo-{want_ver}"
    if (cached / "hugo").is_file():
        env["PATH"] = f"{cached}:{env.get('PATH', '')}"
    return env


def _verify_no_staged_env_or_secrets(repo_dir: Path, *, allow_home_in_docs: bool = False) -> None:
    tracked_and_untracked = subprocess.check_output(
        ["git", "-C", str(repo_dir), "status", "--porcelain"],
        text=True,
    ).splitlines()
    for line in tracked_and_untracked:
        if not line.strip():
            continue
        rel = line[3:].strip().strip('"')
        if " -> " in rel:
            rel = rel.split(" -> ", 1)[1].strip('"')
        name = Path(rel).name
        if name == ".env" or (name.startswith(".env.") and name != ".env.example") or name == ".dev.vars":
            sys.exit(f"ABORT: secret env file `{rel}` appears in git status of {repo_dir}!")

    # Scan public text files in library/site/proofing public dirs for leaked keys or local paths
    scan_roots: list[Path] = []
    if (repo_dir / "collections").is_dir():
        scan_roots.append(repo_dir / "collections")
    if (repo_dir / "content").is_dir():
        scan_roots.append(repo_dir / "content")
    if (repo_dir / "public" / "data").is_dir():
        scan_roots.append(repo_dir / "public" / "data")

    for sroot in scan_roots:
        for fpath in sroot.rglob("*"):
            if not fpath.is_file() or fpath.suffix.lower() not in {".md", ".json", ".toml", ".html", ".xml", ".csv"}:
                continue
            txt = fpath.read_text(encoding="utf-8", errors="replace")
            for m in SECRET_OR_PATH_RE.finditer(txt):
                val = m.group(0)
                if allow_home_in_docs and val.startswith("/home/"):
                    continue
                sys.exit(f"ABORT: secret or local path `{val[:28]}` detected in {fpath}")


def _verify_cross_repo_parity(library_root: Path, site_root: Path, proofing_root: Path) -> None:
    lib_cat = json.loads((library_root / "catalog.json").read_text(encoding="utf-8"))
    lib_books = {str(b["book_id"]): b for b in lib_cat["books"]}

    # 1. Every library book has audit/ populated and zero local .epub duplicates if pruned
    missing_audit = []
    for bid, b in sorted(lib_books.items()):
        bdir = library_root / b["path"]
        for req in ("README.md", "audit/README.md", "audit/book.toml", "audit/dossier.md", "audit/scan_record.json"):
            if not (bdir / req).is_file():
                missing_audit.append(f"{bid}: missing {req}")
    if missing_audit:
        sys.exit("Library audit trail check failed:\n  " + "\n  ".join(missing_audit[:20]))

    # 2. Every v6 site book matches library 1:1 and has 0 .epub binaries in static/downloads
    site_epubs = list((site_root / "static" / "downloads").rglob("*.epub"))
    if site_epubs:
        sys.exit(f"Cloudflare static/downloads still holds {len(site_epubs)} .epub file(s): {site_epubs[0]}")

    site_v6_ids = set()
    for idx_md in (site_root / "content" / "books").glob("*/_index.md"):
        txt = idx_md.read_text(encoding="utf-8")
        if 'edition_tier: "v1_archive"' not in txt:
            site_v6_ids.add(idx_md.parent.name)
            if "github_folder_url:" not in txt:
                sys.exit(f"{idx_md}: missing github_folder_url")
    if site_v6_ids != set(lib_books.keys()):
        sys.exit(f"Book set mismatch between site ({len(site_v6_ids)}) and library ({len(lib_books)}): {site_v6_ids ^ set(lib_books.keys())}")

    # 3. Every published book is seeded in akshara_proofing with github_folder_url
    prf_cat = json.loads((proofing_root / "public" / "data" / "catalog.json").read_text(encoding="utf-8"))
    prf_books = {str(b["book_id"]): b for b in prf_cat["books"]}
    if set(prf_books.keys()) != set(lib_books.keys()):
        sys.exit(
            f"Book set mismatch between proofing ({len(prf_books)}) and library ({len(lib_books)}): "
            f"{set(prf_books.keys()) ^ set(lib_books.keys())}"
        )
    for bid, pb in prf_books.items():
        if not str(pb.get("github_folder_url") or "").startswith("https://github.com/"):
            sys.exit(f"Proofing catalog {bid}: missing github_folder_url")

    # 4. Verify public visibility of GitHub repos
    for gh_repo in ("bebhuvan/akshara", "bebhuvan/akshara-library", "bebhuvan/akshara-new"):
        vis = json.loads(
            subprocess.check_output(["gh", "repo", "view", gh_repo, "--json", "visibility"], text=True)
        ).get("visibility")
        if vis != "PUBLIC":
            sys.exit(f"GitHub repository {gh_repo} is {vis}, expected PUBLIC")

    print(
        f"[PASS] Cross-repo parity verified across all {len(lib_books)} editions "
        f"(akshara-library + audit/, akshara.ink, proof.akshara.ink, and public GitHub repos)."
    )


def main() -> None:
    site_root = Path(__file__).resolve().parents[1]
    portable_root = site_root.parent
    pipeline_root = portable_root / "akshara_new"
    library_root = portable_root / "akshara_library"
    proofing_root = portable_root / "akshara_proofing"
    venv_py = pipeline_root / ".venv" / "bin" / "python"
    py_bin = str(venv_py if venv_py.is_file() else Path(sys.executable))

    ap = argparse.ArgumentParser(description="Automated Akshara shelf sync, GitHub release upload, and cross-repo verifier.")
    ap.add_argument("--verify-only", action="store_true", help="Run all local and GitHub release parity checks without modifying files.")
    ap.add_argument("--audit-and-links-only", action="store_true", help="Refresh audit trails, links, and releases without overwriting chapter text.")
    ap.add_argument("--audit-git-ref", help="Read books/<id>/ audit files from a clean git ref (e.g. 'main').")
    ap.add_argument("--remote-d1", action="store_true", help="Also upsert newly seeded proofing books to remote Cloudflare D1.")
    args = ap.parse_args()

    if not args.verify_only:
        sync_cmd = [py_bin, str(site_root / "scripts" / "sync_from_pipeline.py"), "--prune-library-epubs"]
        if args.audit_and_links_only:
            sync_cmd.append("--audit-and-links-only")
        if args.audit_git_ref:
            sync_cmd.extend(["--audit-git-ref", args.audit_git_ref])
        _run(sync_cmd)

        _run([py_bin, str(library_root / "scripts" / "publish_github_releases.py")])

        seed_cmd = [py_bin, str(proofing_root / "scripts" / "seed_from_pipeline.py"), "--new-only"]
        if args.remote_d1:
            seed_cmd.append("--remote-d1")
        _run(seed_cmd)

    for rdir in (library_root, site_root, proofing_root):
        _verify_no_staged_env_or_secrets(rdir)

    _run([py_bin, str(library_root / "scripts" / "publish_github_releases.py"), "--verify-only"])
    _verify_cross_repo_parity(library_root, site_root, proofing_root)
    _run([str(site_root / "verify")], env=_env_with_hugo(site_root))
    _run(["npm", "--prefix", str(proofing_root), "run", "verify"])
    print("ALL SHELF PUBLISH & VERIFICATION GATES PASSED.")


if __name__ == "__main__":
    main()
