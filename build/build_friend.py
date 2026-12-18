#!/usr/bin/env python3
"""Build the friends' copy of the NBA Threes Board.

Usage: python3 build_friend.py <board index.html> <slate.json> <logs.json> <out.html>
Embeds the day's data into the page (no network or Claude features needed),
drops the owner-only Track record section, and writes a plain HTML file that
is then encrypted with StaticCrypt (see README in this folder).
"""
import json, sys, re

page, slate, logs, out = sys.argv[1:5]
html = open(page, encoding="utf-8").read()
S = json.load(open(slate, encoding="utf-8"))
L = json.load(open(logs, encoding="utf-8"))

def js(v):
    return json.dumps(v, separators=(",", ":")).replace("<", "\\u003c")

shim = ("<script>window.__EMBED={slate:%s,logs:%s};"
        "window.fetch=async function(u){u=String(u);var d=u.indexOf('logs')>=0?window.__EMBED.logs:u.indexOf('slate')>=0?window.__EMBED.slate:null;"
        "return {ok:!!d,json:async function(){return d}}};"
        "window.claude={use:async function(){return null}};</script>") % (js(S), js(L))

# drop the owner-only Track record block
html = re.sub(r'\s*<h2[^>]*>Track record</h2>\s*<p class="note" id="rnote"></p>\s*<div id="record"></div>', '', html)
# inject the shim as the first thing in <head>
html = html.replace("<head>", "<head>" + shim, 1) if "<head>" in html else shim + html
html = html.replace("</title>", " (shared)</title>", 1)
open(out, "w", encoding="utf-8").write(html)
print("wrote", out, len(html), "bytes; slate", S.get("date"))
