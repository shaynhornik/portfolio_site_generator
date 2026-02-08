"""GitHub Pages deployer.

Deploys the generated site to <username>.github.io using a GitHub token.
No gh CLI required — uses the GitHub API and token-based git push.
"""

import subprocess
import sys

import github_api


def deploy(username, token, output_dir):
    """Deploy the built site to GitHub Pages."""
    repo_name = f"{username}.github.io"

    if not token:
        print("Error: --token is required for deployment.", file=sys.stderr)
        print("Create a token at https://github.com/settings/tokens", file=sys.stderr)
        print("Required scopes: repo", file=sys.stderr)
        sys.exit(1)

    print(f"\nDeploying to {repo_name}...")

    # Check if repo exists via API
    existing = github_api.api_get(
        f"{github_api.API_BASE}/repos/{username}/{repo_name}", token
    )

    if existing is None:
        print(f"Creating repository {repo_name}...")
        result = github_api.api_post(
            f"{github_api.API_BASE}/user/repos",
            {
                "name": repo_name,
                "description": f"Portfolio site for {username}",
                "private": False,
                "auto_init": False,
            },
            token,
        )
        if result is None:
            # 422 means it may already exist under a different case
            print(f"Repository {repo_name} may already exist, continuing...")
        else:
            print(f"Created {repo_name}.")
    else:
        print(f"Repository {repo_name} already exists.")

    # Use token in the remote URL for authentication
    remote_url = f"https://x-access-token:{token}@github.com/{username}/{repo_name}.git"

    # Configure git user from the GitHub profile
    profile = github_api.api_get(f"{github_api.API_BASE}/user", token)
    git_name = (profile or {}).get("name") or username
    git_email = (profile or {}).get("email") or f"{username}@users.noreply.github.com"

    _run(["git", "init"], cwd=output_dir)
    _run(["git", "config", "user.name", git_name], cwd=output_dir)
    _run(["git", "config", "user.email", git_email], cwd=output_dir)
    _run(["git", "checkout", "-B", "main"], cwd=output_dir)
    _run(["git", "add", "-A"], cwd=output_dir)
    _run(["git", "commit", "-m", "Update portfolio site"],
         cwd=output_dir, allow_fail=True)
    _run(["git", "remote", "add", "origin", remote_url],
         cwd=output_dir, allow_fail=True)
    _run(["git", "remote", "set-url", "origin", remote_url],
         cwd=output_dir)
    _run(["git", "push", "-u", "origin", "main", "--force"], cwd=output_dir)

    print(f"\nDeployed! Site will be live at https://{username}.github.io/")


def _run(cmd, error_msg=None, cwd=None, allow_fail=False):
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if result.returncode != 0 and not allow_fail:
        # Sanitize output to avoid leaking tokens
        stderr = result.stderr
        if "x-access-token" in stderr:
            stderr = "Git authentication failed. Check that your token has the 'repo' scope."
        msg = error_msg or f"Command failed: {cmd[0]}\n{stderr}"
        print(f"Error: {msg}", file=sys.stderr)
        sys.exit(1)
    return result
