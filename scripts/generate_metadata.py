import json
import os

TRAIT_PATH = os.path.join(os.path.dirname(__file__), "..", "output", "trait_combos.json")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output", "metadata")

def main():
    with open(TRAIT_PATH, "r", encoding="utf-8") as f:
        combos = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)

    for idx, combo in enumerate(combos, start=1):
        data = {
            "name": f"Voxel NFT #{idx}",
            "description": "A voxel NFT generated with the Blender voxel NFT system.",
            "image": f"./images/{idx}.png",
            "attributes": [
                {"trait_type": "Face", "value": combo["face"]},
                {"trait_type": "Hair", "value": combo["hair"]},
                {"trait_type": "Accessory", "value": combo["accessory"]},
            ],
        }
        with open(os.path.join(OUT_DIR, f"{idx}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    print(f"Generated {len(combos)} metadata files in {OUT_DIR}")

if __name__ == "__main__":
    main()
