"""Build Curiosities with the unchanged, vendored Smart Tools theme."""

import importlib
from pathlib import Path
import runpy
import shutil
import sys
import xml.etree.ElementTree as ET


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    theme = root / "site/theme"
    sys.path.insert(0, str(theme))
    namespace = runpy.run_path(str(theme / "build.py"))
    namespace["PAGES"]["curiosities"] = {
        "name": "Curiosities",
        "repository": "amplifier-smart-tool-curiosities",
        "owner": "robotdad",
    }
    artwork = ET.parse(root / "site/assets/logo-cabinet.svg").getroot()
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    # Register the product mark without forking shared renderer or theme files.
    graphics = importlib.import_module("graphics")
    graphics.ARTWORK["curiosities"] = "".join(ET.tostring(child, encoding="unicode") for child in artwork)
    namespace["main"]()
    output = Path(sys.argv[sys.argv.index("--output") + 1]).resolve() if "--output" in sys.argv else root / "_site"
    page = output / "index.html"
    page.write_text(
        page.read_text(encoding="utf-8").replace(
            "</head>", '<link rel="stylesheet" href="./assets/product.css"></head>'
        ),
        encoding="utf-8",
    )
    shutil.copytree(root / "site/identity", output / "identity", dirs_exist_ok=True)


if __name__ == "__main__":
    main()
