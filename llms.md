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

## Prompt Management

### List prompts
```bash
langfuse prompt list
langfuse prompt list --name my-prompt --label production --limit 10
langfuse prompt list --tag v1
```

### Get specific prompt
```bash
langfuse prompt get my-prompt
langfuse prompt get my-prompt --version 3
langfuse prompt get my-prompt --label staging
langfuse prompt get "folder/subfolder/my-prompt"  # folder paths supported
```

### Create prompt (text)
```bash
langfuse prompt create my-prompt --prompt "You are a helpful assistant"
langfuse prompt create my-prompt --prompt "Hello {{name}}" --label production --tag v1 --message "Initial version"
```

### Create prompt (chat)
```bash
langfuse prompt create my-chat-prompt --type chat --prompt '[{"role":"system","content":"You are helpful"}]'
langfuse prompt create my-chat-prompt --type chat --prompt '[{"role":"system","content":"Assist with {{task}}"}]' --label dev
```

### Delete prompt
```bash
langfuse prompt delete my-prompt                    # delete ALL versions (with confirmation)
langfuse prompt delete my-prompt --version 2        # delete specific version
langfuse prompt delete my-prompt --label staging    # delete versions with label
langfuse prompt delete my-prompt -y                 # skip confirmation
```

### Update version labels
```bash
langfuse prompt update-labels my-prompt 3 --label production
langfuse prompt update-labels my-prompt 3 --label staging --label testing
```

## Time offsets
Use `--from` with: `15m` (minutes), `2h` (hours), `7d` (days)

## Output
All commands output structured JSON. For traces, observations are automatically fetched and included in chronological order showing messages, tool calls, inputs/outputs.
