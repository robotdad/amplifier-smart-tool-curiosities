"""Run the deterministic save/retrieve/present path against supplied media."""

import argparse
import json
from pathlib import Path

from curiosities import lib
from curiosities.library.models import ManageRequest, SaveRequest, Source


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("--library", type=Path, required=True)
    args = parser.parse_args()
    receipt = lib.collect(
        SaveRequest(source=Source(location=args.source), collection="references", project="example-project"),
        args.library,
    )
    selection = lib.manage(ManageRequest(action="present", project="example-project"), args.library)
    print(json.dumps({"receipt": receipt.model_dump(mode="json"), "selection": selection}, indent=2))


if __name__ == "__main__":
    main()
