---
name: commit
description: Stage changes, inspect the diff, and create a clean Conventional Commit message. Use when the user asks to commit changes or runs /commit.
---

Follow these steps to commit the current changes:

1. **Check status and diff**: Run `git status` and `git diff` (including `git diff --staged`) to see all modified and untracked files.
2. **Protect secrets**: Never stage or commit `.env` files, API keys, credentials, or local config secrets. Warn the user if any are modified.
3. **Draft the message**: Write a concise commit message using Conventional Commits format (`<type>: <description>`):
   - `feat`: New feature
   - `fix`: Bug fix
   - `docs`: Documentation changes
   - `refactor`: Code cleanup without behavior changes
   - `test`: Adding or updating tests
   - `chore`: Maintenance, dependencies, or tooling
   - Keep the subject line under 72 characters in the imperative mood (e.g., `feat: add user login endpoint`).
   - Do not add `Co-authored-by` or `Generated-by` trailers.
4. **Confirm and commit**: Show the proposed files to stage and the commit message to the user. Once confirmed, run `git add` on the relevant files and execute `git commit -m "<message>"`.
