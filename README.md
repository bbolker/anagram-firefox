# Anagram check: local Firefox extension

Scores selected text, or a page's main text, with the
[Anagram detector](https://huggingface.co/cal-data-audit/anagram-detector),
running on this machine.

## Setup

```sh
nolfs="-c filter.lfs.smudge= -c filter.lfs.process= -c filter.lfs.required=false"
git $nolfs clone https://huggingface.co/cal-data-audit/anagram-detector model
git $nolfs -C model checkout a29ce244492a6065471a55cbf74bfb9c097f25c1
uv venv --python 3.12
uv pip install --torch-backend cpu -r model/requirements.txt
```

The `$nolfs` options skip `git-lfs`, which isn't needed for the code.
The first server start downloads the weights (1.6 GB).

## Use

1. `.venv/bin/python server.py` (options: `--threads`, `--port`; changing the port
   means editing `extension/results.js` too).
2. In Firefox, open `about:debugging#/runtime/this-firefox`, choose
   "Load Temporary Add-on", and pick `extension/manifest.json`.
3. Select text, right-click, "Check with Anagram". Or click the toolbar button
   (under the Extensions icon unless pinned) to check the selection or the page.

At least 50 words of English are needed. In the PDF viewer, only the right-click
menu works, and Firefox may truncate long selections.

A temporary add-on is removed when Firefox restarts. A permanent install needs
the extension to be signed at addons.mozilla.org ("unlisted" distribution).

`timing.py` times the model on CPU. These estimates cannot establish authorship.

## Licence

The code in this repository is licensed under the GNU General Public License,
version 3 (see `LICENSE`). This does not cover the Anagram detector code or
weights, which are downloaded separately.
