# Curiosities website

This is a static tool page using the Amplifier Smart Tools family theme v0.3.0,
vendored unchanged from microsoft/amplifier-smart-tools at
98e98035320b69f8f25c2808e238ab7ff4ca6dff. The theme is MIT licensed; its font licenses
are included. Product content lives in site.yaml, original artwork in assets/, and
three proposed SVG identities in identity/. No personal reference media is used.

Build from the repository root with Python 3.13+:

```sh
python -m pip install -r site/requirements.txt
python site/build.py
python -m http.server 8786 --directory _site --bind 127.0.0.1
```

The product build wrapper registers Curiosities and its selected cabinet mark
without modifying the shared renderer or family registry. It also copies the identity
review to /identity/. The public page does not link to the identity review.
Product CSS improves the contrast of explanatory text in the shared dark steps band.
Open http://127.0.0.1:8786/ and http://127.0.0.1:8786/identity/ to review them.
Generated output belongs in ignored _site/.

To synchronize the theme, run the upstream site/sync_theme.py against this checkout,
review its changes, and rebuild through site/build.py. Vendored theme code is excluded
from this product's formatter and type checker so it stays an exact upstream copy.

## Publishing

The Website workflow builds relevant pull requests and pushes, then deploys main
updates to GitHub Pages. Enable Pages with GitHub Actions as the source. The site
uses Microsoft overview/catalog links; individual tool links keep their own owners.
The installation prompt and documentation links use main, which carries the tool
implementation and site together.

The user approved public repository visibility and site publication on 2026-12-05.
Site URL: https://robotdad.github.io/amplifier-smart-tool-curiosities/.
The prior private-repository Pages restriction and deployment evidence are recorded
in docs/WORK-RECORD.md.

## Artwork and identity

The reference-desk SVG is an original illustration, labeled as such on the page.
The three editable logo proposals are cabinet, aperture, and threads. Cabinet is
selected for now. Preview them in identity/index.html or
identity/logo-directions.svg. No generated raster image service was used.
