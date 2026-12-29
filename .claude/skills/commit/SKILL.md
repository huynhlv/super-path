---
name: commit
description: Commit SuperPath work to the front-end (super-path-fe) and back-end (super-path-be) git repositories as separate commits, authored by the current git user. Use only when the user asks to commit, save or check in changes in either or both repos.
argument-hint: "[fe|be] [message or scope]"
---

`super-path-fe/` and `super-path-be/` are independent git
repositories, and the `super-path/` root is not one. A change that spans both needs
one commit in each.
Paths below are relative to the root.

Arguments: `fe` or `be` limits the work to that repo; otherwise handle every repo
that has changes. Any other text is the message or scope the user wants.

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

1. Inspect each repo:

   ```bash
   for r in super-path-fe super-path-be; do
     echo "== $r: $(git -C $r config user.name) <$(git -C $r config user.email)> on $(git -C $r branch --show-current)"
     git -C $r status --short
     git -C $r log --oneline -5
   done
   ```

   Read the diffs too (`git -C <repo> diff` and `diff --cached`), and open new files.

2. Decide what goes in.
   - If the user named a scope, include only that. Otherwise include all changes,
     split into several commits when they are clearly unrelated.
   - A file marked `MM` or `AM` has staged and newer unstaged edits. Committing the
     index alone would record an outdated version, so check which one is wanted.
   - If a file looks secret or unrelated, leave it out and say so.

3. Run the checks for each repo being committed. If one fails, stop and report it;
   do not commit unless the user says to.

   ```bash
   (cd super-path-fe && pnpm typecheck && pnpm lint && pnpm test && pnpm build)
   (cd super-path-be && uv run python src/manage.py makemigrations --check --dry-run && uv run python src/manage.py test su_accounts sucore.tests sucore.test_urls)
   ```

   The back-end checks need Postgres: `cd super-path-be && docker compose up -d postgres`.

4. Stage explicit paths (`git -C <repo> add -- <paths>`), then review
   `git -C <repo> diff --cached --stat`. Files that were already staged but are out
   of scope must not slip in: commit with `git -C <repo> commit -m "…" -- <paths>`.

5. Write the message in the style of the history: `<type>: <summary>`, with type one
   of `feat`, `fix`, `refactor`, `test`, `docs`, `chore`. Use the imperative, at most
   72 characters, and add a body only when the reason is not obvious. Describe each
   repo's own change; do not reuse one message for all.

   When both repos change, commit the back-end first, because the front-end depends
   on its API.

6. Confirm and report the hash, author and message of each commit, plus anything
   left uncommitted:

   ```bash
   for r in super-path-fe super-path-be; do git -C $r log -1 --format='%h %an <%ae> %s%n%b' --stat; git -C $r status --short; done
   ```
