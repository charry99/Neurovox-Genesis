import json
import random
import hashlib
import re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "collection_config.json"
ASSETS_DIR = ROOT / "assets"
OUTPUT_IMAGES = ROOT / "output" / "images"
OUTPUT_METADATA = ROOT / "output" / "metadata"

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def parse_trait_file(file_path):
    stem = file_path.stem
    match = re.match(r"^(.*?)(?:#(\d+))?$", stem)
    if match:
        trait_name = match.group(1).strip()
        weight = int(match.group(2)) if match.group(2) else 1
    else:
        trait_name = stem
        weight = 1
    return {"file": file_path, "name": trait_name, "weight": weight}

def load_layer_assets(config):
    layer_assets = {}
    for layer in config["layers"]:
        folder = ASSETS_DIR / layer
        if not folder.exists():
            if config.get("skip_if_missing_layer_folder", False):
                continue
            raise FileNotFoundError(f"Missing layer folder: {folder}")
        files = [p for p in folder.iterdir() if p.suffix.lower() == ".png"]
        if not files:
            raise FileNotFoundError(f"No PNG files found in: {folder}")
        layer_assets[layer] = [parse_trait_file(p) for p in files]
    return layer_assets

def weighted_choice(items):
    weights = [max(1, item["weight"]) for item in items]
    return random.choices(items, weights=weights, k=1)[0]

def violates_rules(selection, config):
    rules = config.get("rules", {}).get("block_combinations", [])
    for rule in rules:
        cond = rule.get("if", {})
        blocked = rule.get("then_not", {})
        cond_met = True
        for layer, values in cond.items():
            if selection.get(layer, {}).get("name") not in values:
                cond_met = False
                break
        if not cond_met:
            continue
        for layer, values in blocked.items():
            if selection.get(layer, {}).get("name") in values:
                return True
    return False

def build_selection(layer_assets, config, max_attempts=200):
    for _ in range(max_attempts):
        selection = {}
        for layer in config["layers"]:
            selection[layer] = weighted_choice(layer_assets[layer])
        if not violates_rules(selection, config):
            return selection
    raise RuntimeError("Could not find a valid trait combination after many attempts.")

def make_dna(selection, config):
    raw = "|".join(f"{layer}:{selection[layer]['name']}" for layer in config["layers"])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def compose_image(selection, config):
    width = config["image_width"]
    height = config["image_height"]
    bg = tuple(config.get("background_color", [0, 0, 0, 0]))
    canvas = Image.new("RGBA", (width, height), bg)
    for layer in config["layers"]:
        img = Image.open(selection[layer]["file"]).convert("RGBA")
        if img.size != (width, height):
            img = img.resize((width, height), Image.LANCZOS)
        canvas = Image.alpha_composite(canvas, img)
    return canvas

def save_metadata(edition, selection, config):
    attributes = [{"trait_type": layer, "value": selection[layer]["name"]} for layer in config["layers"]]
    data = {
        "name": f"{config['collection_name']} #{edition}",
        "description": config["description"],
        "image": f"{config['base_image_uri']}{edition}{config['image_extension']}",
        "edition": edition,
        "attributes": attributes
    }
    for k, v in config.get("extra_metadata", {}).items():
        data[k] = v
    with open(OUTPUT_METADATA / f"{edition}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def main():
    config = load_config()
    OUTPUT_IMAGES.mkdir(parents=True, exist_ok=True)
    OUTPUT_METADATA.mkdir(parents=True, exist_ok=True)
    layer_assets = load_layer_assets(config)

    edition_size = int(config["edition_size"])
    start_edition = int(config.get("start_edition", 1))
    editions = list(range(start_edition, start_edition + edition_size))
    if config.get("shuffle_outputs", True):
        random.shuffle(editions)

    used_dna = set()
    made = 0
    attempts = 0

    while made < edition_size:
        attempts += 1
        selection = build_selection(layer_assets, config)
        dna = make_dna(selection, config)
        if dna in used_dna:
            if attempts > edition_size * 100:
                raise RuntimeError("Too many duplicate attempts. Add more traits or reduce edition size.")
            continue

        used_dna.add(dna)
        edition = editions[made]
        image = compose_image(selection, config)
        image.save(OUTPUT_IMAGES / f"{edition}.png")
        save_metadata(edition, selection, config)
        made += 1

        if made % 50 == 0:
            print(f"Generated {made}/{edition_size}")

    print(f"Done. Generated {made} NFTs.")

if __name__ == "__main__":
    main()
