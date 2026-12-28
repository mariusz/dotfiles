"""Personal Codex UserPromptSubmit and Stop hooks for macOS."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

HOME = Path.home()
WORK = HOME / "work"
STATE = HOME / "Library/Caches/codex-unit-checks"
NODE = HOME / ".local/bin/node"
SUITES = {
    "mariusz-ciesla": ["."],
    "tweezer": ["."],
    "cmnt": ["apps/dashboard", "packages/shared", "packages/react"],
    "middleman": ["apps/ui"],
}
IGNORE = {".git", ".bare", "node_modules", "dist", "build", "coverage", ".astro",
          ".turbo", ".next", ".cache", ".wrangler", "test-results", "playwright-report"}
EXT = {".js", ".jsx", ".ts", ".tsx", ".mts", ".cts", ".mjs", ".cjs", ".astro",
       ".css", ".scss", ".html", ".json", ".yaml", ".yml", ".mdx", ".vue", ".svelte"}


def project(cwd):
    for root in (cwd, *cwd.parents):
        if not (root / ".git").exists():
            continue
        if not root.is_relative_to(WORK):
            return
        git = root / ".git"
        common = git
        if git.is_file():
            marker = git.read_text().strip()
            if not marker.startswith("gitdir: "):
                return
            directory = (root / marker[8:]).resolve()
            if not any(directory.parent == WORK / n / g / "worktrees"
                       for n in SUITES for g in (".git", ".bare")):
                return
            if Path((directory / "gitdir").read_text().strip()).resolve() != git:
                return
            common = (directory / (directory / "commondir").read_text().strip()).resolve()
        for name in SUITES:
            if common in (WORK / name / ".git", WORK / name / ".bare"):
                return root, name
        return


def snapshot(root):
    # Include new, deleted and already-committed files without reading their contents.
    files = {}
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORE]
        for name in names:
            if Path(name).suffix not in EXT or name.startswith(".env"):
                continue
            path = Path(folder) / name
            try:
                info = path.lstat()
            except FileNotFoundError:
                continue
            files[str(path.relative_to(root))] = [info.st_mtime_ns, info.st_size]
    return files


def run(root, folder, args, seconds):
    runner = folder / "node_modules/vitest/vitest.mjs"
    if not runner.is_file() or not runner.resolve().is_relative_to(root):
        return "missing local Vitest"
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(HOME=tmp, TMPDIR=tmp, CI="1", PATH=f"{NODE.parent}:/usr/bin:/bin",
                   LANG="en_US.UTF-8", ASTRO_TELEMETRY_DISABLED="1")
        cmd = ["/usr/bin/sandbox-exec", "-D", f"PKG={folder}", "-D", f"ROOT={root}", "-D", f"TEMP={Path(tmp).resolve()}",
               "-D", f"NODE={NODE.resolve().parents[1]}", "-f", str(Path(__file__).resolve().with_suffix(".sb")),
               str(NODE.resolve()), str(runner), "run", "--maxWorkers=2", *args]
        with subprocess.Popen(cmd, cwd=folder, env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              start_new_session=True) as proc:
            try:
                status = proc.wait(timeout=seconds)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                return "timeout"
            return f"exit {status}" if status else None


def hook(event):
    found = project(Path(event["cwd"]).resolve())
    if not found:
        return {}
    root, name = found
    key = hashlib.sha256((event["session_id"] + str(root)).encode()).hexdigest()
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    state = STATE / key
    if event["hook_event_name"] == "UserPromptSubmit":
        state.write_text(json.dumps(snapshot(root)))
        return {}
    if event["hook_event_name"] != "Stop" or not state.exists():
        return {}
    before = json.loads(state.read_text())
    state.unlink()
    after = snapshot(root)
    changed = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    if not changed:
        return {}
    suites = SUITES[name]
    if "." not in suites and all(p.startswith(("apps/", "packages/")) for p in changed):
        suites = [d for d in suites if any(p.startswith(d + "/") for p in changed)]
    if not suites:
        return {"systemMessage": "No offline suite configured for the changed package."}
    args = ["--project", "source", "--project", "astro", "src/components", "src/pages", "src/layouts", "src/hooks"] if name == "mariusz-ciesla" else (["--minWorkers=1"] if name == "cmnt" else [])
    deadline = time.monotonic() + 100
    for suite in suites:
        failure = run(root, root / suite, args, max(1, deadline - time.monotonic()))
        if failure:
            # Stop reasons become prompts. Never interpolate test output into them.
            location = name if suite == "." else f"{name}/{suite}"
            command = " ".join(["vitest", "run", "--maxWorkers=2", *args])
            message = f"Automatic check failed in {location} ({failure}). Run `{command}`."
            if event.get("stop_hook_active"):
                return {"systemMessage": message}
            state.write_text(json.dumps(before))
            return {"decision": "block", "reason": message +
                    " Reproduce with the local runner, fix regressions caused by this task, and rerun. "
                    "Report unrelated failures or environment limits. Keep the tests and safeguards intact."}
    return {"systemMessage": f"Selected unit checks passed in {name}."}


if __name__ == "__main__":
    try:
        print(json.dumps(hook(json.load(sys.stdin))))
    except (OSError, ValueError, KeyError) as error:
        print(json.dumps({"systemMessage": f"Unit hook could not run ({type(error).__name__})."}))
