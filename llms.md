# Langfuse CLI - LLM Usage Guide

## Setup
Requires env vars:
- `LANGFUSE_API_URL`
- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_SECRET_KEY`

## Commands

### List traces
```bash
langfuse traces
langfuse traces --from 15m --env dev --limit 10
```

### Get specific trace (includes observations)
```bash
langfuse trace <trace_id>
```

### List sessions
```bash
langfuse sessions
langfuse sessions --from 1h --env production
```

### Get specific session (includes all traces + observations)
```bash
langfuse session <session_id>
```

### Get last session with all traces + observations
```bash
langfuse sessions --last
```

## Time offsets
Use `--from` with: `15m` (minutes), `2h` (hours), `7d` (days)

## Output
All commands output structured JSON. For traces, observations are automatically fetched and included in chronological order showing messages, tool calls, inputs/outputs.
