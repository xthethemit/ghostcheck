# GhostCheck

**Is this bug bounty program actually fileable and payable — or is it a ghost?**

GhostCheck is a web app for solo bug bounty hunters. Paste a program URL and,
in under a minute, get a dated, sourced verdict on whether a proven finding
could actually be filed and paid there — before you spend days digging.

Built for the [Fireworks Ultra-fast Buildathon](https://ultra-fast-buildathon.fireworks.ai/)
(14–20 December 2026), Indie track, solo, Fireworks Nexus **open-weight only**.

## The problem

Hunters routinely burn days on programs whose reporting channel is dead:
no MX record on the contact domain, `security@` bouncing, no intake form,
no written safe harbor. A proven finding in such a program cannot be filed
at all. GhostCheck checks that first.

## What it checks

1. **Live channel** — MX records for the contact domain, `security.txt`,
   intake form presence, recent program activity.
2. **Written permission** — in-scope assets and safe-harbor language,
   quoted verbatim from the policy page.
3. **Economics** — reward table, public payout evidence, and
   pay-to-submit / stake / deposit markers.

## Verdicts

- **ELIGIBLE** — live channel, written scope and safe harbor, no capital gate.
- **CONDITIONALLY ELIGIBLE** — fileable, but a check is missing or unclear
  (for example, no written safe harbor caps the verdict here).
- **GHOST** — dead reporting channel, or a pay-to-submit gate.

Every check carries a timestamp and a source URL. The report downloads as
Markdown. All fetching is passive and read-only, limited to the program's
own public pages.

## Status

Day 2 (15 December 2026): working core shipped — `src/ghostcheck.py`
(stdlib-only web app + CLI) checks MX, security.txt, reporting contact,
written safe harbor/scope, reward markers and pay-to-submit gates, and
returns a dated, sourced ELIGIBLE / CONDITIONALLY ELIGIBLE / GHOST verdict.
Verified live against a real program page and by `tests/` (3 tests).
Nexus Pass (7 days Nexus Pro) arrived 15 Dec; redeem + Nexus-built
iterations and redacted usage proof follow in `docs/`.

Run it: `python3 src/ghostcheck.py` then open http://localhost:8787
or `python3 src/ghostcheck.py --check https://example.com/bounty`

## Disclosure

- Concept comes from our own bug-bounty experience (dead-channel programs
  where proven findings could not be filed). No code is copied from any
  prior project; this repository is written fresh during the build period.
- AI coding assistance via Fireworks Nexus will be disclosed here and in
  the submission, with the model option used.

## Layout

- `src/` — frontend and backend
- `tests/` — fixtures for the three demo cases (healthy / ghost / pay-to-submit)
- `docs/` — Nexus usage proof (redacted) and build notes
