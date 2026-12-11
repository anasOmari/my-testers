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
    except (RuntimeError, ET.ParseError, subprocess.TimeoutExpired):
        return ET.Element("hierarchy")

def label(n): return (n.get("content-desc") or n.get("text") or "").strip()
def nodes(): return list(tree().iter("node"))
def tap_node(n):
    xy = list(map(int,re.findall(r"\d+",n.get("bounds",""))))
    if len(xy)!=4: raise RuntimeError("invalid_bounds")
    adb("shell","input","tap",str((xy[0]+xy[2])//2),str((xy[1]+xy[3])//2))
    time.sleep(1)

def tap(pattern):
    matches=[n for n in nodes() if re.search(pattern,label(n),re.I)]
    matches.sort(key=lambda n:n.get("clickable")!="true")
    if not matches: raise RuntimeError("expected_control_missing")
    tap_node(matches[0])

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


provider={"google_real_auth":"UNVERIFIED_no_provider_fixture","apple_real_auth":"UNVERIFIED_requires_iOS_and_provider_fixture"}
created={}

def back():
    adb("shell","input","keyevent","KEYCODE_BACK");time.sleep(1)

def fill(index,value):
    fs=[n for n in nodes() if n.get("class")=="android.widget.EditText"]
    if len(fs)<=index: raise RuntimeError("input_field_missing")
    tap_node(fs[index]);enter(value);back()

def relaunch():
    adb("shell","am","force-stop",os.environ["APP_ID"])
    adb("shell","monkey","-p",os.environ["APP_ID"],"-c","android.intent.category.LAUNCHER","1")
    wait_for(r"^Menu$",60)

def login(account):
    wait_for(r"^Login$")
    fill(0,account["email"]);fill(1,account["password"])
    tap(r"^Login$");wait_for(r"^Menu$",60)

def plan_and_done(plan,task):
    tap(r"^Plans\s*\nTab")
    wait_for(re.escape(plan),45);tap(r"^"+re.escape(plan))
    wait_for(re.escape(task),30)
    box=next((n for n in nodes() if n.get("class")=="android.widget.CheckBox" and label(n)==task),None)
    if box is None or box.get("checked")!="true": raise RuntimeError("completion_not_persisted")

try:
    step="onboarding"
    wait_for(r"^Next$|^Let's start$|^Login$",90)
    for _ in range(4):
        nxt=next((n for n in nodes() if re.fullmatch(r"Next|Let's start",label(n),re.I)),None)
        if nxt is None: break
        tap_node(nxt)
    wait_for(r"^Login$")
    step="google_open_cancel"
    for attempt in range(2):
        tap(r"^Continue with Google$");time.sleep(6)
        ns=nodes()
        native=any((n.get("package") or "").startswith(("com.google.android.gms","com.google.android.gsf")) for n in ns)
        provider["google_provider_ui_attempt_"+str(attempt+1)]="OBSERVED" if native else "NOT_OBSERVED"
        shot("google-"+str(attempt+1)+"-opened")
        for _ in range(3):
            if any(label(n)=="Login" for n in nodes()) and not native: break
            back();ns=nodes()
            native=any((n.get("package") or "").startswith(("com.google.android.gms","com.google.android.gsf")) for n in ns)
            if not native and any(label(n)=="Login" for n in ns): break
        wait_for(r"^Login$")
        ready=False
        for _ in range(8):
            if any(label(n)=="Continue with Google" and n.get("enabled")=="true" for n in nodes()):
                ready=True;break
            time.sleep(2)
        if not ready:raise RuntimeError("google_button_stuck_busy")
        if any(label(n)=="Menu" for n in nodes()): raise RuntimeError("unexpected_google_session")
        shot("google-"+str(attempt+1)+"-returned")
    check("google_button_retry_returns_to_login_no_fake_session")
    account=json.loads(Path("results/test-account.json").read_text())
    prefix=account["data_prefix"]+" Email"
    step="email_signup"
    tap(r"^Create one$");wait_for(r"^Create account$")
    fill(0,prefix+" Tester");fill(1,account["email"]);fill(2,account["password"])
    tap(r"^Create account$")
    end=time.monotonic()+60
    while time.monotonic()<end:
        ns=nodes()
        if any(re.search(r"^New family",label(n)) for n in ns):break
        box=next((n for n in ns if n.get("class")=="android.widget.CheckBox"),None)
        if box is not None and box.get("checked")!="true":tap_node(box)
        if any(label(n)=="Agree and continue" for n in ns):tap(r"^Agree and continue$")
        time.sleep(2)
    else:raise RuntimeError("registration_or_terms_not_completed")
    shot("01-registered-role-screen");check("fresh_email_registration_and_terms")
    step="family_create"
    tap(r"^New family");wait_for(r"^Create the family$")
    fill(0,prefix+" Family");tap(r"^Create the family$")
    wait_for(r"^Go to the family$",60);shot("02-family-created")
    tap(r"^Go to the family$");wait_for(r"^Menu$",60)
    check("new_isolated_family_created")
    step="plan_create"
    plan=prefix+" Plan";task=prefix+" Task"
    created={"family":prefix+" Family","plan":plan,"task":task}
    tap(r"^New plan$");wait_for(r"^Next: tasks$")
    fill(0,plan);tap(r"^Select all$");tap(r"^Next: tasks$")
    wait_for(r"^Add to plan$");fill(0,task);tap(r"^Add to plan$")
    wait_for(r"^Remove: "+re.escape(task));tap(r"^Next: review$")
    wait_for(r"^Publish to the family$")
    announce=next((n for n in nodes() if n.get("class")=="android.widget.Switch" and label(n).startswith("Announce on the wall")),None)
    if announce is not None and announce.get("checked")=="true":tap_node(announce)
    tap(r"^Publish to the family$");wait_for(r"^View plan$",60)
    shot("03-plan-saved");tap(r"^View plan$");wait_for(re.escape(task))
    check("plan_and_task_saved")
    step="task_complete"
    box=next((n for n in nodes() if n.get("class")=="android.widget.CheckBox" and label(n)==task),None)
    if box is None:raise RuntimeError("task_completion_control_missing")
    if box.get("checked")!="true":tap_node(box)
    time.sleep(3);shot("04-task-completed");check("new_task_completed")
    step="restart_persistence"
    relaunch();plan_and_done(plan,task);shot("05-restart-persisted")
    check("session_plan_task_completion_persist_after_restart")
    step="logout_isolation"
    relaunch();tap(r"^Menu$")
    for _ in range(7):
        if any(label(n)=="Logout" for n in nodes()):break
        adb("shell","input","swipe","540","1800","540","650","400");time.sleep(1)
    tap(r"^Logout$");time.sleep(1);tap(r"^Logout$")
    wait_for(r"^Login$",60);shot("06-logged-out")
    if any(prefix in label(n) or label(n)=="Menu" for n in nodes()):raise RuntimeError("signed_out_data_visible")
    check("logout_removes_private_family_ui")
    step="email_relogin_persistence"
    login(account);plan_and_done(plan,task);shot("07-relogin-persisted")
    check("email_relogin_restores_same_saved_completed_task")
    account.clear();step="complete"
except Exception:
    try:shot("failure-"+step)
    except Exception:pass
    status={"passed":checks,"failed_stage":step,"provider_coverage":provider,"created":created}
    (out/"auth-status.json").write_text(json.dumps(status))
    (out/"report.md").write_text("# FamilyHub email and provider boundary UI check\n\nIncomplete at: "+step+"\n\nPassed: "+", ".join(checks)+"\n\nReal Google/Apple authentication is UNVERIFIED (no dedicated provider fixtures).\n")
    raise SystemExit(1)
status={"passed":checks,"failed_stage":None,"provider_coverage":provider,"created":created}
(out/"auth-status.json").write_text(json.dumps(status))
(out/"report.md").write_text("# FamilyHub email signup and persistence UI check\n\n"+"\n".join("- PASS: "+x for x in checks)+"\n\nReal Google/Apple authentication is UNVERIFIED; opening/cancelling is separate boundary coverage.\n\nCreated test data: "+json.dumps(created)+"\n\nNo messages/invites sent; no existing account data changed. Credentials were read only from the private runtime fixture and are omitted.\n")
