# Working in this repo

Work directly on `main`, in the main checkout. Do not create branches, worktrees or pull requests.

If your session was started in a worktree anyway, make your changes in the main checkout. It is the first path that `git worktree list` prints.

Several agents may work here at once, in the same files:

- Run `git status` before you start and before you commit. Do not discard, overwrite, stash or commit edits that are not yours. Leave another agent's unfinished work to that agent.
- Stage only the files you changed.
- Before you commit, run `python -m unittest -v` and `python audit.py`.
