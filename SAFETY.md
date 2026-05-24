# Safety Notes

This repository is a public, low-risk autonomous-development pilot.

## Credential handling

- Do not commit personal access tokens, passwords, cookies, SSH private keys, `.env` files, or credential caches.
- GitHub authentication for the pilot uses a fine-grained PAT limited to this repository.
- Local Git credentials may be cached temporarily in memory for supervised development sessions.
- If a token is exposed, revoke it immediately and create a replacement.

## Repository scope

The agent should only modify files in this repository unless JP explicitly approves otherwise.

## Network behavior

The CLI calls the public GitHub REST API endpoints for releases and tags. Tests should mock network calls and should not require live GitHub access.

## Public transparency

The repository is public so the process can be examined. Transparency should not include secrets, private local paths beyond harmless project paths, or unrelated personal data.
