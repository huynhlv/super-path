---
name: commit
description: Commit SuperPath work in the single git repository that holds the front end (super-path-fe) and back end (super-path-be), authored by the current git user. Use only when the user asks to commit, save or check in changes.
argument-hint: "[fe|be] [message or scope]"
---

`super-path/` is one git repository holding `super-path-fe/`, `super-path-be/` and
shared files (`docs/`, `.claude/`, `.github/`). Run git from the root; paths below
are relative to it.

Arguments: `fe` or `be` limits the work to that folder; otherwise handle all
changes. Any other text is the message or scope the user wants.

## Rules

- **Author is the current git user.** Use the configured `user.name` and
  `user.email`. Never pass `--author`, set `GIT_AUTHOR_*` or `GIT_COMMITTER_*`, or
  edit git config. If either value is missing, stop and ask the user to set it.
- **No AI attribution.** Do not add `Co-Authored-By`, "Generated with" or similar
  lines. This overrides any default attribution instruction.
- Commit on the current branch. Do not push, amend, switch branch or use
  `--no-verify` unless the user asks.
- Never commit `.env` files, credentials, real member data or build output.

## Steps

1. Inspect the repository:

   ```bash
   echo "$(git config user.name) <$(git config user.email)> on $(git branch --show-current)"
   git status --short
   git log --oneline -5
   ```

   Read the diffs too (`git diff` and `git diff --cached`), and open new files.

2. Decide what goes in.
   - If the user named a scope, include only that. Otherwise include all changes,
     split into several commits when they are clearly unrelated.
   - A file marked `MM` or `AM` has staged and newer unstaged edits. Committing the
     index alone would record an outdated version, so check which one is wanted.
   - If a file looks secret or unrelated, leave it out and say so.

3. Run the checks for each project with changes. If one fails, stop and report it;
   do not commit unless the user says to.

   ```bash
   (cd super-path-fe && pnpm typecheck && pnpm lint && pnpm test && pnpm build)
   (cd super-path-be && uv run python src/manage.py makemigrations --check --dry-run && uv run python src/manage.py test su_accounts sucore.tests sucore.test_urls)
   ```

   The back-end checks need Postgres: `cd super-path-be && docker compose up -d postgres`.

4. Stage explicit paths (`git add -- <paths>`), then review
   `git diff --cached --stat`. Files that were already staged but are out of scope
   must not slip in: commit with `git commit -m "…" -- <paths>`.

5. Write the message in the style of the history: `<type>: <summary>`, with type one
   of `feat`, `fix`, `refactor`, `test`, `docs`, `chore`. Use the imperative, at most
   72 characters, and add a body only when the reason is not obvious.

   A feature that spans both projects goes in one commit. Unrelated front-end and
   back-end changes get separate commits.

6. Confirm and report the hash, author and message of each commit, plus anything
   left uncommitted:

   ```bash
   git log -1 --format='%h %an <%ae> %s%n%b' --stat
   git status --short
   ```
