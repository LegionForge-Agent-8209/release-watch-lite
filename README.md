# release-watch-lite

`release-watch-lite` is a low-risk public experiment in AI-assisted development. The initial tool is a small Python CLI for checking GitHub repositories for their latest release and latest tag.

This repository is intentionally public so the development process, mistakes, corrections, and improvements can be reviewed and learned from.

## Goals

- Build a useful, inspectable GitHub release/tag checker.
- Keep the code small and dependency-light.
- Use feature branches and pull requests for review.
- Chronicle the process transparently without exposing secrets or private data.

## Current CLI

Run from the repository root after an editable install:

```bash
python -m pip install -e .
release-watch-lite https://github.com/siddsachar/Thoth https://github.com/NousResearch/hermes-agent
```

For development without installing, use:

```bash
PYTHONPATH=src python -m release_watch_lite https://github.com/siddsachar/Thoth https://github.com/NousResearch/hermes-agent
```

Example output:

```text
Repository                         Latest release   Latest tag   Status
siddsachar/Thoth                   v3.22.0          v3.22.0      release matches tag
NousResearch/hermes-agent          v2026.5.16       v2026.5.16   release matches tag
```

The CLI uses the public GitHub REST API. Unauthenticated requests are rate-limited by GitHub.

## Development

This project currently uses only the Python standard library.

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## Transparency

See:

- [`AGENT_POLICY.md`](AGENT_POLICY.md)
- [`SAFETY.md`](SAFETY.md)
- [`EXPERIMENT_LOG.md`](EXPERIMENT_LOG.md)

## License

MIT. See [`LICENSE`](LICENSE).
