#!/usr/bin/env python3
"""Build the friends' copy of the NBA Threes Board.

Usage: python3 build_friend.py <board index.html> <slate.json> <logs.json> <out.html> [history file]
Embeds the day's data into the page (no network or Claude features needed) and
writes a plain HTML file that is then encrypted with StaticCrypt (see README).
The optional history file is the artifact's "slates" collection saved by
db_list with as_file (one JSON object per line, each with "data"), or a JSON
array of slates. With it, friends get the past boards and the Track record.
"""
import json, sys, re

page, slate, logs, out = sys.argv[1:5]
hist_path = sys.argv[5] if len(sys.argv) > 5 else None
html = open(page, encoding="utf-8").read()
S = json.load(open(slate, encoding="utf-8"))
L = json.load(open(logs, encoding="utf-8"))

H = []
if hist_path:
    raw = open(hist_path, encoding="utf-8").read().strip()
    items = json.loads(raw) if raw.startswith("[") else [json.loads(l[l.find("{"):]) for l in raw.splitlines() if "{" in l]
    for o in items:
        d = o.get("data", o) if isinstance(o, dict) else None
        if isinstance(d, dict) and d.get("date") and d.get("date") != S.get("date"):
            H.append(d)
    H.sort(key=lambda d: d["date"])

def js(v):
    return json.dumps(v, separators=(",", ":")).replace("<", "\\u003c")

shim = ("<script>window.__EMBED={slate:%s,logs:%s,hist:%s};"
        "window.fetch=async function(u){u=String(u);var d=u.indexOf('logs')>=0?window.__EMBED.logs:u.indexOf('slate')>=0?window.__EMBED.slate:null;"
        "return {ok:!!d,json:async function(){return d}}};"
        "window.claude={use:async function(n){if(n!=='db')return null;var E=window.__EMBED;"
        "return {collection:function(){return {get:async function(){return {docs:E.hist.map(function(v){return {data:function(){return v}}})}}}},"
        "doc:function(){return {set:async function(){}}}}}};</script>") % (js(S), js(L), js(H))

if H:
    html = html.replace("Boards are saved automatically each time you open the page.", "Past boards are included in each day's update.")
    html = html.replace("Boards are saved automatically each time you open the page; results", "Results")
else:
    # no history supplied: drop the Track record block
    html = re.sub(r'\s*<h2[^>]*>Track record</h2>\s*<p class="note" id="rnote"></p>\s*<div id="record"></div>', '', html)
# inject the shim as the first thing in <head>
html = html.replace("<head>", "<head>" + shim, 1) if "<head>" in html else shim + html
html = html.replace("</title>", " (shared)</title>", 1)
open(out, "w", encoding="utf-8").write(html)
print("wrote", out, len(html), "bytes; slate", S.get("date"), "; past boards", len(H))
