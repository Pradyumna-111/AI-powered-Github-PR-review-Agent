import os
import requests
from github import Github
from github import Auth

class GitHubTool:
    def __init__(self):
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise ValueError("GITHUB_TOKEN not found in environment")
        auth = Auth.Token(token)
        self.gh = Github(auth=auth)

    def fetch_pr_diff(self, repo_name: str, pr_number: int) -> str:
        repo = self.gh.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        
        # Github REST API doesn't easily expose the full diff text directly via PyGithub.
        # Need to fetch via requests as application/vnd.github.v3.diff
        url = pr.url
        headers = {
            "Authorization": f"Bearer {os.environ.get('GITHUB_TOKEN')}",
            "Accept": "application/vnd.github.v3.diff"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        diff = response.text
        max_lines = int(os.environ.get("MAX_DIFF_LINES", "500"))
        lines = diff.split("\n")
        if len(lines) > max_lines:
            return "\n".join(lines[:max_lines]) + "\n... [diff truncated] ..."
        return diff

    def get_changed_files(self, repo_name: str, pr_number: int) -> list[str]:
        repo = self.gh.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        files = pr.get_files()
        return [f.filename for f in files]

    def create_pr_comment(self, repo_name: str, pr_number: int, body: str):
        repo = self.gh.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        pr.create_issue_comment(body)
