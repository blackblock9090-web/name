"""Add the level-two and level-three smithing upgrades to the published 0.2.0 JAR."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image


BASE_SHA256 = "c552968a9f7498abdcbb8b458fb6e26c910b39eaac410d60c7ff6005a4670c69"
MOD_CLASS = "dev/ghostapartment/GhostApartment.class"
ASSETS = "assets/ghost_apartment"
RECIPES = "data/ghost_apartment/recipes"
TOOLS = Path(__file__).resolve().parent


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def texture_bytes(path):
    with Image.open(path) as source:
        if source.format != "PNG" or source.width != source.height:
            raise ValueError(f"Expected a square PNG texture: {path}")
        texture = source.convert("RGBA").resize((64, 64), Image.Resampling.NEAREST)
        encoded = io.BytesIO()
        texture.save(encoded, format="PNG")
        return encoded.getvalue()


def build(args):
    if hashlib.sha256(args.base.read_bytes()).hexdigest() != BASE_SHA256:
        raise ValueError("Use the published Ghost Apartment 0.2.0 JAR from this repository.")
    if args.output.resolve() == args.base.resolve():
        raise ValueError("Choose a separate path for the updated JAR.")

    with tempfile.TemporaryDirectory(dir=args.output.parent) as temporary, ZipFile(args.base) as original:
        workdir = Path(temporary)
        class_file = workdir / "GhostApartment.class"
        class_file.write_bytes(original.read(MOD_CLASS))
        subprocess.run(
            ["java", "-cp", args.asm_classpath, str(TOOLS / "AddUpgradeTemplates.java"), str(class_file)],
            check=True,
        )
        replacements = {MOD_CLASS: class_file.read_bytes()}
        langs = {
            lang: json.loads(original.read(f"{ASSETS}/lang/{lang}.json"))
            for lang in ("en_us", "ko_kr")
        }
        for level, variant, color, artwork in (
            (2, "double_x", args.double_x_color, args.level_two),
            (3, "z", args.z_color, args.level_three),
        ):
            template = f"ghost_ball_upgrade_template_{level}"
            result = f"ghost_ball_{variant}_{color}"
            model = f"{ASSETS}/models/item/{template}.json"
            existing_result_model = f"{ASSETS}/models/item/{result}.json"
            if existing_result_model not in original.namelist():
                raise ValueError(f"Upgrade result missing from 0.2.0: {result}")
            replacements[model] = json_bytes({
                "parent": "minecraft:item/generated",
                "textures": {"layer0": f"ghost_apartment:item/{template}"},
            })
            replacements[f"{ASSETS}/textures/item/{template}.png"] = texture_bytes(artwork)
            replacements[f"{RECIPES}/ghost_ball_{variant}.json"] = json_bytes({
                "type": "minecraft:smithing_transform",
                "template": {"item": f"ghost_apartment:{template}"},
                "base": {"item": "ghost_apartment:ghost_ball_x"},
                "addition": {"item": "ghost_apartment:ghost_stone"},
                "result": {"item": f"ghost_apartment:{result}"},
            })
            key = f"item.ghost_apartment.{template}"
            langs["en_us"][key] = f"Level {level} Ghost Ball Upgrade Template"
            langs["ko_kr"][key] = f"레벨{level} 고스트볼 강화 형판"
        for lang, entries in langs.items():
            replacements[f"{ASSETS}/lang/{lang}.json"] = json_bytes(entries)

        pending = workdir / "updated.jar"
        with ZipFile(pending, "w", ZIP_DEFLATED) as output:
            for member in original.infolist():
                if member.filename not in replacements:
                    output.writestr(member, original.read(member))
            for path, data in replacements.items():
                output.writestr(path, data)
        pending.replace(args.output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True, help="Original 0.2.0 JAR")
    parser.add_argument("--output", type=Path, required=True, help="Updated JAR path")
    parser.add_argument("--level-two", type=Path, required=True, help="Double X template PNG")
    parser.add_argument("--level-three", type=Path, required=True, help="Z template PNG")
    parser.add_argument("--double-x-color", choices=("blue", "red"), required=True)
    parser.add_argument("--z-color", choices=("blue", "red"), required=True)
    parser.add_argument("--asm-classpath", required=True, help=f"Paths to ASM and ASM Tree JARs separated by {os.pathsep!r}")
    args = parser.parse_args()
    try:
        build(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
