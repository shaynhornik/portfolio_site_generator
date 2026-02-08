"""GitHub Pages deployer.

Deploys the generated site to <username>.github.io via the gh CLI.
"""

import subprocess
import sys


def deploy(username, output_dir):
    """Deploy the built site to GitHub Pages."""
    repo_name = f"{username}.github.io"
    print(f"\nDeploying to {repo_name}...")

    _run(["gh", "auth", "status"],
         "gh CLI is not authenticated. Run 'gh auth login' first.")

    if not _repo_exists(username, repo_name):
        print(f"Creating repository {repo_name}...")
        _run([
            "gh", "repo", "create", repo_name,
            "--public",
            "--description", f"Portfolio site for {username}",
        ])
    else:
        print(f"Repository {repo_name} already exists.")

    _run(["git", "init"], cwd=output_dir)
    _run(["git", "checkout", "-B", "main"], cwd=output_dir)
    _run(["git", "add", "-A"], cwd=output_dir)
    _run(["git", "commit", "-m", "Update portfolio site"],
         cwd=output_dir, allow_fail=True)
    _run(["git", "remote", "add", "origin",
          f"https://github.com/{username}/{repo_name}.git"],
         cwd=output_dir, allow_fail=True)
    _run(["git", "remote", "set-url", "origin",
          f"https://github.com/{username}/{repo_name}.git"],
         cwd=output_dir, allow_fail=True)
    _run(["git", "push", "-u", "origin", "main", "--force"], cwd=output_dir)

    print(f"\nDeployed! Site will be live at https://{username}.github.io/")


def _repo_exists(username, repo_name):
    result = subprocess.run(
        ["gh", "repo", "view", f"{username}/{repo_name}"],
        capture_output=True, text=True,
    )
    return result.returncode == 0


def _run(cmd, error_msg=None, cwd=None, allow_fail=False):
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if result.returncode != 0 and not allow_fail:
        msg = error_msg or f"Command failed: {' '.join(cmd)}\n{result.stderr}"
        print(f"Error: {msg}", file=sys.stderr)
        sys.exit(1)
    return result
