# Travel Agent OpenClaw Skill

An [OpenClaw](https://openclaw.ai) skill that answers natural language questions about
your travel history using the [Travel Agent AI](https://github.com/beilke/photos_heatmap_viewer)
and your geotagged photo library.

## Example prompts

- "Have I been to Japan?"
- "Which UNESCO sites haven't I visited in Italy?"
- "Where did I take photos in Europe in 2023?"
- "What countries have I visited?"
- "Compare my trips to Asia vs South America"

## Setup

### 1. Deploy the Travel Agent backend

The Travel Agent AI (`photos_heatmap_viewer`) must be running and accessible.
It exposes a `/api/skill/query` endpoint that this skill calls.

### 2. Install the skill in OpenClaw

Copy this skill directory into your OpenClaw skills folder:

```
<openclaw-data>/agents/main/agent/codex-home/skills/travelagent/
```

### 3. Configure environment variables

In your OpenClaw environment settings, add:

```
TRAVELAGENT_API_KEY=<your key from Travel Agent → Settings → OpenClaw>
TRAVELAGENT_URL=https://your-travelagent-instance
```

Reload OpenClaw — the skill appears automatically.

## Environment variables

| Variable               | Required | Default                      | Description                           |
|------------------------|----------|------------------------------|---------------------------------------|
| `TRAVELAGENT_API_KEY`  | ✅       | —                            | Personal key from Travel Agent Settings |
| `TRAVELAGENT_URL`      | ✅       | —                            | Base URL of your Travel Agent instance |
| `TRAVELAGENT_AUTH_URL` | No       | `https://auth.beilke.com.br` | Auth service URL override             |

## CLI usage

```bash
python scripts/query_travel.py --query "Have I been to Japan?"

# Continue a conversation (pass the UUID printed by the previous call)
python scripts/query_travel.py --query "What about South Korea?" --conversation-id <uuid>
```

## License

MIT — see [LICENSE](LICENSE).
