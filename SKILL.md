---
name: "travelagent"
description: "Answer questions about the user's travel history and geotagged photos using the Travel Agent AI. Use when the user asks about places they've visited, countries they've been to, unvisited UNESCO sites, travel timelines, or photo locations. Always invoke via the query_travel script — never attempt to answer travel questions without it."
---

# Travel Agent Skill

Answers natural language questions about the user's personal travel history using their
geotagged photo library, via the [Travel Agent AI](https://travelagent.beilke.com.br).

## When to use

Use this skill whenever the user asks about:

- Countries or cities they have visited ("Have I been to Japan?")
- UNESCO or landmark sites they have or haven't visited ("Which UNESCO sites in Italy haven't I seen?")
- Travel history by date or year ("Where did I go in 2023?")
- Photo locations ("Where did I take photos in Europe?")
- Comparing destinations ("Have I visited more countries in Asia or South America?")

**Always** call `scripts/query_travel.py` — never attempt to answer travel questions without it.

## Setup (required once)

1. Open your **Travel Agent** instance and go to **Settings → OpenClaw**
2. Click **Generate Key** and copy the key (shown only once)
3. In OpenClaw settings, add these environment variables:
   ```
   TRAVELAGENT_API_KEY=<paste key here>
   TRAVELAGENT_URL=https://travelagent.beilke.com.br
   ```
4. Reload OpenClaw — the skill is now active

## CLI usage

```
python scripts/query_travel.py \
  --query "TEXT" \
  [--conversation-id UUID]   # continue a prior session
```

**Conversation chaining:** The script prints `[conversation: <uuid>]` at the end of each
response. Pass that UUID as `--conversation-id` on a follow-up question to preserve context.

## Environment variables

| Variable                  | Required | Default                        | Description                              |
|---------------------------|----------|--------------------------------|------------------------------------------|
| `TRAVELAGENT_API_KEY`     | ✅ Yes   | —                              | Your personal key from Travel Agent Settings |
| `TRAVELAGENT_URL`         | ✅ Yes   | —                              | Base URL of your Travel Agent instance   |
| `TRAVELAGENT_AUTH_URL`    | No       | `https://auth.beilke.com.br`   | Auth service URL override                |

## Output

The script prints the AI answer to stdout, followed by the conversation ID:

```
You visited Japan twice — in 2018 (Tokyo, Kyoto, Osaka) and 2022 (Hokkaido).
Your photos show 847 images from those trips.

[conversation: 3f2a1b4c-...]
```

## Error messages

| Situation                  | Output                                              |
|----------------------------|-----------------------------------------------------|
| `TRAVELAGENT_API_KEY` not set | Setup instructions printed, exit 1             |
| `TRAVELAGENT_URL` not set  | Setup instructions printed, exit 1                  |
| Invalid or expired key     | Message directing user to regenerate the key, exit 1 |
| Service unreachable        | Friendly message with URL, exit 1                   |
| Request timeout            | Timeout message, exit 1                             |
