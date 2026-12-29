"""Execution backends for the Python grading harness."""

import ast
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

from ..config import settings

ALLOWED_MODULES = {
    "__future__",
    "array",
    "bisect",
    "collections",
    "copy",
    "dataclasses",
    "decimal",
    "enum",
    "fractions",
    "functools",
    "heapq",
    "itertools",
    "math",
    "numbers",
    "operator",
    "random",
    "re",
    "statistics",
    "string",
    "typing",
}
BLOCKED_NAMES = {
    "breakpoint",
    "compile",
    "delattr",
    "eval",
    "exec",
    "getattr",
    "globals",
    "help",
    "input",
    "locals",
    "open",
    "setattr",
    "vars",
    "__import__",
    "__builtins__",
    "__loader__",
    "__spec__",
}


class ExecutionUnavailable(RuntimeError):
    """The configured runner could not start."""


def validate_student_code(code: str) -> None:
    """Reject access to host interfaces from ordinary student programs."""
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = [alias.name.split(".")[0] for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [(node.module or "").split(".")[0]]
            if node.level or any(alias.name.startswith("_") for alias in node.names):
                raise ValueError("Private and relative imports are not supported.")
        else:
            modules = []
        if any(module not in ALLOWED_MODULES for module in modules):
            raise ValueError(
                "This import is not available in the exercise environment."
            )
        if isinstance(node, ast.Name) and node.id in BLOCKED_NAMES:
            raise ValueError(f"{node.id} is not available in the exercise environment.")
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            raise ValueError(
                "Private attribute access is not available in the exercise environment."
            )


def execute_harness(
    harness: str, payload: str, timeout: float
) -> subprocess.CompletedProcess:
    if settings.sandbox_mode == "docker":
        name = f"smartcode-{uuid4().hex}"
        command = [
            "docker",
            "run",
            "--rm",
            "--name",
            name,
            "--pull=never",
            "-i",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=32",
            "--memory=128m",
            "--memory-swap=128m",
            "--cpus=1",
            "--user=65534:65534",
            "--tmpfs=/tmp:rw,noexec,nosuid,size=8m",
            settings.sandbox_image,
            "python",
            "-I",
            "-B",
            "-c",
            harness,
        ]
        try:
            result = subprocess.run(
                command,
                input=payload,
                capture_output=True,
                text=True,
                timeout=timeout + 5,
            )
            if result.returncode == 125:
                raise ExecutionUnavailable("Docker could not start the Python runner.")
            return result
        except subprocess.TimeoutExpired:
            try:
                subprocess.run(
                    ["docker", "rm", "-f", name], capture_output=True, timeout=5
                )
            except (OSError, subprocess.TimeoutExpired):
                pass
            raise

    # Development only. Use a fresh working directory and do not inherit the
    # backend's database credentials, API key, or other environment variables.
    env = {
        name: os.environ[name]
        for name in ("SYSTEMROOT", "WINDIR")
        if name in os.environ
    }
    with TemporaryDirectory(prefix="smartcode-") as directory:
        return subprocess.run(
            [sys.executable, "-I", "-B", "-c", harness],
            input=payload,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=directory,
            env=env,
        )
