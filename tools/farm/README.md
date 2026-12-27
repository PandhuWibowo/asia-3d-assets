# Render farm

Renders large pictures on small servers without a graphics card, alone or together with your own computer. It runs on a [k3s](https://k3s.io) cluster that you can reach with SSH.

Every machine renders some of the samples of the whole picture. At the end the shares are averaged, and the noise is removed once. No pixels are scaled, and nothing is compressed with loss in between, so the picture is the same as from one machine that does all the work. In a test with a street scene, a picture made in shares and one made in one go differed by at most 1 of 255 steps on the same computer. Between a Mac and the servers, 0.2% of the pixels differed by more than 2 steps, which nobody can see.

## Set up

1. Give the servers names in `~/.ssh/config`, the same names that `kubectl get nodes` shows. The user needs `sudo` without a password for `k3s`.
2. Tell the farm about them: `git config farm.nodes "one two three"`. This stays in your copy of the repository.
3. `python3 tools/farm/farm.py install` puts Blender and Godot on every server, 1.4 GB in all. They come from their official sites, and their checksums are verified.

## Use

```bash
# One picture in 4K, with six threads of this computer helping
python3 tools/farm/farm.py photo scene.blend out.png --width 3840 --samples 256 --here 6

# Several cameras of the same scene, only on the servers
python3 tools/farm/farm.py photo scene.blend pictures/ --cameras front,rear,wheel

# Any other command on one server, for example a bake or a Godot import
python3 tools/farm/farm.py run one my_folder -- blender -b -P bake.py

python3 tools/farm/farm.py status
```

Pack the scene into one file first: **File > External Data > Pack Resources**. If the connection breaks or you stop the command, the servers go on. Start the same command again to collect the shares.

## What runs on the cluster

| | |
|---|---|
| Namespace | `render`, with the pod security standard `restricted`: no root, no extra rights, read-only system |
| Network | closed in both directions. Only the install job may download, and only from public addresses |
| Limits | one job per server, 1.7 processor threads and 3.5 GB of memory. The other pods on the server come first |
| When idle | no pods, only the programs on disk |

`farm.py remove` takes everything off the cluster again.

Do not connect the servers to a public repository as GitHub Actions runners: [anyone could run code on them with a pull request](https://docs.github.com/en/actions/reference/security/secure-use).
