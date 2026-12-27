# Shape Display

[Explore the mechanism in 3D](https://sander-van-damme.github.io/project-shape-display/) · [All designs](https://sander-van-damme.github.io/project-shape-display/#Designs) · [Print packages](https://sander-van-damme.github.io/project-shape-display/#Print%20packs)

A physical terrain display for tabletop games. Five pin pitches fit a 25.4 mm square. The current question is whether one reversible motor can move selected pins while their neighbors hold position.

[DES-010](designs/DES-010-central-motor-selectable-cone-bank/DES-010-central-motor-selectable-cone-bank.md) describes the 2 × 2 cone bank. [E-301](experiments/E-301/E-301-pico-w-motorcontroller.md) records the single-pin demonstration. The shared drive still needs a physical test.

| Directory | Contents |
| --- | --- |
| [project](project) | Mission and design criteria |
| [designs](designs) | Integrated designs with their calculations and source |
| [experiments](experiments) | One folder per experiment, including its working files |
| [owner-print-tests](owner-print-tests) | Dated print releases, instructions and results |
| [knowledge](knowledge) | Mechanisms, principles, questions, candidates and decisions |
| [tools](tools) | Shared checks and fabrication tools |
| [website](website) | Pages generator and interactive viewer |

Use `./repo find clutch`, `./repo get E-301` or `./repo refs DES-009` to navigate. Run `./repo check` and `python3 tools/check-library.py` before committing. The [pre-migration snapshot](https://github.com/sander-van-damme/project-shape-display/tree/b403d801ad346805fb8e5bcb14ca7ff7d7742922) preserves the old layout for historical Git comparisons and source hashes.

## Adding work

Use `./repo new E "test name" --on DES-010` or `./repo new DES "design name" --on DES-010`. Keep the ID-bearing Markdown file and its source together. `./repo finish E-ID` marks an experiment complete and keeps its files. Exactly one design should have active status. Link a dated print package to its records with a `related.json` array of IDs beside `test.md`. Optional `display.json` in a design or experiment folder supplies a short title, summary and evidence note. Motion studies use reviewed CAD transforms in [viewer.js](website/src/viewer.js).

## Website

Install Python 3.12 with NumPy and Pillow, and Node 22.12 or newer. From `website/` run `npm ci` and `npm run build`. Serve `dist/` locally with `python3 -m http.server 4181 -d dist`, then use `CHROMIUM=/path/to/chromium npm test` in another terminal. Use `npm run dev` for frontend changes. Restart after changing records or assets. The generator uses Git-tracked paths, so stage new files before building.

The Pages workflow builds pull requests and publishes main. The catalogue links every STL to its original context and stores identical downloads once. Screenshots, thumbnails and ideal motion are explanatory aids. Follow the dated package for readiness, assembly and printer settings.
