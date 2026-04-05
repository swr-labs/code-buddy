"""
ASCII art and rendering for Code Buddy.

Each species has 3 mood variants: happy, sad, neglected.
Accessories are emoji injected based on level.
"""

LEVEL_ACCESSORIES = {
    1: "",
    2: "  🎀",
    3: "  🎩",
    4: "  👓",
    5: "  🌟",
    6: "  👑",
    7: "  ✨👑✨",
}

LEVEL_TITLES = {
    1: "Hatchling",
    2: "Curious",
    3: "Pioneer",
    4: "Companion",
    5: "Veteran",
    6: "Legend",
    7: "Mythic",
}

SPECIES_ART = {
    "cat": {
        "happy": r"""
   /\_____/\
  /  ^   ^  \
 ( ==  w  == )
  )  ~~~~~  (
 (  /     \  )
( ( |  V  | ) )
 (_) \___/ (_)
   /|     |\
  (_|     |_)
    \     /
     \___/""",

        "sad": r"""
   /\_____/\
  /  -   -  \
 ( == T_T == )
  )  .....  (
 (  /     \  )
( ( |  V  | ) )
 (_) \___/ (_)
   /|     |\
  (_|     |_)
    \     /
     \___/""",

        "neglected": r"""
   /\_____/\
  /  ;   ;  \
 ( == ;_; == )
  )  .......  (
 (  /     \   )
( ( | ... | ) )
 (_) \___/ (_)
   /|     |\
  (_|     |_)
    \     /
     \___/""",
    },

    "owl": {
        "happy": r"""
    ,-------,
   (  (O)(O) )
  (   / == \  )
  (  | " ^ " | )
  (   \ ~~~ /  )
  (   |_____|   )
   (  |     |  )
    ( |  V  | )
      |_____|
      /|   |\
    _/ |   | \_
   (_) |___| (_)""",

        "sad": r"""
    ,-------,
   (  (T)(T) )
  (   / == \  )
  (  | " v " | )
  (   \ ... /  )
  (   |_____|   )
   (  |     |  )
    ( |  V  | )
      |_____|
      /|   |\
    _/ |   | \_
   (_) |___| (_)""",

        "neglected": r"""
    ,-------,
   (  (;)(;) )
  (   / == \  )
  (  | " x " | )
  (   \ ___ /  )
  (   |_____|   )
   (  | zzz |  )
    ( |  V  | )
      |_____|
      /|   |\
    _/ |   | \_
   (_) |___| (_)""",
    },

    "dog": {
        "happy": r"""
    / \__
   (  ^  \___
   /   ^  ^  O
   |  (_____)
   \         \
    \_________\
     |  | |  |
     |  | |  |
    /|  | |  |\
   (_|  | |  |_)
      (_) (_)""",

        "sad": r"""
    / \__
   (  -  \___
   /   -  -  O
   |  (_____)
   \         \
    \_________\
     |  | |  |
     |  | |  |
    /|  | |  |\
   (_|  | |  |_)
      (_) (_)""",

        "neglected": r"""
    / \__
   (  ;  \___
   /   ;  ;  O
   |  (_____)
   \    ...   \
    \_________\
     |  | |  |
     |  | |  |
    /|  | |  |\
   (_|  | |  |_)
      (_) (_)""",
    },

    "crab": {
        "happy": r"""
  /\         /\
 /  \_______/  \
(  /  ^   ^  \  )
 \/  ( www )  \/
  \  /-----\  /
   \/       \/
   /  | | |  \
  /   | | |   \
 /    |_|_|    \
(_____|   |_____)
      |   |
     (_) (_)""",

        "sad": r"""
  /\         /\
 /  \_______/  \
(  /  -   -  \  )
 \/  ( ... )  \/
  \  /-----\  /
   \/       \/
   /  | | |  \
  /   | | |   \
 /    |_|_|    \
(_____|   |_____)
      |   |
     (_) (_)""",

        "neglected": r"""
  /\         /\
 /  \_______/  \
(  /  ;   ;  \  )
 \/  ( ___ )  \/
  \  /-----\  /
   \/  ...  \/
   /  | | |  \
  /   | | |   \
 /    |_|_|    \
(_____|   |_____)
      |   |
     (_) (_)""",
    },
}

MOOD_INTROS = {
    "happy": {
        "cat":      "is purring contentedly 😸",
        "owl":      "hoots with wisdom and joy 🦉",
        "dog":      "is wagging furiously 🐶",
        "crab":     "does a little sideways happy dance 🦀",
    },
    "sad": {
        "cat":      "looks a bit glum... 😿",
        "owl":      "sits quietly, not hooting much 🦉",
        "dog":      "has puppy eyes 🥺",
        "crab":     "is pinching the air sadly 🦀",
    },
    "neglected": {
        "cat":      "is deeply, dramatically disappointed in you 😾",
        "owl":      "stares at you with profound judgment 🦉",
        "dog":      "has given up waiting by the door 🐶",
        "crab":     "has retreated into shell and won't come out 🦀",
    },
}

STAT_EMOJIS = {
    "hunger":    ("🍖", "🪨"),
    "energy":    ("⚡", "💤"),
    "happiness": ("😊", "😶"),
}


def _stat_bar(value: int, width: int = 10) -> str:
    filled = round(value / 100 * width)
    return "[" + "█" * filled + "─" * (width - filled) + "]"


def get_mood(hunger: int, energy: int, happiness: int) -> str:
    if hunger < 10 or energy < 10 or happiness < 10:
        return "neglected"
    avg = (hunger + energy + happiness) / 3
    if avg >= 55:
        return "happy"
    if avg >= 28:
        return "sad"
    return "neglected"


def render_buddy(
    name: str,
    species: str,
    level: int,
    hunger: int,
    energy: int,
    happiness: int,
) -> str:
    mood = get_mood(hunger, energy, happiness)
    art = SPECIES_ART[species][mood]
    accessory = LEVEL_ACCESSORIES[level]
    title = LEVEL_TITLES[level]
    intro = MOOD_INTROS[mood][species]

    hunger_bar  = _stat_bar(hunger)
    energy_bar  = _stat_bar(energy)
    happy_bar   = _stat_bar(happiness)

    hunger_emoji  = STAT_EMOJIS["hunger"][0]    if hunger  >= 30 else STAT_EMOJIS["hunger"][1]
    energy_emoji  = STAT_EMOJIS["energy"][0]    if energy  >= 30 else STAT_EMOJIS["energy"][1]
    happy_emoji   = STAT_EMOJIS["happiness"][0] if happiness >= 30 else STAT_EMOJIS["happiness"][1]

    header = f"{accessory}" if accessory else ""
    lines = [
        "─" * 42,
        f"  {name}  |  Lv.{level} [{title}]{header}",
        f"  {intro}",
        "─" * 42,
        art,
        "",
        f"  hunger    {hunger_bar}  {hunger:3d}%  {hunger_emoji}",
        f"  energy    {energy_bar}  {energy:3d}%  {energy_emoji}",
        f"  happiness {happy_bar}  {happiness:3d}%  {happy_emoji}",
        "─" * 42,
    ]
    return "\n".join(lines)
