# Manuscript source

The numbered Markdown files are the source sections for the White Line paper.
Begin with [`config.yaml`](config.yaml) for publication metadata, then
[`02_method.md`](02_method.md) and [`05_limits.md`](05_limits.md) for the
instrument boundary.

Render with the external `docxology/template` engine — cloned or located
anywhere on disk — using the qualified project name `working/white_line`; the
path-independent commands are in
[development guide](../development.md).
Do not edit files in `output/pdf/` or `output/web/` by hand.

## Clean-checkout figure prerequisite

Manuscript sections embed generated figures as
`../../output/figures/<name>.png`. `output/` is git-ignored, so a clean
checkout has no plate files until you build them. From the repository root,
run this exact command before previewing, rendering, or running a link audit:

```bash
uv run --locked python scripts/build_figures.py
```

The build requires `rsvg-convert` from librsvg on `PATH`. The expected
generated targets are declared in
[`data/generated_figures.json`](../../data/generated_figures.json);
`uv run --locked python scripts/check_docs_links.py` reports a missing
generated target with this build remedy instead of as an unexplained dead link.
Do not commit generated PNG/SVG files or `output/` artifacts.
The registry data contract is in [registry-contract.md](../registry-contract.md).

See the [manuscript contract](AGENTS.md), [documentation index](../README.md),
and [project README](../../README.md).
