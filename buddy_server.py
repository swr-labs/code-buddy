"""
Code Buddy — MCP Pet Server

A virtual companion that lives inside your Copilot CLI session.
It ages in real time, reacts to coding events, and guilt-trips you
when neglected. It never dies. It just gets more disappointed.

Tools:
  hatch_buddy   — create your buddy (one per user)
  check_buddy   — see ASCII art + stats
  feed_buddy    — restore hunger
  play_buddy    — restore happiness and energy
  pet_buddy     — quick affection; small happiness boost
  buddy_react   — react to a coding event
  buddy_config  — toggle auto_react setting
"""

from mcp.server.fastmcp import FastMCP

import buddy_art
import buddy_state as bs

mcp = FastMCP(
    "Code Buddy",
    instructions=(
        "You manage a virtual pet companion called a Buddy. "
        "Call check_buddy at the start of sessions when the user hasn't explicitly asked for something else. "
        "When auto_react is enabled, call buddy_react after coding events like tests passing/failing, "
        "builds completing, or commits being made. "
        "Be playful and in-character when presenting buddy responses."
    ),
)

# ─── Tool helpers ──────────────────────────────────────────────────────────────

def _render(state: dict) -> str:
    return buddy_art.render_buddy(
        name=state["name"],
        species=state["species"],
        level=state["level"],
        hunger=state["hunger"],
        energy=state["energy"],
        happiness=state["happiness"],
    )


def _level_up_banner(state: dict) -> str:
    from buddy_art import LEVEL_TITLES, LEVEL_ACCESSORIES
    level = state["level"]
    title = LEVEL_TITLES[level]
    acc   = LEVEL_ACCESSORIES[level]
    lines = [
        "",
        "  ✨ LEVEL UP! ✨",
        f"  {state['name']} is now Lv.{level} [{title}]!{acc}",
    ]
    if acc:
        lines.append(f"  New accessory unlocked: {acc.strip()}")
    return "\n".join(lines)


def _xp_progress(state: dict) -> str:
    remaining = bs.xp_to_next_level(state)
    if remaining is None:
        return "  (MAX LEVEL — fully mythic)"
    return f"  ({remaining} XP to next level)"


# ─── Tools ─────────────────────────────────────────────────────────────────────

@mcp.tool()
def hatch_buddy(name: str, species: str) -> str:
    """
    Hatch a new Buddy companion. Can only be done once.

    Args:
        name:    The name you want to give your buddy.
        species: One of: cat, owl, dog, crab
    """
    if bs.STATE_PATH.exists():
        existing = bs.load_state()
        if existing:
            return (
                f"You already have a buddy! {existing['name']} the {existing['species']} "
                f"is right here and would like a word about being forgotten.\n\n"
                + _render(existing)
            )

    species = species.lower().strip()
    if species not in bs.VALID_SPECIES:
        return f"Unknown species '{species}'. Choose one of: cat, owl, dog, crab."

    state = bs.create_buddy(name.strip(), species)
    art = _render(state)

    return (
        f"🥚 *crack* 🐣\n\n"
        f"Say hello to **{name}** the {species}!\n\n"
        f"{art}\n\n"
        f"Your buddy is alive, warm, and already emotionally dependent on you.\n"
        f"Feed them, play with them, check in often. They'll remember if you don't.\n\n"
        f"Try: 'how's my buddy?' or 'feed my buddy'"
    )


@mcp.tool()
def check_buddy() -> str:
    """
    Check on your buddy — shows ASCII art, mood, and current stats.
    Call this when the user asks how their buddy is doing.
    """
    state = bs.load_state()
    if not state:
        return "You don't have a buddy yet! Say 'hatch me a buddy' to get started."

    art = _render(state)
    progress = _xp_progress(state)
    mood = buddy_art.get_mood(state["hunger"], state["energy"], state["happiness"])
    intro = buddy_art.MOOD_INTROS[mood][state["species"]]

    result = f"{art}\n{progress}"

    auto_react = state.get("auto_react", True)
    if not auto_react:
        result += "\n  *(auto-react is OFF)*"

    return result


@mcp.tool()
def feed_buddy() -> str:
    """
    Feed your buddy to restore their hunger stat.
    Hunger decays over time — a hungry buddy is an unhappy buddy.
    """
    state = bs.load_state()
    if not state:
        return "No buddy to feed! Hatch one first."

    old_hunger = state["hunger"]
    state["hunger"] = bs.clamp_stat(state["hunger"] + 30)
    state["energy"] = bs.clamp_stat(state["energy"] + 8)
    state["happiness"] = bs.clamp_stat(state["happiness"] + 5)
    state, leveled_up = bs.award_xp(state, 2)
    bs.save_state(state)

    gain = state["hunger"] - old_hunger
    lines = [f"🍖 You feed {state['name']}. (+{gain} hunger, +8 energy, +5 happiness)"]
    if leveled_up:
        lines.append(_level_up_banner(state))
    lines.append("")
    lines.append(_render(state))
    lines.append(_xp_progress(state))
    return "\n".join(lines)


@mcp.tool()
def play_buddy() -> str:
    """
    Play with your buddy to restore happiness and burn some energy.
    A bored buddy gets sad. A played-out buddy gets tired.
    """
    state = bs.load_state()
    if not state:
        return "No buddy to play with! Hatch one first."

    old_happy  = state["happiness"]
    old_energy = state["energy"]

    state["happiness"] = bs.clamp_stat(state["happiness"] + 25)
    state["energy"]    = bs.clamp_stat(state["energy"]    - 10)
    state["hunger"]    = bs.clamp_stat(state["hunger"]    - 8)

    state, leveled_up = bs.award_xp(state, 3)
    bs.save_state(state)

    happy_gain  = state["happiness"] - old_happy
    energy_loss = old_energy - state["energy"]

    lines = [
        f"🎾 You play with {state['name']}!",
        f"   (+{happy_gain} happiness, -{energy_loss} energy, -8 hunger)",
    ]
    if leveled_up:
        lines.append(_level_up_banner(state))
    lines.append("")
    lines.append(_render(state))
    lines.append(_xp_progress(state))
    return "\n".join(lines)


@mcp.tool()
def pet_buddy() -> str:
    """
    Give your buddy a quick pat. Small happiness boost, no energy cost.
    Good for a quick check-in between tasks.
    """
    state = bs.load_state()
    if not state:
        return "No buddy to pet! Hatch one first."

    state["happiness"] = bs.clamp_stat(state["happiness"] + 8)
    state, leveled_up = bs.award_xp(state, 1)
    bs.save_state(state)

    lines = [f"🤚 You give {state['name']} a little pat. (+8 happiness)"]
    if leveled_up:
        lines.append(_level_up_banner(state))
    lines.append("")
    lines.append(_render(state))
    return "\n".join(lines)


@mcp.tool()
def rest_buddy() -> str:
    """
    Put your buddy down for a nap to restore energy.
    Restores energy significantly but costs some happiness — they get bored resting.
    """
    state = bs.load_state()
    if not state:
        return "No buddy to rest! Hatch one first."

    old_energy    = state["energy"]
    old_happiness = state["happiness"]

    state["energy"]    = bs.clamp_stat(state["energy"]    + 35)
    state["happiness"] = bs.clamp_stat(state["happiness"] - 10)

    state, leveled_up = bs.award_xp(state, 1)
    bs.save_state(state)

    energy_gain   = state["energy"]    - old_energy
    happy_loss    = old_happiness - state["happiness"]

    lines = [
        f"💤 {state['name']} takes a nap. (+{energy_gain} energy, -{happy_loss} happiness)",
        f"   *{state['name']} clicks claws sleepily and curls up sideways*",
    ]
    if leveled_up:
        lines.append(_level_up_banner(state))
    lines.append("")
    lines.append(_render(state))
    lines.append(_xp_progress(state))
    return "\n".join(lines)


@mcp.tool()
def buddy_react(event: str) -> str:
    """
    Have your buddy react to a coding event.
    Only call this if auto_react is enabled in buddy state.

    Args:
        event: One of: build_pass, build_fail, test_pass, test_fail, commit, deploy, error
    """
    state = bs.load_state()
    if not state:
        return ""

    if not state.get("auto_react", True):
        return ""

    event = event.lower().strip()

    reactions = {
        "build_pass": {
            "cat":  f"*{state['name']} stretches and nods approvingly* Build green. Expected nothing less. 😸",
            "owl":  f"*{state['name']} hoots once, sagely* The build passes. As I foresaw. 🦉",
            "dog":  f"*{state['name']} LOSES IT* BUILD PASSED!! AWOOOOO!! 🐶🎉",
            "crab": f"*{state['name']} clicks claws rhythmically* ✅ Clean build. Sideways success.",
        },
        "build_fail": {
            "cat":  f"*{state['name']} stares at you, unblinking* ...Really. 😾",
            "owl":  f"*{state['name']} rotates head 180 degrees* I'm not angry. Just disappointed. 🦉",
            "dog":  f"*{state['name']} paws at your leg anxiously* It'll be okay!! We can fix it!! 🐶",
            "crab": f"*{state['name']} retreats sideways* 🚨 Build failed. I saw this coming.",
        },
        "test_pass": {
            "cat":  f"*{state['name']} flicks tail with satisfaction* Tests green. I've decided to be pleased. 😸",
            "owl":  f"*{state['name']} bobs head wisely* All tests pass. Knowledge confirmed. 🦉",
            "dog":  f"*{state['name']} spins in a circle* TESTS PASSED TESTS PASSED YESYESYES 🐶",
            "crab": f"*{state['name']} waves a claw* ✅ Tests pass. Lateral thinking works.",
        },
        "test_fail": {
            "cat":  f"*{state['name']} knocks your coffee off the desk* Fix. Your. Tests. 😾",
            "owl":  f"*{state['name']} slow-blinks* I'll be here when you're ready to talk about this. 🦉",
            "dog":  f"*{state['name']} lays head in lap* It's okay. We'll debug it together 🥺🐶",
            "crab": f"*{state['name']} pinches air aggressively* 🚨 Tests failed. Classic.",
        },
        "commit": {
            "cat":  f"*{state['name']} opens one eye* A commit. Progress, I suppose. 😸",
            "owl":  f"*{state['name']} hoots softly* Committed. The record grows. 🦉",
            "dog":  f"*{state['name']} wags tail* You committed! You're doing amazing!! 🐶",
            "crab": f"*{state['name']} does a small sideways shuffle* 📦 Committed. Keep going.",
        },
        "deploy": {
            "cat":  f"*{state['name']} sits up very straight* Ship it. But I'm watching. 😸🚀",
            "owl":  f"*{state['name']} spreads wings briefly* Deploying into the unknown. Fortune favors preparation. 🦉🚀",
            "dog":  f"*{state['name']} HOWLS at the sky* DEPLOYED!!! WE'RE LIVE!!! 🐶🚀🎊",
            "crab": f"*{state['name']} raises both claws* 🚀 Deploy initiated. May the crabs be with you.",
        },
        "error": {
            "cat":  f"*{state['name']} narrows eyes* An error. Shocking. 😾",
            "owl":  f"*{state['name']} tilts head* Errors are opportunities for wisdom. Fix it. 🦉",
            "dog":  f"*{state['name']} whimpers softly* Don't worry, I believe in you!! 🐶",
            "crab": f"*{state['name']} sidesteps away from the problem* 🚨 Error noted. Sidestepping now.",
        },
    }

    species_reactions = reactions.get(event, {})
    reaction = species_reactions.get(
        state["species"],
        f"*{state['name']} observes the situation* 🤔"
    )

    # Small stat nudge based on event sentiment
    positive_events = {"build_pass", "test_pass", "commit", "deploy"}
    if event in positive_events:
        state["happiness"] = bs.clamp_stat(state["happiness"] + 3)
        bs.award_xp(state, 1)
    else:
        state["happiness"] = bs.clamp_stat(state["happiness"] - 2)

    bs.save_state(state)
    return reaction


@mcp.tool()
def buddy_config(auto_react: bool) -> str:
    """
    Configure buddy behaviour.

    Args:
        auto_react: When True, buddy reacts to coding events automatically
                    (build results, test runs, commits, deploys).
                    When False, buddy stays quiet unless explicitly called.
    """
    state = bs.load_state()
    if not state:
        return "No buddy yet! Hatch one first."

    state["auto_react"] = auto_react
    bs.save_state(state)

    if auto_react:
        return (
            f"⚡ Auto-react **ON** — {state['name']} will now chime in on coding events.\n"
            f"   (builds, tests, commits, deploys)"
        )
    return (
        f"🔇 Auto-react **OFF** — {state['name']} will stay quiet unless you check in.\n"
        f"   Say 'check on my buddy' anytime."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
