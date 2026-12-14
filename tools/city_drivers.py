# SPDX-License-Identifier: MIT
"""Export the CityCart busts with the head from this repository.

blender -b --factory-startup --python-exit-code 1 -P tools/city_drivers.py -- /path/to/citycart

CityCart source, copyright (c) 2026 Yan, MIT.
https://github.com/idy/citycart/tree/eff58ef50b490654b2c6c31d30262caddeb23ffa
The library editions are provided under CC0. See SOURCES.md.
"""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("citycart", type=Path, help="CityCart checkout with Git LFS assets")
    parser.add_argument("--output", type=Path, default=ROOT / "characters")
    opts = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    scripts = opts.citycart.resolve() / "scripts/blender"
    if not (scripts / "collect_drivers.py").is_file():
        parser.error("Use the CityCart revision linked in this script.")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(scripts))
    from collect_drivers import build_gallery

    build_gallery(opts.output.resolve(), ROOT / "characters/shared-head/model.blend")


if __name__ == "__main__":
    main()
