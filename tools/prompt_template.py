"""Shared prompt template and phrasal-verb loader for standalone image generation.

Flattens grouped slide JSON files (data/revised-json/batch_*.json) into individual
phrasal verb records so every phrasal verb gets its own standalone prompt and image.
"""

import glob
import json
import os
import re
from typing import Dict, List

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVISED_JSON_DIR = os.path.join(BASE_DIR, "data", "revised-json")
STANDALONE_IMG_DIR = os.path.join(BASE_DIR, "images", "phrasal-verbs")
PROMPTS_MANIFEST_PATH = os.path.join(BASE_DIR, "data", "phrasal-verb-prompts.json")

CHARACTER_CAST = [
    "a friendly young office worker (human)",
    "a clever red fox",
    "a college student with glasses (human)",
    "a curious tabby cat",
    "a traveler with a backpack (human)",
    "a cheerful golden retriever dog",
    "a warm-hearted chef in an apron (human)",
    "a wise round owl",
    "an energetic cyclist (human)",
    "a playful giant panda",
    "a thoughtful teacher (human)",
    "a bouncy white rabbit",
    "an expressive artist with a sketchbook (human)",
    "a gentle brown bear",
    "a busy commuter holding a coffee cup (human)",
    "a quirky tuxedo penguin",
    "a kind grandparent in a cozy sweater (human)",
    "a mischievous raccoon",
    "a determined runner in sportswear (human)",
    "a joyful river otter",
    "a cheerful shopkeeper (human)",
    "a cozy capybara",
    "a curious hiker with a map (human)",
    "a clever bushy-tailed squirrel",
    "a friendly doctor with a stethoscope (human)",
    "a friendly baby elephant",
    "a passionate musician with a guitar (human)",
    "a cheerful green frog",
    "a patient gardener with a watering can (human)",
    "a gentle spotted deer",
    "a playful schoolkid with a satchel (human)",
    "a tiny expressive hedgehog",
]

PROMPT_TEMPLATE = (
    'Revise the provided image to visually and unmistakably depict the specific '
    'figurative meaning of the phrasal verb: "{phrasal_verb}", which means "{definition}".\n\n'
    "1. Preserve Consistency & Character Variety: Keep the exact original art style, "
    "color palette, line weight, and lighting tone from the provided image, "
    "but replace the original octopus mascot with {character} as the main character.\n\n"
    '2. Depict the Meaning (Not the Literal Words): Modify the scene so a viewer can '
    'guess the meaning of "{phrasal_verb}" without reading any text.\n'
    "   - Facial Expressions & Body Language: Update the character's poses, eye contact, "
    'and emotions to reflect the exact psychological or physical state of "{definition}".\n'
    "   - Context & Props: Add, remove, or adjust subtle background elements or props "
    "that act as clear visual clues for the action.\n"
    "   - Focus & Composition: Keep the focal point centered on the key interaction "
    "or turning point of the action.\n\n"
    "3. Strict Constraints:\n"
    "   - Do NOT rely on a literal word-for-word translation of the verb and particle "
    "(e.g., avoid overly literal visual puns that obscure the actual meaning).\n"
    "   - Do NOT add any text, labels, speech bubbles, or watermarks to the image."
)


def strip_markdown_bold(text: str) -> str:
    """Remove **bold** markers from example sentences."""
    return re.sub(r"\*\*(.+?)\*\*", r"\1", str(text or "")).strip()


def slugify(text: str) -> str:
    """Convert a phrasal verb into a filesystem-safe ASCII slug."""
    s = str(text or "").lower().strip()
    s = s.replace("'", "").replace("’", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:48] or "phrase"


def format_definition(card: Dict) -> str:
    """Build a concise definition string from a card's synonym and Chinese gloss."""
    syn = (card.get("syn") or "").strip()
    zh = (card.get("zh") or "").strip()
    if syn and zh:
        return f"{syn} ({zh})"
    return syn or zh or card.get("phrase", "")


def pick_character(index: int) -> str:
    """Select a diverse human or animal character deterministically by 1-based index."""
    return CHARACTER_CAST[(max(1, index) - 1) % len(CHARACTER_CAST)]


def build_image_prompt(
    phrasal_verb: str,
    definition: str,
    example_sentence: str = "",
    character: str = "",
) -> str:
    """Construct the image-revision prompt for a single phrasal verb."""
    clean_verb = str(phrasal_verb or "").strip()
    clean_def = str(definition or "").strip()
    clean_char = str(character or CHARACTER_CAST[0]).strip()
    _ = strip_markdown_bold(example_sentence)
    return PROMPT_TEMPLATE.format(
        phrasal_verb=clean_verb,
        definition=clean_def,
        character=clean_char,
    )


def load_slides(src_dir: str = REVISED_JSON_DIR) -> Dict[int, Dict]:
    """Load unique slides keyed by slide number from batch_*.json files."""
    slides: Dict[int, Dict] = {}
    for path in sorted(glob.glob(os.path.join(src_dir, "batch_*.json"))):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        for slide in data:
            slides[int(slide["num"])] = slide
    return slides


def load_phrasal_verbs(src_dir: str = REVISED_JSON_DIR) -> List[Dict]:
    """Flatten all grouped slides into individual standalone phrasal verb records."""
    slides = load_slides(src_dir)
    records: List[Dict] = []
    index = 0

    for slide_num in sorted(slides):
        slide = slides[slide_num]
        word = (slide.get("word") or "").strip()
        ipa = (slide.get("ipa") or "").strip()
        hook = (slide.get("hook") or "").strip()

        for card_idx, card in enumerate(slide.get("cards", [])):
            index += 1
            phrase = (card.get("phrase") or "").strip()
            definition = format_definition(card)
            examples = card.get("examples") or []
            primary_ex = examples[0] if examples else {}
            example_en = strip_markdown_bold(primary_ex.get("en", ""))
            example_zh = (primary_ex.get("zh") or "").strip()

            slug = slugify(phrase)
            item_id = f"pv_{index:04d}_{slug}"
            character = pick_character(index)
            prompt = build_image_prompt(phrase, definition, example_en, character)

            records.append(
                {
                    "id": item_id,
                    "num": index,
                    "slide_num": slide_num,
                    "card_index": card_idx,
                    "word": word,
                    "ipa": ipa,
                    "hook": hook,
                    "phrase": phrase,
                    "pos": (card.get("pos") or "").strip(),
                    "zh": (card.get("zh") or "").strip(),
                    "syn": (card.get("syn") or "").strip(),
                    "definition": definition,
                    "character": character,
                    "emojis": (card.get("emojis") or "").strip(),
                    "caption": (card.get("caption") or "").strip(),
                    "example_en": example_en,
                    "example_zh": example_zh,
                    "examples": examples,
                    "image": f"images/phrasal-verbs/{item_id}.png",
                    "svg": f"images/phrasal-verbs/{item_id}.svg",
                    "original_slide": f"images/slides/slide_{slide_num:03d}.png",
                    "prompt": prompt,
                }
            )

    return records


def write_prompts_manifest(
    records: List[Dict], output_path: str = PROMPTS_MANIFEST_PATH
) -> str:
    """Write the per-phrasal-verb prompt manifest JSON file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    manifest = [
        {
            "id": r["id"],
            "num": r["num"],
            "slide_num": r["slide_num"],
            "word": r["word"],
            "phrase": r["phrase"],
            "definition": r["definition"],
            "character": r["character"],
            "example_sentence": r["example_en"],
            "image": r["image"],
            "svg": r["svg"],
            "original_slide": r["original_slide"],
            "prompt": r["prompt"],
        }
        for r in records
    ]
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    return output_path
