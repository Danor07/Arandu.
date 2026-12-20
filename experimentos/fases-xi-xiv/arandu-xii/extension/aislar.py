import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from laboratorio import LAB, ROOT, SOURCES


def acquire(inputs):
    outputs = [{}, {}]
    for pkg, new, repo, commit in SOURCES:
        if new:
            continue

        def git(*args):
            return subprocess.check_output(["git", "-C", LAB / repo, *args])

        if git("rev-parse", "HEAD").decode().strip() != commit:
            raise ValueError(repo)
        with tempfile.TemporaryDirectory() as td:
            for rel in git("ls-files", "--", pkg).decode().splitlines():
                if not rel.endswith(".py") or "tests" in Path(rel).parts:
                    continue
                p = Path(td) / rel
                p.parent.mkdir(exist_ok=True, parents=True)
                p.write_bytes(git("show", commit + ":" + rel))
            shutil.copy(ROOT / "banco.py", td)
            shutil.copy(Path(__file__).with_name("mutar.py"), td)
            cmd = [
                "bwrap",
                "--die-with-parent",
                "--new-session",
                "--unshare-all",
                "--dev",
                "/dev",
                "--proc",
                "/proc",
                "--tmpfs",
                "/tmp",
            ]
            for root in ("/usr", "/bin", "/lib", "/lib64"):
                if os.path.exists(root):
                    cmd += ["--ro-bind", root, root]
            cmd += [
                "--ro-bind",
                td,
                "/w",
                "--chdir",
                "/w",
                "--",
                "prlimit",
                "--cpu=10:10",
                "--as=536870912:536870912",
                "--",
                "python3",
                "-BS",
                "mutar.py",
            ]
            res = subprocess.run(
                cmd,
                env={
                    "LANG": "C.UTF-8",
                    "PATH": "/usr/bin:/bin",
                    "PYTHONHASHSEED": "71",
                },
                input=json.dumps([pkg, new, inputs]),
                text=True,
                capture_output=True,
                timeout=20,
            )
            if res.returncode:
                raise RuntimeError(res.stderr)
            outputs[new].update(json.loads(res.stdout))
    return outputs[0]
