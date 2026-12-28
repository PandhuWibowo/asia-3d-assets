# Security

## Report a problem in private

Please do not open a public issue for a security problem. Use **[Report a vulnerability](https://github.com/PandhuWibowo/asia-3d-assets/security/advisories/new)** instead. Only you and the maintainer can read it, and we answer you there. You need a GitHub account.

Tell us what you found, where it is (a link or a file name), and how to see it happen. A small example helps more than a long text.

This is a spare-time project, so an answer can take some days. There is no reward in money. If you like, we thank you by name when the problem is fixed.

## What belongs there

- A file in the pack that runs code or loads something from outside, for example a script hidden in a `.blend` file.
- A way to run your own code on the [gallery, the mixer, or the game](https://pandhuwibowo.github.io/asia-3d-assets/).
- A way to change the repository, its releases, or its workflows without permission.
- A password, a token, or private data in a file or in the history.

A wrong size, a broken model, or a question about rights is not a secret. Use the [problem form](https://github.com/PandhuWibowo/asia-3d-assets/issues/new?template=problem.yml) for those.

## Which version

We fix the newest files on `main` and on the [releases](https://github.com/PandhuWibowo/asia-3d-assets/releases). Copies in forks and in other projects do not change by themselves, so download the files again after a fix.

## Open files with care

The GLB files hold only shapes, pictures, and movement. A `.blend` file can also hold Python scripts. Leave **Preferences > Save & Load > Auto Run Python Scripts** off in Blender, as it is from the start, and never allow scripts for a file from this pack: none of them needs any.
