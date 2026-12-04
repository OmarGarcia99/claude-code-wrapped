#!/usr/bin/env python3
"""Compute "Wrapped" stats from local Claude Code transcripts.

Reads ~/.claude/projects/**/*.jsonl (never uploads anything) and writes a
data.json that assets/template.html renders. Narrative fields get sensible
defaults; Claude (or you) can rewrite them before building.

Usage:
  python wrapped_stats.py --name "Ana" --handle "@ana" --lang es --out data.json
  python wrapped_stats.py --since 2026-01-01 --until 2026-12-31
"""
import argparse, collections, datetime as dt, glob, json, os, re, sys, unicodedata

STOP = set("""
a al algo ante antes aqui aquí asi así aun aunque bien cada como cómo con cosa cual cuando de del desde donde dos el ella ellos en entre era eres es esa ese eso esta está estas este esto estos fue ha hace hacer han hay haz hazlo la las le les lo los mas más me mi mis mismo muy nada ni no nos o otra otro para pero poco por porque pon puede puedes que qué quiero se ser si sí sin sobre solo sólo son su sus también tambien te tiene todo todos tu tú un una uno unos vale va vamos ya yo dame podemos cosas demas demás entonces ahora mucho creo puedo tengo tienes estamos hacemos esos esas ellos unos mejor bueno algo osea_
about after again also and any are because been before being but can could did does doing done from have here how into just like make more most need not now only other our out over please same should some still such than that the their them then there these they this those through very want was way what when where which while who why will with would you your yeah okay sure thanks
""".split())
FILLERS = ["osea", "literal", "literally", "basically", "cool", "bro", "tipo", "genial", "perfecto", "dale", "nice", "awesome", "actually", "honestly", "vibe", "brutal", "crack"]
IMG = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".heic"}
SKIP_TOOLS = {"TodoWrite", "ToolSearch", "SubagentHandback", "ExitPlanMode", "EnterPlanMode", "AskUserQuestion", "advisor", "SendUserFile", "Skill"}


def tool_key(name):
    if name in ("Bash", "PowerShell", "BashOutput", "KillShell"): return "terminal"
    if name == "Read": return "read"
    if name in ("Edit", "MultiEdit", "NotebookEdit"): return "edit"
    if name == "Write": return "write"
    if name in ("Grep", "Glob", "LS"): return "search"
    if name in ("WebSearch", "WebFetch"): return "web"
    if name in ("Agent", "Task"): return "agents"
    if name.startswith("mcp__"):
        srv = name.split("__")[1]
        if "chrome" in srv or "Browser" in srv or "playwright" in srv: return "browser"
        if "computer-use" in srv: return "computer"
        if srv.startswith("ccd_") or srv in ("visualize",): return None
        if re.fullmatch(r"[0-9a-f-]{20,}", srv): return "mcp"
        return "mcp:" + srv
    if name in SKIP_TOOLS: return None
    return name


def parse_ts(ts):
    try:
        return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()
    except Exception:
        return None


def user_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(isinstance(c, dict) and c.get("type") == "tool_result" for c in content):
            return ""
        return "\n".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")
    return ""


def merged_words(words):
    """Merge accent and plural variants (video/videos/vídeos), keep the most used spelling."""
    fold = lambda w: "".join(ch for ch in unicodedata.normalize("NFD", w) if unicodedata.category(ch) != "Mn")
    groups = collections.defaultdict(collections.Counter)
    keys = {fold(w) for w in words}
    for w, c in words.items():
        k = fold(w)
        if k.endswith("s") and k[:-1] in keys:
            k = k[:-1]
        groups[k][w] += c
    out = [[g.most_common(1)[0][0], sum(g.values())] for g in groups.values()]
    return sorted(out, key=lambda x: -x[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--projects-dir", default=os.path.join(os.path.expanduser("~"), ".claude", "projects"))
    ap.add_argument("--since"); ap.add_argument("--until")
    ap.add_argument("--name", default=os.environ.get("USERNAME") or os.environ.get("USER") or "you")
    ap.add_argument("--handle", default="")
    ap.add_argument("--lang", default="en", choices=["en", "es"])
    ap.add_argument("--out", default="data.json")
    a = ap.parse_args()
    since = dt.date.fromisoformat(a.since) if a.since else None
    until = dt.date.fromisoformat(a.until) if a.until else None

    files = glob.glob(os.path.join(a.projects_dir, "**", "*.jsonl"), recursive=True)
    if not files:
        sys.exit(f"No transcripts found in {a.projects_dir}")

    seen = set(); slots = set()
    hours = collections.Counter(); days = collections.Counter()
    tools = collections.Counter(); models = collections.Counter()
    words = collections.Counter(); files_touched = collections.Counter()
    shells = collections.Counter()
    msgs = replies = out_tokens = images = 0
    firsts = []

    for fp in files:
        with open(fp, encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                t = o.get("type")
                if t not in ("user", "assistant"):
                    continue
                uid = o.get("uuid")
                if uid in seen:
                    continue
                seen.add(uid)
                d = parse_ts(o.get("timestamp", ""))
                if not d or (since and d.date() < since) or (until and d.date() > until):
                    continue
                slots.add(int(d.timestamp() // 600))
                msg = o.get("message") or {}
                content = msg.get("content")
                if t == "user":
                    if o.get("isSidechain") or o.get("isMeta") or o.get("isCompactSummary"):
                        continue
                    txt = user_text(content).strip()
                    if not txt or txt.startswith("<") or txt.startswith("This session is being continued") or txt.startswith("Caveat:"):
                        continue
                    txt = re.sub(r"<[^>]+>.*?</[^>]+>", " ", txt, flags=re.S)
                    msgs += 1
                    hours[d.hour] += 1
                    days[d.date().isoformat()] += 1
                    firsts.append((d, txt))
                    for w in re.findall(r"[a-záéíóúñü]{4,}", re.sub(r"https?://\S+", " ", txt.lower())):
                        if w not in STOP:
                            words[w] += 1
                else:
                    replies += 1
                    models[msg.get("model", "?")] += 1
                    out_tokens += (msg.get("usage") or {}).get("output_tokens", 0) or 0
                    if isinstance(content, list):
                        for c in content:
                            if not (isinstance(c, dict) and c.get("type") == "tool_use"):
                                continue
                            name = c.get("name", "?"); inp = c.get("input") or {}
                            k = tool_key(name)
                            if k: tools[k] += 1
                            if name in ("Bash", "PowerShell"):
                                parts = (inp.get("command") or "").strip().split()
                                if parts and re.fullmatch(r"[\w.-]+", parts[0]):
                                    shells[parts[0].lower()] += 1
                            fpth = inp.get("file_path")
                            if fpth and name in ("Read", "Edit", "Write", "MultiEdit"):
                                base = os.path.basename(fpth)
                                files_touched[base] += 1
                                if os.path.splitext(base)[1].lower() in IMG and name == "Read":
                                    images += 1

    if not msgs:
        sys.exit("No user messages in that date range.")

    # streaks
    ds = sorted(dt.date.fromisoformat(x) for x in days)
    best = (1, ds[0], ds[0]); run_start = ds[0]
    for p, c in zip(ds, ds[1:]):
        if (c - p).days != 1:
            run_start = c
        n = (c - run_start).days + 1
        if n > best[0]:
            best = (n, run_start, c)

    # day series (zero-filled); weekly if long
    start, end = ds[0], ds[-1]
    series = []
    span = (end - start).days + 1
    recent_start = end - dt.timedelta(days=59)
    recent_share = sum(v for k, v in days.items() if dt.date.fromisoformat(k) >= recent_start) / msgs
    if span <= 60 or recent_share >= .8:
        s0 = max(start, recent_start)
        if span > 60:
            s0 = min(dt.date.fromisoformat(k) for k in days if dt.date.fromisoformat(k) >= recent_start)
        for i in range((end - s0).days + 1):
            x = s0 + dt.timedelta(days=i)
            series.append([x.isoformat(), days.get(x.isoformat(), 0)])
    else:
        wk = collections.Counter()
        for k, v in days.items():
            x = dt.date.fromisoformat(k); wk[(x - dt.timedelta(days=x.weekday())).isoformat()] += v
        series = sorted([k, v] for k, v in wk.items())
    best_day = max(days.items(), key=lambda kv: kv[1])

    # peak 4-hour window
    hrs = [hours.get(h, 0) for h in range(24)]
    win = max(range(24), key=lambda h: sum(hrs[(h + i) % 24] for i in range(4)))
    night = sum(hrs[h] for h in (22, 23, 0, 1, 2, 3)) / max(1, msgs)
    quiet = [h for h in range(24) if hrs[h] == 0]

    top_tools = [[k, v] for k, v in tools.most_common(5)]
    filler = sorted(((words[f], f) for f in FILLERS if words.get(f)), reverse=True)[:2]
    first_d, first_txt = sorted(firsts, key=lambda x: x[0])[0]
    tk = dict(tools)
    total_actions = sum(tools.values())
    share = lambda k: tk.get(k, 0) / max(1, total_actions)
    if share("agents") > .02 or tk.get("agents", 0) > 40: arche = "conductor"
    elif share("browser") + share("computer") > .12: arche = "explorer"
    elif share("terminal") > .35: arche = "operator"
    elif share("edit") + share("write") > .3: arche = "builder"
    else: arche = "researcher"

    es = a.lang == "es"
    ARCH = {
        "conductor": ("Director de orquesta" if es else "The Conductor", "No trabajas solo: lanzas agentes en paralelo y diriges el conjunto." if es else "You don't work alone: you spin up agents in parallel and run the whole orchestra."),
        "explorer": ("Explorador" if es else "The Explorer", "Navegador, pantalla, web: le das ojos y manos a Claude." if es else "Browser, screen, web: you give Claude eyes and hands."),
        "operator": ("Operador de terminal" if es else "The Operator", "La terminal es tu instrumento. Scripts, comandos, automatización." if es else "The terminal is your instrument. Scripts, commands, automation."),
        "builder": ("Constructor" if es else "The Builder", "Edición tras edición, construyes cosas que funcionan." if es else "Edit after edit, you ship things that work."),
        "researcher": ("Investigador" if es else "The Researcher", "Lees antes de tocar nada. Primero entender, luego actuar." if es else "You read before you touch. Understand first, act second."),
    }
    fmt_hour = lambda h: f"{h}h"
    data = {
        "lang": a.lang,
        "name": a.name,
        "handle": a.handle or ("@" + re.sub(r"\W", "", a.name.lower())),
        "year": str(end.year),
        "range": [start.isoformat(), end.isoformat()],
        "messages": msgs,
        "replies": replies,
        "actions": total_actions,
        "active_days": len(days),
        "active_hours": round(len(slots) / 6),
        "streak": {"days": best[0], "from": best[1].isoformat(), "to": best[2].isoformat()},
        "hours": hrs,
        "days": series,
        "best_day": {"date": best_day[0], "count": best_day[1], "note": ""},
        "tools": top_tools,
        "top_shell": shells.most_common(1)[0] if shells else None,
        "files": [[k, v] for k, v in files_touched.most_common(5)],
        "images_viewed": images,
        "words": merged_words(words)[:18],
        "catchphrases": [[w, c] for c, w in filler] or [[k, v] for k, v in words.most_common(2)],
        "models": [[m, v] for m, v in models.most_common() if m and not m.startswith("<")],
        "output_tokens": out_tokens,
        "agents": tk.get("agents", 0),
        "clock": {"peak_from": win, "peak_to": (win + 4) % 24, "night_share": round(night, 2), "quiet_hours": quiet,
                  "title": ("Eres búho." if es else "Night owl.") if night > .2 else (("Madrugador." if es else "Early bird.") if win < 11 else ("Ritmo de oficina." if es else "Office hours.")),
                  "text": ""},
        "origin": {"date": first_d.date().isoformat(), "quote": first_txt[:140].replace("\n", " "), "title": "", "note": ""},
        "personality": {"key": arche, "title": ARCH[arche][0], "text": ARCH[arche][1]},
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    print(f"Wrote {a.out}: {msgs} messages, {total_actions} actions, {len(days)} active days, {start} to {end}")


if __name__ == "__main__":
    main()
