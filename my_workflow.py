import httpx
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv

import mistralai_workflows as workflows

load_dotenv()

@workflows.activity()
async def fetch_recent_issues(
    api_key: str,
    team_name: str,
    project_name: str,
    days: int = 7,
) -> list[dict]:
    """Fetch Linear issues updated in the past `days` for a team and project."""

    url = "https://api.linear.app/graphql"
    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json",
    }

    since = datetime.now(timezone.utc) - timedelta(days=days)
    since_iso = since.strftime("%Y-%m-%dT%H:%M:%SZ")

    query = """
    query HighPriorityIssues {
    issues(filter: { 
        priority: { lte: 2 }
    }) {
        nodes {
        id, title, priority
        }
    }
    }
    """

    variables = {
        "teamName": team_name,
        "projectName": project_name,
        "updatedAfter": since_iso,
    }

    response = httpx.post(url, headers=headers, json={"query": query, "variables": variables})
    try:
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        print(f"Request failed: {e.response.text}")
        print(e.request.headers)
        raise

    data = response.json()
    print("ANSWERR", { "res": data["data"]["issues"]["nodes"] })
    return { "res": data["data"]["issues"]["nodes"] }


@workflows.workflow.define(name="simple_example_workflow_kirill")
class SimpleExampleWorkflow:
    @workflows.workflow.entrypoint
    async def run(self, name: str) -> dict:
        """Workflow entry point.
        1. It coordinate multiple activities
        2. It may need to wait for external events
        """

        api_key = os.environ["LINEAR_API_KEY"]
        return await fetch_recent_issues(api_key, "workflows", "SDK Python - Workflows")


async def main() -> None:
    await workflows.run_worker([SimpleExampleWorkflow])


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())