# Compatibility evidence and candidate packaging

## Current observations

| Host | Version | Revision and installed path | Evidence | Remaining validation |
| --- | --- | --- | --- | --- |
| Codex CLI app-server | 0.172.0-alpha.2 | `853795d`, clean project `.agents/skills/adversarial-analysis-pro/` | `skills/list` discovers the pinned skill. A model turn was attempted. | No completed Native report in the cloud run. CLI proxy returned HTTP 403 and the app-server probe timed out. |
| Codex managed collaboration | Exact backend build unavailable | `853795d`, skill read manually in fresh threads | Four paired cases completed in the pilot in PR #22. | Native loader and live portability are unverified for this path. |
| ChatGPT, Claude Code, Kiro and Drive loader | Unverified | Unverified | No completed compatibility run recorded. | Test supported installation, invocation, references and output. Drive also needs a decision about loader and manifest support. |

## Candidate archive

From the repository, build the archive for the exact candidate commit
and expected skill version:

```sh
python3 tools/package_skill.py --revision COMMIT --version VERSION --output candidate.zip
```

The package contains the committed skill files without evaluation
artifacts. The script checks package layout, essential assets, skill
name and version and prints a digest. Preserve the candidate and digest.
Install this ZIP into a clean skill directory supported by the host,
then verify discovery and run a full synthetic Default Native case.
The Codex headless runner builds and installs the same candidate archive
from the specified commit. Record command, host and model
versions, raw outputs, referenced files and failures. Only claim support
for the host and workflow observed. Use the same validated candidate for
publication.

The optional Python validators and evaluation runner execute from the
repository. They are excluded from the installed skill. Reviewers can
follow the packaged Markdown instructions without them.


## Deterministic checks on pull requests

The repository workflow runs the contract suite and verifies the ZIP
from the checked-out revision. It does not use model credentials or
execute a behavioral review. Reproduce the contract suite locally with
Python 3.12 and the source checkout:

```sh
python3 -m pip install -r requirements-validation.txt
python3 -m unittest discover -s tests/contracts -v
```
