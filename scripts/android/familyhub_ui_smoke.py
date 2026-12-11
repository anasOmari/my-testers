"""Narrow UI smoke using the authorized GitHub test-account fixture, no LLM."""
import json, os, re, shlex, subprocess, time, xml.etree.ElementTree as ET
from pathlib import Path

out = Path("results") / os.environ["PERSONA"]
out.mkdir(parents=True, exist_ok=True)
checks = []
step = "start"

def adb(*args):
    p = subprocess.run(["adb", *args], capture_output=True, timeout=30)
    if p.returncode: raise RuntimeError("device_command_failed")
    return p.stdout

def tree():
    try:
        adb("shell", "uiautomator", "dump", "/data/local/tmp/familyhub-smoke.xml")
        raw=adb("exec-out", "cat", "/data/local/tmp/familyhub-smoke.xml")
        return ET.fromstring(raw[raw.find(b"<"):])
    except (RuntimeError, ET.ParseError):
        return ET.Element("hierarchy")

def label(n): return (n.get("content-desc") or n.get("text") or "").strip()
def nodes(): return list(tree().iter("node"))
def tap_node(n):
    xy = list(map(int,re.findall(r"\d+",n.get("bounds",""))))
    if len(xy)!=4: raise RuntimeError("invalid_bounds")
    adb("shell","input","tap",str((xy[0]+xy[2])//2),str((xy[1]+xy[3])//2))
    time.sleep(1)

def tap(pattern):
    for n in nodes():
        if re.search(pattern,label(n),re.I):
            tap_node(n); return
    raise RuntimeError("expected_control_missing")

def wait_for(pattern, seconds=30):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        ns=nodes()
        if any(re.search(pattern,label(n),re.I) for n in ns): return ns
        time.sleep(2)
    raise RuntimeError("expected_screen_timeout")

def enter(value):
    # Never use the action-logging adb shim, never log typed input.
    adb("shell","input","text",shlex.quote(value.replace(" ","%s")))

def shot(name):
    (out/(name+".png")).write_bytes(adb("exec-out","screencap","-p"))
    root=tree()
    for n in root.iter("node"):
        if n.get("class")=="android.widget.EditText":
            n.set("text","[PRIVATE_FIELD]")
    ET.ElementTree(root).write(out/(name+".xml"),encoding="utf-8")

def check(name): checks.append(name)

try:
    # Follow onboarding normally; no account creation or password reset.
    step="onboarding"
    wait_for(r"^Next$|^Let's start$|^Login$",90)
    for _ in range(4):
        ns=nodes()
        nxt=next((n for n in ns if re.fullmatch(r"Next|Let's start",label(n),re.I)),None)
        if nxt is None: break
        tap_node(nxt)
    step="login"
    wait_for(r"^Login$")
    fields=[n for n in nodes() if n.get("class")=="android.widget.EditText"]
    if len(fields)!=2: raise RuntimeError("login_fields_missing")
    account=json.loads(Path("results/test-account.json").read_text())
    tap_node(fields[0]); enter(account["email"])
    fields=[n for n in nodes() if n.get("class")=="android.widget.EditText"]
    tap_node(fields[1]); enter(account["password"])
    account.clear()
    adb("shell","input","keyevent","KEYCODE_BACK");time.sleep(1)
    tap(r"^Login$")
    wait_for(r"^Menu$",45)
    check("login_existing_isolated_account")
    shot("01-home")
    step="goals"
    tap(r"^Plans\s*\nTab")
    wait_for(r"^Group Goals$")
    tap(r"^Group Goals$")
    wait_for(r"No active goals|Ready.*goals|Create.*goal",30)
    time.sleep(5)
    ns=nodes()
    if any("Something didn't work" in label(n) or label(n)=="Try again" for n in ns):
        raise RuntimeError("goals_error_still_visible")
    if not any(re.search(r"No active goals|Ready.*goals|Create.*goal",label(n),re.I) for n in ns):
        raise RuntimeError("goals_content_missing")
    shot("02-goals");check("goals_content_loaded_without_error")
    adb("shell","input","keyevent","KEYCODE_BACK");time.sleep(1)
    tap(r"^Group Goals$");time.sleep(4)
    ns=nodes()
    if any("Something didn't work" in label(n) or label(n)=="Try again" for n in ns):
        raise RuntimeError("goals_reopen_failed")
    shot("03-goals-reopened");check("goals_reopen_without_error")
    adb("shell","input","keyevent","KEYCODE_BACK");time.sleep(1)
    step="templates_destination"
    tap(r"^Home\s*\nTab")
    tap(r"^Menu$")
    tap(r"^Templates\s*\n")
    wait_for(r"^Go to Plans$")
    shot("04-empty-templates")
    tap(r"^Go to Plans$")
    wait_for(r"^Group Goals$")
    ns=nodes()
    if not any(re.search(r"Ready Templates",label(n)) for n in ns):
        raise RuntimeError("plans_destination_missing")
    shot("05-plans-destination");check("templates_action_opens_plans")
    step="complete"
except Exception as e:
    # Exception messages and command arguments may hold input: keep only fixed stage.
    try: shot("failure-"+step)
    except Exception: pass
    (out/"smoke-status.json").write_text(json.dumps({"passed":checks,"failed_stage":step}))
    (out/"report.md").write_text("# Deterministic FamilyHub UI smoke\n\nIncomplete at: "+step+"\n\nPassed: "+", ".join(checks)+"\n")
    raise SystemExit(1)
(out/"smoke-status.json").write_text(json.dumps({"passed":checks,"failed_stage":None}))
(out/"report.md").write_text("# Deterministic FamilyHub UI smoke\n\n"+"\n".join("- PASS: "+x for x in checks)+"\n\nNo account, family, plan, goal or message was created or modified. This narrowly checks the existing authorized fixture, goals reads and template navigation.\n")
