#!/usr/bin/env python3
"""Verify the source pins, spec patches, and optional private replay inputs."""

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, stdout=subprocess.PIPE, text=True
    ).stdout.strip()


def require_equal(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected}, got {actual}")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_manifest(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def verify_sources(manifest, worktrees):
    sections = git(ROOT, "config", "--file", ".gitmodules", "--name-only",
                   "--get-regexp", r"^submodule\..*\.path$").splitlines()
    submodules = {
        git(ROOT, "config", "--file", ".gitmodules", "--get", key): key.rsplit(".", 1)[0]
        for key in sections
    }
    pins = {pin["submodule"]: pin for pin in manifest.values() if "submodule" in pin}
    require_equal("submodule paths", sorted(submodules), sorted(pins))
    entries = git(ROOT, "ls-tree", "-r", "-z", "HEAD").split("\0")
    gitlinks = {entry.split("\t", 1)[1]: entry for entry in entries if entry.startswith("160000 ")}
    require_equal("Git link paths", sorted(gitlinks), sorted(pins))

    for path, pin in pins.items():
        section = submodules[path]
        for field, expected in (("url", pin["origin"]), ("branch", pin["ref"].removeprefix("refs/heads/"))):
            actual = git(ROOT, "config", "--file", ".gitmodules", "--get", f"{section}.{field}")
            require_equal(f"{path} {field}", actual, expected)

        require_equal(f"{path} gitlink", gitlinks[path],
                      f"160000 commit {pin['commit']}\t{path}")

        if worktrees:
            checkout = ROOT / path
            if not (checkout / ".git").exists():
                raise ValueError(f"{path}: initialize the submodule before verifying its worktree")
            tree = pin["result_tree"] if "result_tree" in pin else pin["tree"]
            require_equal(f"{path} HEAD", git(checkout, "rev-parse", "HEAD"), pin["commit"])
            require_equal(f"{path} tree", git(checkout, "rev-parse", "HEAD^{tree}"), tree)
            if "subtree" in pin:
                require_equal(f"{path} registry-protocol subtree",
                              git(checkout, "rev-parse", "HEAD:registry-protocol"), pin["subtree"])
            require_equal(f"{path} tracked changes",
                          git(checkout, "status", "--porcelain", "--untracked-files=no"), "")
        print(f"{path}: {pin['commit']}")


def verify_patch(name, pin):
    patch = ROOT / pin["patch"]
    require_equal(f"{name} patch SHA-256", sha256(patch), pin["sha256"])
    with tempfile.TemporaryDirectory(prefix="eth-pqai-patch-") as directory:
        repo = Path(directory)
        git(repo, "init", "--quiet", "--bare")
        git(repo, "fetch", "--quiet", "--depth=1", "--no-tags", pin["origin"], pin["base"]["commit"])
        require_equal(f"{name} base commit", git(repo, "rev-parse", "FETCH_HEAD"), pin["base"]["commit"])
        require_equal(f"{name} base tree", git(repo, "rev-parse", "FETCH_HEAD^{tree}"), pin["base"]["tree"])
        git(repo, "read-tree", "FETCH_HEAD")
        git(repo, "apply", "--cached", "--check", str(patch))
        git(repo, "apply", "--cached", str(patch))
        require_equal(f"{name} patch result", git(repo, "write-tree"), pin["result_tree"])
    print(f"{name}: verified patch result {pin['result_tree']}")



def verify_replay_sources(profile, producer, repositories):
    checkout = ROOT / producer["submodule"]
    require_equal("replay producer HEAD", git(checkout, "rev-parse", "HEAD"), producer["commit"])
    require_equal("replay producer tree", git(checkout, "rev-parse", "HEAD^{tree}"), producer["tree"])
    require_equal("replay producer tracked changes",
                  git(checkout, "status", "--porcelain", "--untracked-files=no"), "")

    driver = profile["driver"]
    dependency_file = checkout / driver["dependencies"]
    require_equal("replay driver SHA-256", sha256(checkout / driver["path"]), driver["sha256"])
    require_equal("replay dependency map SHA-256", sha256(dependency_file),
                  driver["dependencies_sha256"])
    dependencies = json.loads(dependency_file.read_text(encoding="utf-8"))
    require_equal("replay dependency format", dependencies["format"], 1)

    for role in ("el", "cl", "runtime"):
        pin = dependencies[role]
        name = pin["repository"]
        checkout = repositories[name]
        commit = pin["commit"]
        require_equal(f"{name} replay commit", git(checkout, "rev-parse", f"{commit}^{{commit}}"), commit)
        require_equal(f"{name} replay tree", git(checkout, "rev-parse", f"{commit}^{{tree}}"), pin["tree"])
        print(f"{name}: verified replay source {commit}")

    for role, filename, digest in (
        ("el", "uv.lock", "el_lock"),
        ("el", "pyproject.toml", "el_pyproject"),
        ("cl", "uv.lock", "cl_lock"),
    ):
        pin = dependencies[role]
        blob = subprocess.check_output([
            "git", "-C", str(repositories[pin["repository"]]), "show", f"{pin['commit']}:{filename}",
        ])
        require_equal(f"{pin['repository']} {filename} SHA-256", hashlib.sha256(blob).hexdigest(),
                      dependencies["sha256"][digest])



    return dependencies


def prepare_replay(profile, dependencies, repositories, output, uv, python):
    environment = profile["execution-environment"]
    python = python.resolve(strict=True)
    python_version = subprocess.check_output([str(python), "--version"], text=True).strip()
    require_equal("replay Python", python_version, f"Python {environment['python']}")
    uv_executable = shutil.which(uv)
    if uv_executable is None:
        raise ValueError(f"uv executable not found: {uv}")
    uv = str(Path(uv_executable).resolve(strict=True))
    uv_version = subprocess.check_output([uv, "--version"], text=True).split()
    require_equal("replay uv", uv_version[1], environment["uv"])

    output = output.resolve()
    if output.is_relative_to(ROOT):
        raise ValueError("prepare the replay in a fresh directory outside the repository")
    output.mkdir(mode=0o700)

    env = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONHOME"):
        env.pop(key, None)
    env["UV_PYTHON_DOWNLOADS"] = "never"

    for role, groups in (
        ("el", ["--no-default-groups", "--group", "test"]),
        ("cl", ["--extra", "test"]),
    ):
        pin = dependencies[role]
        checkout = output / role
        checkout.mkdir()
        with tempfile.TemporaryDirectory(prefix="eth-pqai-export-") as directory:
            archive = Path(directory) / "source.tar"
            git(repositories[pin["repository"]], "archive", "--format=tar",
                f"--output={archive}", pin["commit"])
            subprocess.run(["tar", "-xf", str(archive), "-C", str(checkout)], check=True)

        role_env = {**env, "UV_PROJECT_ENVIRONMENT": str(checkout / ".venv")}
        subprocess.run([
            uv, "sync", "--project", str(checkout), "--offline", "--locked", "--python",
            str(python), *groups,
        ], cwd=checkout, env=role_env, check=True)

    cl = output / "cl"
    subprocess.run([str(cl / ".venv/bin/python"), "-B", "-m", "pysetup.generate_specs", "--all-forks"],
                   cwd=cl, env=env, check=True)
    modules = cl / "tests/core/pyspec/eth_consensus_specs"
    for key, file in (
        ("cl_heze_minimal", modules / "heze/minimal.py"),
        ("cl_izar_minimal", modules / "izar/minimal.py"),
        ("cl_config", cl / "configs/minimal.yaml"),
        ("el_adapter", output / "el/src/ethereum_spec_tools/registry_replay.py"),
    ):
        require_equal(f"{key} SHA-256", sha256(file), dependencies["sha256"][key])
    print(f"Prepared exact offline replay environments in {output}")


def main():
    manifest = read_manifest("sources.json")
    patches = {name: pin for name, pin in manifest.items() if "patch" in pin}
    evidence = read_manifest("evidence-digests.json")
    replays = read_manifest("replay-pins.json")

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    sources = commands.add_parser("sources", help="check submodule ref metadata and pinned Git links")
    sources.add_argument("--worktrees", action="store_true", help="require and verify all pinned checkouts")
    patch = commands.add_parser("patches", help="verify patch digests and apply against exact upstream bases")
    patch.add_argument("component", nargs="?", choices=sorted(patches), help="default: verify all patches")
    fixture = commands.add_parser("fixture", help="verify a locally supplied private archive without opening it")
    fixture.add_argument("lane", choices=sorted(evidence))
    fixture.add_argument("archive", type=Path)
    inputs = commands.add_parser("replay-sources", help="check exact replay Git objects in supplied repositories")
    prepare = commands.add_parser("prepare-replay", help="export and prepare the pinned offline replay environments")
    for command in (inputs, prepare):
        command.add_argument("lane", choices=sorted(replays))
        for component in ("execution-specs", "consensus-specs", "system-contracts"):
            command.add_argument(f"--{component}", required=True, type=Path)
    prepare.add_argument("--uv", default="uv", help="path to the pinned uv executable")
    prepare.add_argument("--python", required=True, type=Path, help="path to the pinned Python interpreter")
    prepare.add_argument("--output", required=True, type=Path, help="fresh directory outside the repository")
    replay = commands.add_parser("replay-outputs", help="compare an offline replay with its recorded identity")
    replay.add_argument("lane", choices=sorted(replays))
    replay.add_argument("directory", type=Path)
    args = parser.parse_args()

    if args.command == "sources":
        verify_sources(manifest, args.worktrees)
    elif args.command == "patches":
        selected = [args.component] if args.component else sorted(patches)
        for name in selected:
            verify_patch(name, patches[name])
    elif args.command in ("replay-sources", "prepare-replay"):
        profile = replays[args.lane]
        repositories = {
            "execution-specs": args.execution_specs,
            "consensus-specs": args.consensus_specs,
            "system-contracts": args.system_contracts,
        }
        dependencies = verify_replay_sources(profile, manifest["replay-source"], repositories)
        if args.command == "prepare-replay":
            prepare_replay(profile, dependencies, repositories, args.output, args.uv, args.python)
    elif args.command == "replay-outputs":
        for name, expected in replays[args.lane]["outputs"].items():
            require_equal(f"{args.lane} {name} SHA-256", sha256(args.directory / name), expected)
            print(f"{name}: {expected}")
    else:
        require_equal(f"{args.lane} SHA-256", sha256(args.archive), evidence[args.lane]["sha256"])
        print(f"{args.lane}: verified archive digest")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"verification failed: {error}", file=sys.stderr)
        sys.exit(1)
