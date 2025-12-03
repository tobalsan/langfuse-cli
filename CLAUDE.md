# CLI tool to consume Langfuse API

A Python CLI tool implemented as a `uv` single-file script with inline dependency declarations (per https://docs.astral.sh/uv/guides/scripts/#declaring-script-dependencies).

The script is symlinked at `~/.local/bin/langfuse` for system-wide access.

Read API URL from env var `LANGFUSE_API_URL`.

## Authentication

Read the Langfuse Public and Secret keys from current environment variables `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`.
Authenticate with the API using Basic Auth:

username: Langfuse Public Key
password: Langfuse Secret Key

## Endpoints

### Traces
Get traces: `GET /api/public/traces`

Parameters:

```
Query Parameters
page
Type:integer | null
Page number, starts at 1

limit
Type:integer | null
Limit of items per page. If you encounter api issues due to too large page sizes, try to reduce the limit.

userId
Type:string | null
name
Type:string | null
sessionId
Type:string | null
fromTimestamp
Type:string | null
Format:date-time
Optional filter to only include traces with a trace.timestamp on or after a certain datetime (ISO 8601)

toTimestamp
Type:string | null
Format:date-time
Optional filter to only include traces with a trace.timestamp before a certain datetime (ISO 8601)

orderBy
Type:string | null
Format of the string [field].[asc/desc]. Fields: id, timestamp, name, userId, release, version, public, bookmarked, sessionId. Example: timestamp.asc

tags
Type:array string | null[]
Only traces that include all of these tags will be returned.

version
Type:string | null
Optional filter to only include traces with a certain version.

release
Type:string | null
Optional filter to only include traces with a certain release.

environment
Type:array string | null[]
Optional filter for traces where the environment is one of the provided values.

fields
Type:string | null
Comma-separated list of fields to include in the response. Available field groups: 'core' (always included), 'io' (input, output, metadata), 'scores', 'observations', 'metrics'. If not specified, all fields are returned. Example: 'core,scores,metrics'. Note: Excluded 'observations' or 'scores' fields return empty arrays; excluded 'metrics' returns -1 for 'totalCost' and 'latency'.

filter
Type:string | null
JSON string containing an array of filter conditions. When provided, this takes precedence over query parameter filters (userId, name, sessionId, tags, version, release, environment, fromTimestamp, toTimestamp).
```

Response:

```json
{
  "data": [
    {
      "id": "string",
      "timestamp": "2025-12-03T18:07:45.395Z",
      "name": null,
      "input": null,
      "output": null,
      "sessionId": null,
      "release": null,
      "version": null,
      "userId": null,
      "metadata": null,
      "tags": [
        "string"
      ],
      "public": null,
      "environment": null
    }
  ],
  "meta": {
    "page": 1,
    "limit": 1,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

Get a specific trace: `GET /api/public/traces/{trace_id}`6a9af94c-ace6-447e-9128-1144cf677389

Response:

```json
{
  "htmlPath": "string",
  "latency": 1,
  "totalCost": 1,
  "observations": [
    {
      "id": "string",
      "traceId": null,
      "type": "string",
      "name": null,
      "startTime": "2025-12-03T18:07:45.395Z",
      "endTime": null,
      "completionStartTime": null,
      "model": null,
      "modelParameters": null,
      "input": null,
      "version": null,
      "metadata": null,
      "output": null,
      "usage": {
        "input": null,
        "output": null,
        "total": null,
        "unit": "CHARACTERS",
        "inputCost": null,
        "outputCost": null,
        "totalCost": null
      },
      "level": "DEBUG",
      "statusMessage": null,
      "parentObservationId": null,
      "promptId": null,
      "usageDetails": null,
      "costDetails": null,
      "environment": null
    }
  ],
  "scores": [
    {
      "dataType": "NUMERIC",
      "value": 1,
      "id": "string",
      "traceId": "string",
      "name": "string",
      "source": "ANNOTATION",
      "observationId": null,
      "timestamp": "2025-12-03T18:07:45.395Z",
      "createdAt": "2025-12-03T18:07:45.395Z",
      "updatedAt": "2025-12-03T18:07:45.395Z",
      "authorUserId": null,
      "comment": null,
      "...": "[Additional Properties Truncated]"
    }
  ],
  "id": "string",
  "timestamp": "2025-12-03T18:07:45.395Z",
  "name": null,
  "input": null,
  "output": null,
  "sessionId": null,
  "release": null,
  "version": null,
  "userId": null,
  "metadata": null,
  "tags": [
    "string"
  ],
  "public": null,
  "environment": null
}
```

### Sessions

Get sessions: `GET /api/public/sessions`

Parameters:

```
page
Type:integer | null
Page number, starts at 1

limit
Type:integer | null
Limit of items per page. If you encounter api issues due to too large page sizes, try to reduce the limit.

fromTimestamp
Type:string | null
Format:date-time
Optional filter to only include sessions created on or after a certain datetime (ISO 8601)

toTimestamp
Type:string | null
Format:date-time
Optional filter to only include sessions created before a certain datetime (ISO 8601)

environment
Type:array string | null[]
Optional filter for sessions where the environment is one of the provided values.
```

Response:

```json
{
  "data": [
    {
      "id": "string",
      "createdAt": "2025-12-03T18:07:45.395Z",
      "projectId": "string",
      "environment": null
    }
  ],
  "meta": {
    "page": 1,
    "limit": 1,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

Get a specific session: `GET /api/public/sessions/{sessionId}`

Response:

```json
{
  "traces": [
    {
      "id": "string",
      "timestamp": "2025-12-03T18:07:45.395Z",
      "name": null,
      "input": null,
      "output": null,
      "sessionId": null,
      "release": null,
      "version": null,
      "userId": null,
      "metadata": null,
      "tags": [
        "string"
      ],
      "public": null,
      "environment": null
    }
  ],
  "id": "string",
  "createdAt": "2025-12-03T18:07:45.395Z",
  "projectId": "string",
  "environment": null
}
```

Please note that traces on this endpoint are not paginated, if you plan to fetch large sessions, consider GET /api/public/traces?sessionId=<sessionId>

### Observations

Get observations: `GET /api/public/observations`

Parameters:

```
page to page
Type:integer | null
Page number, starts at 1.

limit to limit
Type:integer | null
Limit of items per page. If you encounter api issues due to too large page sizes, try to reduce the limit.

name to name
Type:string | null
userId to userId
Type:string | null
type to type
Type:string | null
traceId to traceId
Type:string | null
level to level
Type:ObservationLevel
enum
Optional filter for observations with a specific level (e.g. "DEBUG", "DEFAULT", "WARNING", "ERROR").

DEBUG
DEFAULT
WARNING
ERROR
parentObservationId to parentObservationId
Type:string | null
environment to environment
Type:array string | null[]
Optional filter for observations where the environment is one of the provided values.

fromStartTime to fromStartTime
Type:string | null
Format:date-time
Retrieve only observations with a start_time on or after this datetime (ISO 8601).

toStartTime to toStartTime
Type:string | null
Format:date-time
Retrieve only observations with a start_time before this datetime (ISO 8601).

version to version
Type:string | null
Optional filter to only include observations with a certain version.

filter to filter
Type:string | null
JSON string containing an array of filter conditions. When provided, this takes precedence over query parameter filters (userId, name, type, level, environment, fromStartTime, ...).
```

Filter structure:

```jsonc
[
  {
    "type": string,           // Required. One of: "datetime", "string", "number", "stringOptions", "categoryOptions", "arrayOptions", "stringObject", "numberObject", "boolean", "null"
    "column": string,         // Required. Column to filter on (see available columns below)
    "operator": string,       // Required. Operator based on type:
                              // - datetime: ">", "<", ">=", "<="
                              // - string: "=", "contains", "does not contain", "starts with", "ends with"
                              // - stringOptions: "any of", "none of"
                              // - categoryOptions: "any of", "none of"
                              // - arrayOptions: "any of", "none of", "all of"
                              // - number: "=", ">", "<", ">=", "<="
                              // - stringObject: "=", "contains", "does not contain", "starts with", "ends with"
                              // - numberObject: "=", ">", "<", ">=", "<="
                              // - boolean: "=", "<>"
                              // - null: "is null", "is not null"
    "value": any,             // Required (except for null type). Value to compare against. Type depends on filter type
    "key": string             // Required only for stringObject, numberObject, and categoryOptions types when filtering on nested fields like metadata
  }
]
```

Response:

```json
{
  "data": [
    {
      "id": "string",
      "traceId": null,
      "type": "string",
      "name": null,
      "startTime": "2025-12-03T18:07:45.395Z",
      "endTime": null,
      "completionStartTime": null,
      "model": null,
      "modelParameters": null,
      "input": null,
      "version": null,
      "metadata": null,
      "output": null,
      "usage": {
        "input": null,
        "output": null,
        "total": null,
        "unit": "CHARACTERS",
        "inputCost": null,
        "outputCost": null,
        "totalCost": null
      },
      "level": "DEBUG",
      "statusMessage": null,
      "parentObservationId": null,
      "promptId": null,
      "usageDetails": null,
      "costDetails": null,
      "environment": null
    }
  ],
  "meta": {
    "page": 1,
    "limit": 1,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

Get a specific observation: `GET /api/public/observations/{observation_id}`

Response:

```json
{
  "promptName": null,
  "promptVersion": null,
  "modelId": null,
  "inputPrice": null,
  "outputPrice": null,
  "totalPrice": null,
  "calculatedInputCost": null,
  "calculatedOutputCost": null,
  "calculatedTotalCost": null,
  "latency": null,
  "timeToFirstToken": null,
  "id": "string",
  "traceId": null,
  "type": "string",
  "name": null,
  "startTime": "2025-12-03T18:07:45.395Z",
  "endTime": null,
  "completionStartTime": null,
  "model": null,
  "modelParameters": null,
  "input": null,
  "version": null,
  "metadata": null,
  "output": null,
  "usage": {
    "input": null,
    "output": null,
    "total": null,
    "unit": "CHARACTERS",
    "inputCost": null,
    "outputCost": null,
    "totalCost": null
  },
  "level": "DEBUG",
  "statusMessage": null,
  "parentObservationId": null,
  "promptId": null,
  "usageDetails": null,
  "costDetails": null,
  "environment": null
}
```

## Expected behavior

Get traces: 

```bash
langfuse traces

langfuse traces --from 15m # Get traces created in the last 15 minutes
langfuse traces --env dev # Get traces created in the dev environment
```

Get a specific trace 

```bash
langfuse trace <trace_id>
```

When fetching a trace, always automatically retrieve the trace's observations, using the observation endpoints with the `traceId` parameter set to the provided trace id.

Get sessions:

```bash
langfuse sessions 

langfuse sessions --from 15m # Get sessions created in the last 15 minutes
langfuse sessions --env dev # Get sessions created in the dev environment
```

Get a specific session:

```bash
langfuse session <session_id>
```

Automatically retrieve last session, with the children traces:

```bash
langfuse sessions --last
```

This command must:
- first retrieve the most recent sessions 
- extract the `session_id` 
- retrieve the session
- retrieve the traces for the session using `/api/public/traces?sessionId=<session_id>`


## Output

The final output of a session or a trace should be a structured JSON showing:
- All the messages, tool calls, tool response, and function calls in order, 
- the human/AI pairs,
- the first human message and the last AI message (input/output)

