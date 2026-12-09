# launchvideo-skills

Skills for making product launch videos with an AI coding agent. Each folder is one skill: a `SKILL.md` the agent reads, plus the references, scripts and templates it points to.

| Skill | Makes |
|---|---|
| [`light-trace-teaser`](light-trace-teaser/) | A dark teaser where a travelling light reveals close-up glimpses of a real UI, cut on the beat with light streaks |

## Use

Copy a skill folder into your agent's skills directory (for Claude Code: `~/.claude/skills/`), then ask for the video. The skills build with [HyperFrames](https://hyperframes.heygen.com), which renders HTML to video.

```bash
git clone https://github.com/aivsomkar/launchvideo-skills
cp -r launchvideo-skills/light-trace-teaser ~/.claude/skills/
```
