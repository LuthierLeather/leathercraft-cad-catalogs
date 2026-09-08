# Leathercraft CAD — Leather Catalogs

This repository hosts **download files only** — the leather catalog packages
(`.lcc_ctlg`) that [Leathercraft CAD](https://coffee-craft.net/) downloads
automatically. There is no source code here, and the files are not meant to be
downloaded by hand: the app fetches and installs them on its own.

- Software, documentation and FAQ: https://coffee-craft.net/
- The leather photos were scanned and prepared by the author.
- Use of the software is governed by its License Agreement (EULA), shown in
  the app and on the website. This repository carries no open-source license.

日本語: このリポジトリは Leathercraft CAD（レザークラフトCAD）が自動ダウンロード
する革カタログの置き場です。ソースコードはありません。手動でダウンロードする
必要もありません。ソフトウェア本体・使い方・FAQ は https://coffee-craft.net/ を
ご覧ください。

## web/ — browser mirror

`web/` holds tree copies of the released `.lcc_ctlg` containers plus
`web/index.json`, served to the web version of Leathercraft CAD via
`raw.githubusercontent.com` (which, unlike Release assets and the
coffee-craft.net versions index, sends CORS headers so browsers can
fetch it). After publishing a release and updating the `catalogv4`
lines in the versions index, run:

```bash
python3 tools/publish_web_mirror.py
```

and commit the regenerated `web/` — it downloads whatever the official
versions index currently points at, so the mirror cannot drift from the
desktop channel.
