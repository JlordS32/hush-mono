# Contributing

Issues and pull requests are welcome. Never post a real key. Make one up in the same format.

## Set up

You need Python 3.11 or later, and Node 20 or later for the extension test.

```
git clone https://github.com/JlordS32/hush-mono
cd hush-mono
python -m venv .venv
```

Turn on the environment with `.venv\Scripts\activate` on Windows or `source .venv/bin/activate` elsewhere, then:

```
pip install -r requirements.txt
python build.py
python test.py
node test.js
```

Both tests should print `passed`.

## Add a key format

1. In `build.py`, add the fixed start of the key to `KEY_FORMATS`, with how many characters must follow before it counts as a key:

   ```python
   ("newkey_", 16),
   ```

   To hide values after a new name, such as `pin=1234`, add the name to `SECRET_NAMES`.

2. In `cases.json`, add an example to `hidden`. Each one has three parts: the text before the secret, the secret, and the text after it.
3. If ordinary text could be mistaken for the key, add that text to `visible`.
4. Run the build and both tests, and commit the rebuilt files too.

Choose a start that is rare in normal text. A wrongly hidden word is annoying, so short or common starts need a longer length.

## Report an app

Open `fake-keys.txt` in the app and add a screenshot to an issue, with the app's name, version and system. Results for apps that aren't in the README table help the most.

## Release

1. Set the version in `build.py` and `extension/manifest.json`, and the file names in `README.md` and `docs/install.md`.
2. Add the changes to `CHANGELOG.md`.
3. Build, test, commit and push.
4. Publish a GitHub release with a new tag, such as `v1.4`, and attach the two zip files.
