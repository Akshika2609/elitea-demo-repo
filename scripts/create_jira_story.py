import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request


def create_issue(jira_url: str, email: str, api_token: str, project_key: str, summary: str, description: str, issue_type: str, labels: list[str]):
    if not jira_url or not email or not api_token or not project_key:
        raise RuntimeError("JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN, and JIRA_PROJECT_KEY must be set")

    payload = {
        "fields": {
            "project": {"key": project_key},
            "summary": summary,
            "description": description,
            "issuetype": {"name": issue_type or "Story"},
            "labels": labels,
        }
    }

    auth_header = base64.b64encode(f"{email}:{api_token}".encode("utf-8")).decode("utf-8")
    api_url = f"{jira_url.rstrip('/')}/rest/api/2/issue"

    req = urllib.request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Basic {auth_header}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req) as response:
            body = json.loads(response.read().decode("utf-8"))
            print(json.dumps({"issueKey": body.get("key"), "self": body.get("self")}, indent=2))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Jira API request failed with {exc.code}: {detail}") from exc


def main():
    parser = argparse.ArgumentParser(description="Create a Jira issue from a generated requirement")
    parser.add_argument("--summary", required=True)
    parser.add_argument("--description", default="Created from repository automation")
    parser.add_argument("--project-key", default=os.getenv("JIRA_PROJECT_KEY", ""))
    parser.add_argument("--issue-type", default="Story")
    parser.add_argument("--labels", nargs="*", default=[])
    args = parser.parse_args()

    create_issue(
        jira_url=os.getenv("JIRA_URL", ""),
        email=os.getenv("JIRA_EMAIL", ""),
        api_token=os.getenv("JIRA_API_TOKEN", ""),
        project_key=args.project_key,
        summary=args.summary,
        description=args.description,
        issue_type=args.issue_type,
        labels=args.labels,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(str(exc), file=sys.stderr)
        sys.exit(1)
