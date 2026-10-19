# Scoped Git checkpoint policy

## Authority and scope

VERIFIED: the project owner explicitly granted this policy in the R2-S4 Gate
Review conversation on 2026-10-19. It records the owner's Git permission for the
current Gemma 4 Developer Agent repository; it grants no deployment permission.

1. Continue R2-S4 Gate Review and inspect the working tree, branch, remote and
   AGENTS.md.
2. Classify source, tests and documentation by milestone. Do not combine changes
   belonging to another project or unrelated sprint.
3. Selectively stage only reviewed files with appropriate verification results.
   Never use `git add .` or `git add -A`.
4. Create checkpoint commits on a separate feature branch using conventional
   commits.
5. Push that feature branch only to the verified private GitHub repository after
   checking the remote, staged diff, secrets and file ownership.
6. Do not push directly to main, force push, merge or create a release.
7. Do not commit `.local/`, credentials, tokens, datasets, wheels, Docker images,
   generated artifacts or benchmark reference answers.
8. Preserve frozen baselines and existing dirty work. Do not reset, stash, delete
   or overwrite it.
9. If changes cannot be separated safely, stop before commit/push and request
   owner review.

## Completion record

Report the actual feature branch, commit SHA, remote branch, selected file list
and final working-tree state. A Git checkpoint does not mean R2-S4 is DONE.
`STABLE_BASELINE_READY` may change only after an evidence-backed Sprint Gate
Review; this policy does not lower acceptance criteria.

No Docker smoke rerun, image build/pull, Kaggle GPU execution, competition
submission or additional functionality is authorized by this policy.
