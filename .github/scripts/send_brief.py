#!/usr/bin/env python3
"""Email the newest daily brief to the Kit list.

Reads the top entry of briefs/briefs.json, builds a short email (title,
summary, each item's headline and "why it matters" line, a link to the full
brief) and creates a Kit broadcast that sends a few minutes later.

Safety:
- No KIT_API_KEY secret: prints a notice and exits without sending.
- Only sends a brief dated today in India time, unless FORCE=1.
- Never sends the same brief twice: each broadcast is labelled
  "daily-brief YYYY-MM-DD", and existing broadcasts are checked first.
- DRY_RUN=1 prints the email instead of sending it.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request

SITE = "https://jeevitha-cm.github.io/briefs/"
API = "https://api.kit.com/v4"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def note(msg):
    print(msg, flush=True)


def strip(fragment):
    text = re.sub(r"<[^>]+>", "", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def items_from_page(path):
    with open(path, encoding="utf-8") as fh:
        page = fh.read()
    items = []
    for m in re.finditer(r'<section class="band" id="s\d+">(.*?)</section>', page, re.S):
        body = m.group(1)
        h = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S)
        if not h:
            continue
        lab = re.search(r'<span class="lab[^"]*">(.*?)</span>', body, re.S)
        why = re.search(r'<p class="why">(.*?)</p>', body, re.S)
        why_text = strip(why.group(1)) if why else ""
        why_text = re.sub(r"^Why it matters\.\s*", "", why_text)
        items.append({
            "headline": strip(h.group(1)),
            "label": strip(lab.group(1)) if lab else "",
            "why": why_text,
        })
    return items


def build_email(brief, items):
    url = SITE + brief["file"]
    e = lambda s: html.escape(str(s), quote=True)
    rows = []
    for n, it in enumerate(items, 1):
        label = ' <span style="font-size:12px;color:#c3134f;font-weight:600">%s</span>' % e(it["label"]) if it["label"] else ""
        why = '<p style="margin:4px 0 0;color:#5b5b5b;font-size:15px;line-height:1.5">%s</p>' % e(it["why"]) if it["why"] else ""
        rows.append(
            '<tr><td style="padding:14px 0;border-top:1px solid #dcdad6;vertical-align:top;width:36px;'
            'font-family:Georgia,serif;font-size:22px;color:#c3134f">%02d</td>'
            '<td style="padding:14px 0;border-top:1px solid #dcdad6">'
            '<p style="margin:0;font-family:Georgia,serif;font-size:19px;line-height:1.25;color:#141414">%s%s</p>%s</td></tr>'
            % (n, e(it["headline"]), label, why)
        )
    content = (
        '<div style="max-width:600px;margin:0 auto;font-family:Inter,Arial,sans-serif;color:#141414">'
        '<div style="background:#141414;color:#f3f1ec;padding:22px 24px">'
        '<p style="margin:0 0 8px;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#cfccc5">'
        'Daily AI &times; biology brief &middot; %s</p>'
        '<h1 style="margin:0;font-family:Georgia,serif;font-size:28px;line-height:1.1;color:#ffffff">%s</h1></div>'
        '<div style="padding:20px 24px">'
        '<p style="margin:0 0 14px;font-size:16px;line-height:1.55">%s</p>'
        '<table role="presentation" cellpadding="0" cellspacing="0" style="width:100%%;border-collapse:collapse">%s</table>'
        '<p style="margin:22px 0"><a href="%s" style="display:inline-block;background:#c3134f;color:#ffffff;'
        'text-decoration:none;font-weight:600;padding:12px 20px;border-radius:6px">Read the full brief, with sources</a></p>'
        '<p style="margin:0;font-size:13px;color:#5b5b5b">Every item in the full brief links to its source. '
        'Preprints are labelled and have not been peer reviewed.</p>'
        '<p style="margin:18px 0 0;font-size:12px;color:#5b5b5b">You are getting this because you subscribed at '
        '<a href="%s" style="color:#1e44c8">jeevitha-cm.github.io/briefs</a>. '
        '<a href="{{ unsubscribe_url }}" style="color:#1e44c8">Unsubscribe</a>.<br>{{ address }}</p>'
        "</div></div>"
        % (e(brief.get("display_date", brief["date"])), e(brief["title"]), e(brief.get("summary", "")),
           "".join(rows), e(url), e(SITE))
    )
    return content


def kit(method, path, key, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers={
        "X-Kit-Api-Key": key,
        "Accept": "application/json",
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        return err.code, {"error": err.read().decode("utf-8", "replace")[:800]}


def already_sent(key, label):
    after = None
    for _ in range(5):
        q = "/broadcasts?per_page=100" + ("&after=" + after if after else "")
        status, body = kit("GET", q, key)
        if status != 200:
            raise SystemExit("Could not list Kit broadcasts (HTTP %s): %s" % (status, body))
        for b in body.get("broadcasts", []):
            if (b.get("description") or "") == label:
                return True
        page = body.get("pagination") or {}
        if not page.get("has_next_page"):
            return False
        after = page.get("end_cursor")
    return False


def main():
    key = os.environ.get("KIT_API_KEY", "").strip()
    dry = os.environ.get("DRY_RUN") == "1"
    force = os.environ.get("FORCE") == "1"

    with open(os.path.join(ROOT, "briefs", "briefs.json"), encoding="utf-8") as fh:
        briefs = json.load(fh)
    if not briefs:
        note("No briefs in briefs.json. Nothing to send.")
        return
    brief = sorted(briefs, key=lambda b: b.get("date", ""), reverse=True)[0]

    today = dt.datetime.now(IST).date().isoformat()
    if brief["date"] != today and not force:
        note("Newest brief is dated %s, not today (%s, India time). Not sending." % (brief["date"], today))
        return

    page = os.path.join(ROOT, "briefs", brief["file"])
    items = items_from_page(page) if os.path.exists(page) else []
    content = build_email(brief, items)
    label = "daily-brief " + brief["date"]

    if dry:
        note("DRY RUN. Subject: %s\nItems: %d\n\n%s" % (brief["title"], len(items), content))
        return
    if not key:
        note("::notice::KIT_API_KEY secret is not set, so no email was sent. Add it in Settings > Secrets and variables > Actions.")
        return
    if already_sent(key, label):
        note("A broadcast labelled '%s' already exists. Not sending again." % label)
        return

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    payload = {
        "subject": brief["title"] + " | Daily AI × biology brief",
        "preview_text": brief.get("summary", "")[:140],
        "description": label,
        "content": content,
        "public": False,
        "published_at": now.isoformat(),
        "send_at": (now + dt.timedelta(minutes=5)).isoformat(),
    }
    tag = os.environ.get("KIT_TAG_ID", "").strip()
    if tag.isdigit():
        payload["subscriber_filter"] = [{"all": [{"type": "tag", "ids": [int(tag)]}], "any": None, "none": None}]

    status, body = kit("POST", "/broadcasts", key, payload)
    if status not in (200, 201):
        raise SystemExit("Kit refused the broadcast (HTTP %s): %s" % (status, body))
    b = body.get("broadcast", {})
    note("Scheduled broadcast %s for %s: %s" % (b.get("id"), payload["send_at"], brief["title"]))


if __name__ == "__main__":
    sys.exit(main())
