"""Provider UI boundaries only, no account credentials and no model usage."""
import json,os,re,subprocess,time
from pathlib import Path
UDID=os.environ["UDID"];out=Path("results")/os.environ["PERSONA"]
out.mkdir(parents=True,exist_ok=True)
results={};stage="onboarding";width=375;height=667

def run(*a):
    p=subprocess.run(list(a),capture_output=True,timeout=60)
    if p.returncode:raise RuntimeError("device_command_failed")
    return p.stdout

def ui():
    global width,height
    try:d=json.loads(run("axe","describe-ui","--udid",UDID))
    except (RuntimeError,ValueError,subprocess.TimeoutExpired):return []
    root=d[0] if isinstance(d,list) and d else d
    if isinstance(root,dict):
        f=root.get("frame") or {}
        if f.get("width",0)>=300:width=f["width"];height=f["height"]
    acc=[]
    def walk(n):
        if isinstance(n,list):
            for x in n:walk(x)
        elif isinstance(n,dict):
            text=(n.get("AXLabel") or n.get("title") or "").strip();f=n.get("frame") or {}
            if text and f and f.get("width",0)>0 and f.get("height",0)>0:
                x=f.get("x",0)+f["width"]/2;y=f.get("y",0)+f["height"]/2
                if 0<=x<=width and 0<=y<=height:acc.append((text,x,y,n.get("type",n.get("role_description",""))))
            walk(n.get("children") or [])
    walk(d);return acc

def shot(name):
    run("python3","scripts/ios/screen.py",str(out),name)
    (out/(name+".json")).write_text(json.dumps({"labels":[x[0] for x in ui()]}))

def tap(pattern,scroll=False):
    for _ in range(6 if scroll else 1):
        ms=[x for x in ui() if re.search(pattern,x[0],re.I)]
        ms.sort(key=lambda x:x[3] not in ("Button","Link"))
        if ms:
            run("bash","scripts/ios/gesture.sh","tap",str(round(ms[0][1])),str(round(ms[0][2])));return True
        if scroll:run("bash","scripts/ios/gesture.sh","scroll","down")
    return False

def expect(pattern,seconds=40):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if any(re.search(pattern,x[0],re.I) for x in ui()):return
        time.sleep(2)
    raise RuntimeError("expected_screen_missing")

try:
    expect(r"^Next$|^Let's start$|^Login$",90)
    for _ in range(4):
        if any(x[0]=="Login" for x in ui()):break
        if not tap(r"^Next$|^Let's start$",True):raise RuntimeError("onboarding_control_missing")
    expect(r"^Login$")
    for provider in ("Apple","Google"):
        stage=provider.lower()+"_boundary"
        if not tap(r"^Continue with "+provider+"$",True):
            results[provider]={"button":"NOT_REACHABLE","real_auth":"UNVERIFIED"};continue
        time.sleep(6);shot(provider.lower()+"-opened")
        labels=[x[0] for x in ui()]
        cancel_visible=any(re.fullmatch(r"Cancel|Annuler|Not Now|Pas maintenant|Done|Terminé|Close|Fermer",s,re.I) for s in labels)
        results[provider]={"button":"TAPPED","cancel_control":"OBSERVED" if cancel_visible else "NOT_OBSERVED","real_auth":"UNVERIFIED_no_provider_account_or_owner_verification"}
        if provider=="Apple" and any("Vous devez vous connecter" in x or "sign in" in x.lower() and "settings" in x.lower() for x in labels):
            results[provider]["prerequisite"]="APPLE_ACCOUNT_IN_DEVICE_SETTINGS_REQUIRED"
        dismissed=False
        if cancel_visible:
            dismissed=tap(r"^(Cancel|Annuler|Not Now|Pas maintenant|Done|Terminé|Close|Fermer)$")
        if not any(re.fullmatch(r"Login",x[0],re.I) for x in ui()):
            # Returning to the app via relaunch is recovery, not successful cancellation.
            run("bash","scripts/ios/gesture.sh","relaunch")
            results[provider]["recovery"]="APP_RELAUNCH"
        expect(r"^Login$")
        results[provider]["return_to_login"]="OBSERVED"
        results[provider]["cancel_action"]="TAPPED" if dismissed else "UNVERIFIED"
        shot(provider.lower()+"-returned")
    stage="complete"
except Exception:
    try:shot("failure-"+stage)
    except Exception:pass
finally:
    status={"provider_coverage":results,"failed_stage":None if stage=="complete" else stage,"real_login_or_data_persistence":"UNVERIFIED_no_dedicated_provider_fixtures"}
    (out/"provider-status.json").write_text(json.dumps(status))
    (out/"report.md").write_text("# iOS provider boundary check\n\n"+json.dumps(status,indent=2)+"\n\nNo provider credentials were supplied or entered. No new account, family, plan, task or message was created. A button or sheet opening does not prove Apple/Google authentication or saving data. Recovery via app relaunch is not cancellation success. See each screenshot for the actual native UI/error.\n")
if stage!="complete":raise SystemExit(1)
