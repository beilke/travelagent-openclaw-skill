# Travel Agent skill for OpenClaw

Ask [OpenClaw](https://openclaw.ai) about your travels. The answers come from the places and dates of your own photos in
[Travel Agent](https://travelagent.beilke.com.br).

- "Have I been to Japan?"
- "Where did I go in 2023?"
- "Which UNESCO sites in Italy haven't I seen?"
- "How many countries have I visited?"

[SKILL.md](SKILL.md) has the options, the rules for the assistant and the settings.

## Install

You need Python 3.9 or newer, no other packages, and an account at [Travel Agent](https://travelagent.beilke.com.br).

```sh
openclaw skills install git:beilke/travelagent-openclaw-skill
```

Or clone it into the skills folder of your OpenClaw; the folder must be named `travelagent`:

```sh
git clone https://github.com/beilke/travelagent-openclaw-skill travelagent
```

Then follow [Setup](SKILL.md#setup) and look at the result with `openclaw skills check`.
The settings in `openclaw.json` do not reach a sandboxed agent, see
[Skills config](https://docs.openclaw.ai/tools/skills-config).

## Update

- Installed with `openclaw`: run the install command again with `--force`. `openclaw skills update` does not
  cover skills from git.
- Cloned: `git pull` in the folder of the skill.

## How it works

1. `POST /api/openclaw/skill/authenticate` at Accounts: your key becomes a sign-in that is valid for one hour.
2. `POST /api/skill/query` at Travel Agent: the question, answered from your own photos.

The key is read from the environment and sent only to the sign-in address. The script uses https only and follows
no redirects, so the key and the sign-in cannot end up at another address.

## Problems

| Message | What to do |
| --- | --- |
| `..._API_KEY is not set` | Follow [Setup](SKILL.md#setup) |
| `The key in ... is wrong or no longer valid` | Create a new key and set it in both skills, KiPlaylist and Travel Agent |
| `You have used all AI tokens of your plan` | They renew with your next billing period |
| `Your account has no access to Travel Agent` | Sign in to Travel Agent once and check your plan |

## Development

```sh
python3 -m unittest discover -s tests
```

The tests use a fake app on your computer: no network, no key. `scripts/app_client.py` and `tests/fake_app.py` are
the same in [kiplaylist-openclaw-skill](https://github.com/beilke/kiplaylist-openclaw-skill): change them in both.

## License

MIT, see [LICENSE](LICENSE)
