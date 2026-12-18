# Friends' copy of the NBA Threes Board

Daily, after prices are added:

1. Read the board's `index.html`, `slate.json` and `logs.json` from the artifact.
2. Save the artifact's `slates` collection with db_list (as_file) as `history.jsonl`, then
   `python3 build/build_friend.py index.html slate.json logs.json /tmp/plain/index.html history.jsonl`
   (with the history file friends also get past boards and the Track record).
3. From the repo root (the -c path must be relative): `npx -y staticrypt@3 /tmp/plain/index.html -p "$PASSWORD" -d /tmp/enc --short --remember 30 -c build/.staticrypt.json --template-title "NBA Threes Board" --template-instructions "Enter the password to view today's board." --template-button "OPEN BOARD" --template-color-primary "#1d4ed8" --template-color-secondary "#0f172a"`
4. Copy `/tmp/enc/index.html` to the repo root as `index.html`, commit, push.

Never commit the unencrypted page or the raw JSON.
