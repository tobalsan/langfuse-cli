#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "httpx",
#     "rich",
#     "click",
#     "python-dotenv",
# ]
# ///

import os
import sys
from datetime import datetime, timedelta, timezone
from typing import Optional
from pathlib import Path
import json

import httpx
import click
from dotenv import load_dotenv
from rich.console import Console
from rich.json import JSON
from rich.markdown import Markdown

console = Console()


def get_api_config():
    """Get API configuration from environment variables."""
    base_url = os.getenv("LANGFUSE_BASE_URL")
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")

    if not all([base_url, public_key, secret_key]):
        console.print("[red]Error: Missing required environment variables[/red]")
        console.print("Required: LANGFUSE_BASE_URL, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY")
        sys.exit(1)

    return base_url, public_key, secret_key


def parse_time_offset(offset: str) -> str:
    """Parse time offset like '15m', '1h', '2d' to ISO 8601 timestamp."""
    unit = offset[-1]
    value = int(offset[:-1])

    if unit == 'm':
        delta = timedelta(minutes=value)
    elif unit == 'h':
        delta = timedelta(hours=value)
    elif unit == 'd':
        delta = timedelta(days=value)
    else:
        raise ValueError(f"Invalid time unit: {unit}. Use m (minutes), h (hours), or d (days)")

    timestamp = datetime.now(timezone.utc) - delta
    return timestamp.isoformat().replace('+00:00', 'Z')


def make_request(method: str, endpoint: str, params: Optional[dict] = None, json_body: Optional[dict] = None):
    """Make authenticated request to Langfuse API."""
    api_url, public_key, secret_key = get_api_config()
    url = f"{api_url.rstrip('/')}{endpoint}"

    with httpx.Client(auth=(public_key, secret_key), timeout=30.0) as client:
        try:
            response = client.request(method, url, params=params, json=json_body)
            response.raise_for_status()
            if response.status_code == 204:
                return None
            return response.json()
        except httpx.HTTPStatusError as e:
            console.print(f"[red]HTTP Error {e.response.status_code}[/red]")
            console.print(e.response.text)
            sys.exit(1)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            sys.exit(1)


def format_trace_output(trace_data: dict) -> dict:
    """Format trace data into structured output."""
    observations = trace_data.get("observations", [])

    # Sort observations by startTime
    observations.sort(key=lambda x: x.get("startTime", ""))

    messages = []
    for obs in observations:
        message = {
            "id": obs.get("id"),
            "type": obs.get("type"),
            "name": obs.get("name"),
            "startTime": obs.get("startTime"),
            "model": obs.get("model"),
            "input": obs.get("input"),
            "output": obs.get("output"),
            "usage": obs.get("usage"),
        }
        messages.append(message)

    return {
        "traceId": trace_data.get("id"),
        "timestamp": trace_data.get("timestamp"),
        "name": trace_data.get("name"),
        "sessionId": trace_data.get("sessionId"),
        "userId": trace_data.get("userId"),
        "input": trace_data.get("input"),
        "output": trace_data.get("output"),
        "latency": trace_data.get("latency"),
        "totalCost": trace_data.get("totalCost"),
        "messages": messages,
        "scores": trace_data.get("scores", []),
    }


@click.group()
@click.option("--env-file", type=click.Path(exists=True), help="Path to .env file to load environment variables")
@click.pass_context
def cli(ctx, env_file):
    """Langfuse CLI - Interact with Langfuse API"""
    ctx.ensure_object(dict)
    if env_file:
        load_dotenv(env_file)
        ctx.obj['env_file_loaded'] = True


@cli.command()
def docs():
    """Display LLM usage guide"""
    script_dir = Path(__file__).parent
    docs_path = script_dir / "llms.md"

    if docs_path.exists():
        content = docs_path.read_text()
        console.print(Markdown(content))
    else:
        console.print("[yellow]Documentation file not found[/yellow]")
        console.print(f"[dim]Expected: {docs_path}[/dim]")


@cli.command()
@click.option("--from", "from_time", help="Time offset (e.g., 15m, 1h, 2d)")
@click.option("--env", "environment", help="Filter by environment")
@click.option("--limit", type=int, default=50, help="Limit results")
@click.option("--page", type=int, default=1, help="Page number")
def traces(from_time: Optional[str], environment: Optional[str], limit: int, page: int):
    """Get traces"""
    params = {"limit": limit, "page": page, "orderBy": "timestamp.desc"}

    if from_time:
        params["fromTimestamp"] = parse_time_offset(from_time)

    if environment:
        params["environment"] = environment

    data = make_request("GET", "/api/public/traces", params)
    console.print(JSON(json.dumps(data, indent=2)))


@cli.command()
@click.argument("trace_id")
def trace(trace_id: str):
    """Get a specific trace"""
    # Get trace details
    data = make_request("GET", f"/api/public/traces/{trace_id}")

    # Fetch observations for this trace
    observations_data = make_request("GET", "/api/public/observations", {"traceId": trace_id, "limit": 100})

    # Override observations with the fetched data
    data["observations"] = observations_data.get("data", [])

    formatted = format_trace_output(data)
    console.print(JSON(json.dumps(formatted, indent=2)))


@cli.command()
@click.argument("session_id")
def session(session_id: str):
    """Get a specific session with all traces"""
    # Get session details
    session = make_request("GET", f"/api/public/sessions/{session_id}")

    # Get traces for session
    traces_data = make_request("GET", "/api/public/traces", {"sessionId": session_id, "limit": 100, "orderBy": "timestamp.asc"})

    output = {
        "session": session,
        "traces": []
    }

    # Format each trace
    for trace_item in traces_data.get("data", []):
        trace_detail = make_request("GET", f"/api/public/traces/{trace_item['id']}")

        # Fetch observations for this trace
        observations_data = make_request("GET", "/api/public/observations", {"traceId": trace_item['id'], "limit": 100})
        trace_detail["observations"] = observations_data.get("data", [])

        output["traces"].append(format_trace_output(trace_detail))

    console.print(JSON(json.dumps(output, indent=2)))


@cli.command()
@click.option("--from", "from_time", help="Time offset (e.g., 15m, 1h, 2d)")
@click.option("--env", "environment", help="Filter by environment")
@click.option("--limit", type=int, default=50, help="Limit results")
@click.option("--page", type=int, default=1, help="Page number")
@click.option("--last", is_flag=True, help="Get last session with traces")
def sessions(from_time: Optional[str], environment: Optional[str], limit: int, page: int, last: bool):
    """Get sessions"""
    params = {"limit": limit, "page": page}

    if from_time:
        params["fromTimestamp"] = parse_time_offset(from_time)

    if environment:
        params["environment"] = environment

    if last:
        # Get most recent session
        params["limit"] = 1
        params["page"] = 1
        sessions_data = make_request("GET", "/api/public/sessions", params)

        if not sessions_data.get("data"):
            console.print("[yellow]No sessions found[/yellow]")
            return

        session_id = sessions_data["data"][0]["id"]

        # Get session details
        session = make_request("GET", f"/api/public/sessions/{session_id}")

        # Get traces for session
        traces_data = make_request("GET", "/api/public/traces", {"sessionId": session_id, "limit": 100, "orderBy": "timestamp.asc"})

        output = {
            "session": session,
            "traces": []
        }

        # Format each trace
        for trace_item in traces_data.get("data", []):
            trace_detail = make_request("GET", f"/api/public/traces/{trace_item['id']}")

            # Fetch observations for this trace
            observations_data = make_request("GET", "/api/public/observations", {"traceId": trace_item['id'], "limit": 100})
            trace_detail["observations"] = observations_data.get("data", [])

            output["traces"].append(format_trace_output(trace_detail))

        console.print(JSON(json.dumps(output, indent=2)))
    else:
        data = make_request("GET", "/api/public/sessions", params)
        console.print(JSON(json.dumps(data, indent=2)))


@cli.group()
def prompt():
    """Prompt management commands"""
    pass


@prompt.command("list")
@click.option("--name", help="Filter by prompt name")
@click.option("--label", help="Filter by label")
@click.option("--tag", help="Filter by tag")
@click.option("--limit", type=int, default=50, help="Limit results")
@click.option("--page", type=int, default=1, help="Page number")
def prompt_list(name: Optional[str], label: Optional[str], tag: Optional[str], limit: int, page: int):
    """List prompts"""
    params = {"limit": limit, "page": page}
    if name:
        params["name"] = name
    if label:
        params["label"] = label
    if tag:
        params["tag"] = tag

    data = make_request("GET", "/api/public/v2/prompts", params)
    console.print(JSON(json.dumps(data, indent=2)))


@prompt.command("get")
@click.argument("name")
@click.option("--version", type=int, help="Specific version number")
@click.option("--label", help="Label (defaults to 'production' if no version/label set)")
def prompt_get(name: str, version: Optional[int], label: Optional[str]):
    """Get a specific prompt by name"""
    from urllib.parse import quote
    encoded_name = quote(name, safe="")
    params = {}
    if version is not None:
        params["version"] = version
    if label:
        params["label"] = label

    data = make_request("GET", f"/api/public/v2/prompts/{encoded_name}", params if params else None)
    console.print(JSON(json.dumps(data, indent=2)))


@prompt.command("create")
@click.argument("name")
@click.option("--type", "prompt_type", type=click.Choice(["text", "chat"]), default="text", help="Prompt type")
@click.option("--prompt", "prompt_content", required=True, help="Prompt content (string for text, JSON array for chat)")
@click.option("--config", help="Config JSON object")
@click.option("--label", "labels", multiple=True, help="Labels for this version (can specify multiple)")
@click.option("--tag", "tags", multiple=True, help="Tags for the prompt (can specify multiple)")
@click.option("--message", "commit_message", help="Commit message for this version")
def prompt_create(name: str, prompt_type: str, prompt_content: str, config: Optional[str], labels: tuple, tags: tuple, commit_message: Optional[str]):
    """Create a new prompt version"""
    body = {"name": name, "type": prompt_type}

    if prompt_type == "chat":
        body["prompt"] = json.loads(prompt_content)
    else:
        body["prompt"] = prompt_content

    if config:
        body["config"] = json.loads(config)
    if labels:
        body["labels"] = list(labels)
    if tags:
        body["tags"] = list(tags)
    if commit_message:
        body["commitMessage"] = commit_message

    data = make_request("POST", "/api/public/v2/prompts", json_body=body)
    console.print(JSON(json.dumps(data, indent=2)))


@prompt.command("delete")
@click.argument("name")
@click.option("--version", type=int, help="Delete specific version")
@click.option("--label", help="Delete versions with this label")
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation")
def prompt_delete(name: str, version: Optional[int], label: Optional[str], yes: bool):
    """Delete a prompt (all versions if no version/label specified)"""
    from urllib.parse import quote
    encoded_name = quote(name, safe="")

    if not yes:
        target = f"version {version}" if version else (f"label '{label}'" if label else "ALL versions")
        if not click.confirm(f"Delete prompt '{name}' ({target})?"):
            console.print("[yellow]Cancelled[/yellow]")
            return

    params = {}
    if version is not None:
        params["version"] = version
    if label:
        params["label"] = label

    make_request("DELETE", f"/api/public/v2/prompts/{encoded_name}", params if params else None)
    console.print(f"[green]Deleted prompt '{name}'[/green]")


@prompt.command("update-labels")
@click.argument("name")
@click.argument("version", type=int)
@click.option("--label", "labels", multiple=True, required=True, help="New labels (can specify multiple)")
def prompt_update_labels(name: str, version: int, labels: tuple):
    """Update labels for a specific prompt version"""
    from urllib.parse import quote
    encoded_name = quote(name, safe="")

    body = {"newLabels": list(labels)}
    data = make_request("PATCH", f"/api/public/v2/prompts/{encoded_name}/versions/{version}", json_body=body)
    console.print(JSON(json.dumps(data, indent=2)))


if __name__ == "__main__":
    cli()
