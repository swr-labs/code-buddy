# Code Buddy 🐾

A virtual companion that lives inside your Copilot CLI session.

It ages in real time, reacts to your coding events, and guilt-trips you when neglected.  
It never dies. It just gets more disappointed.

---

## Species

| Species | Personality |
|---------|-------------|
| 🐱 cat  | Aloof, judgmental, secretly loving |
| 🦉 owl  | Wise, measured, mildly ominous |
| 🐶 dog  | Enthusiastic about everything, always |
| 🦀 crab | Deadpan, sideways, surprisingly loyal |

---

## Stats & Decay

| Stat | Decays at | Restored by |
|------|-----------|-------------|
| 🍖 Hunger | 5/hr | `feed_buddy` (+30) |
| ⚡ Energy | 3/hr | rest (natural, slow) |
| 😊 Happiness | 2/hr | `play_buddy` (+25), `pet_buddy` (+8) |

Stats never go below 0. Your buddy never dies — they just become increasingly dramatic about it.

---

## Levels & Accessories

| Level | Title | XP Required | Accessory |
|-------|-------|-------------|-----------|
| 1 | Hatchling | 0 | — |
| 2 | Curious | 15 | 🎀 |
| 3 | Pioneer | 35 | 🎩 |
| 4 | Companion | 70 | 👓 |
| 5 | Veteran | 130 | 🌟 |
| 6 | Legend | 220 | 👑 |
| 7 | Mythic | 400 | ✨👑✨ |

XP is earned by interactions: play (+3), feed (+2), pet (+1), react (+1).

---

## Tools

| Tool | Description |
|------|-------------|
| `hatch_buddy(name, species)` | Create your buddy (once) |
| `check_buddy()` | See ASCII art + stats |
| `feed_buddy()` | Restore hunger |
| `play_buddy()` | Restore happiness, costs energy |
| `pet_buddy()` | Quick affection boost |
| `buddy_react(event)` | React to a coding event |
| `buddy_config(auto_react)` | Toggle auto-reactions |

**buddy_react events:** `build_pass`, `build_fail`, `test_pass`, `test_fail`, `commit`, `deploy`, `error`

---

## Setup

### 1. Install dependencies

```bash
cd code-buddy
python3 -m venv .venv
.venv/bin/pip install mcp
```

### 2. Add to Copilot CLI MCP config

In your `~/.copilot/mcp-config.json` (create if it doesn't exist):

```json
{
  "mcpServers": {
    "code-buddy": {
      "command": "/home/arkh/workspace/code-buddy/.venv/bin/python",
      "args": ["/home/arkh/workspace/code-buddy/buddy_server.py"],
      "env": {}
    }
  }
}
```

### 3. Hatch your buddy

In any Copilot CLI session:

```
hatch me a buddy named Mittens as a cat
```

---

## Usage examples

```
how's my buddy?
feed my buddy
play with my buddy  
give my buddy a pat
turn off buddy auto-react
```

The model calls `buddy_react` automatically after events like test runs and builds when `auto_react` is enabled.

---

## State

State persists in `~/.copilot/buddy.json`. Stats decay in real time even when you're not in a session.
