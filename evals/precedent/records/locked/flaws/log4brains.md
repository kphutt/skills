The plan has beta releases come from the `develop` branch and stable releases from the `stable` branch. The project publishes with Lerna, and its settings let Lerna release only from `develop`, while the release script insists on `stable`. Lerna's maintainer had already said this branch model does not work well with Lerna. [cut: a passage]

The project's own words later: https://github.com/thomvaill/log4brains/blob/17e32021a8c5130386f17e921d4efa6da7709a66/docs/adr/20241217-switch-back-to-github-flow.md

> we cannot make Lerna publish a stable release from a different branch than the main one.

Where it could be seen that day: Clear separation of development (`develop`) and stable (`stable`) branches. Outside fact: Lerna's maintainer wrote "git flow really doesn't work well with Lerna" on 2019-04-05 (https://github.com/lerna/lerna/issues/2023#issuecomment-480402592). In the first commit, lerna.json has "allowBranch": "develop" while scripts/release.sh runs only on stable and then calls lerna publish.

Public fact it needs: https://github.com/lerna/lerna/issues/2023#issuecomment-480402592 (2019-04-05)
