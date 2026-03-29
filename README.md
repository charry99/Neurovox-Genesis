# Premium Pro NFT Generator (Auto 1000 Render)

This is a Windows-friendly NFT generator system for layered PNG collections.

It supports:
- 1000 image generation out of the box
- weighted rarity
- uniqueness via DNA hashes
- optional incompatibility rules
- JSON metadata export
- preview sheet rendering
- easy Windows commands

## Folder structure

- `assets/` -> put your transparent PNG layers here
- `config/collection_config.json` -> collection settings
- `scripts/generate_nfts.py` -> main generator
- `scripts/make_preview_sheet.py` -> preview contact sheet
- `output/images/` -> generated PNGs
- `output/metadata/` -> generated JSON metadata

## Important asset naming

Each file inside a trait folder should follow this style:

`TraitName#weight.png`

Examples:
- `Blue Sky#40.png`
- `Dark Studio#25.png`
- `Gold Chain#5.png`
- `None#20.png`

If `#weight` is missing, the script uses weight `1`.

## Layer order

Background
Base
Head
Hair
Face
Top
Bottom
Shoes
Accessories

## Windows usage

Open terminal in the project folder, then run:

```powershell
python scripts\generate_nfts.py
```

If `python` does not work:

```powershell
py scripts\generate_nfts.py
```

To make a preview sheet:

```powershell
python scripts\make_preview_sheet.py
```

## Before generating

1. Put transparent PNGs into the `assets` folders.
2. Keep all images same size, for example 1024x1024.
3. Edit `config/collection_config.json` if needed.
4. Run generator.

## Notes

- This generator composes PNG layers. It does not render Blender scenes directly.
- For Blender workflow, render your traits as transparent PNGs first, then use this generator for mass output.
