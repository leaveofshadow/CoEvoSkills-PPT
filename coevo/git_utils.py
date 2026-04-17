"""
Git 自动提交 - 进化完成后自动提交输出和日志
"""

import subprocess
import os


def is_git_repo(path: str = ".") -> bool:
    """检查是否在 git 仓库内"""
    try:
        subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=path, capture_output=True, check=True,
        )
        return True
    except Exception:
        return False


def auto_commit(work_dir: str, scenario: str, family: str,
                score: float, rounds: int, converged: bool,
                output_path: str = None, log_path: str = None) -> str:
    """
    进化完成后自动 git commit。

    只提交输出 PPTX 和日志，不提交源代码变更。
    """
    if not is_git_repo(work_dir):
        return "Not a git repo, skipping auto-commit"

    files_to_add = []

    if output_path and os.path.exists(output_path):
        files_to_add.append(os.path.relpath(output_path, work_dir))

    if log_path and os.path.exists(log_path):
        files_to_add.append(os.path.relpath(log_path, work_dir))

    if not files_to_add:
        return "No output files to commit"

    # Stage
    subprocess.run(
        ["git", "add"] + files_to_add,
        cwd=work_dir, capture_output=True,
    )

    # Commit
    status = "PASS" if converged else "MAX_ROUNDS"
    msg = f"coevo({scenario}): family={family} score={score:.1f} rounds={rounds} [{status}]"

    result = subprocess.run(
        ["git", "commit", "-m", msg],
        cwd=work_dir, capture_output=True, text=True,
    )

    if result.returncode == 0:
        return f"Committed: {msg}"
    elif "nothing to commit" in result.stdout or "nothing to commit" in result.stderr:
        return "Nothing new to commit"
    else:
        return f"Commit failed: {result.stderr[:200]}"
