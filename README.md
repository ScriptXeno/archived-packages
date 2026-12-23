# Archived packages on npm and PyPI

Which of the most downloaded packages on npm and PyPI point to an archived GitHub repository, and does the registry say so?

Of 27,130 packages with a GitHub repository (from the 15,000 most downloaded on each registry), 910 pointed to an archived one on 23 December 2026. 117 had moved elsewhere. Of the other 793, 631 had no deprecation notice on npm and no "archived" status on PyPI.

## Check your own project

```bash
python check_archived.py package-lock.json
python check_archived.py requirements.txt
```

Needs Python 3.8 or newer and a GitHub token with no special rights, in `GITHUB_TOKEN` or from `gh auth login`. It only reads: the npm or PyPI registry for each package's repository link, then GitHub for its state. The exit code is 1 when something was found, so it can run in CI. `package-lock.json` must be version 2 or 3 (npm 7 or newer).

## Data

- `data/archived-packages.csv`: one row per package. `registry`, `rank` (by downloads), `package`, `downloads_30d`, `repository`, `archived_on`, `latest_release`, `flagged_in_registry` (deprecated on npm, or archived on PyPI), `moved_elsewhere`.
- `data/summary.csv`: counts by registry and download rank.

## Method and limits

- npm ranking from [packages.ecosyste.ms](https://packages.ecosyste.ms/registries/npmjs.org), 14 December 2026. PyPI ranking from [top-pypi-packages](https://hugovk.github.io/top-pypi-packages/), 1 December 2026. `latest_release` is from the same days.
- Repository states and registry notices were read on 23 December 2026.
- `moved_elsewhere` comes from a word search of the READMEs, with every match read by hand. A project that moved without saying so in its README counts as not moved. In a random 52 of the others, two had continued under another name.
- 241 more packages link to a repository that is gone or private. They are counted in the summary and not listed, because an abandoned name can sometimes be registered by someone else.
- Archived doesn't mean unsafe or broken. Some of these packages are simply finished.

## Licence

Code: MIT. Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credit ScriptXeno (https://scriptxeno.github.io).
