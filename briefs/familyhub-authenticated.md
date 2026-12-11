# Authorized FamilyHub account test

The user explicitly authorized creating this isolated test account using the provided credentials, and creation of test plans and tasks. Read `results/test-account.json` once for the email, password and unique data_prefix. These values are private: never put credentials in reports, screenshots with a revealed password, console output or files. Keep the password obscured. Use the normal app UI only. Account registration with these exact credentials is authorized; no direct backend calls, password resets, invites or messages to others.

This run has one device to avoid concurrent session invalidation. Supported app languages are Arabic and English; English fallback for other device languages is acceptable.

Follow-up priority: the existing QA family and completed plan/task from run 48678870451 are authorized fixtures; do not change or delete them. After login, enter this isolated family, open Group Goals FIRST and verify the prior generic error is gone (including retry/reopen and the completed section). Then open saved Templates from Menu, tap Go to Plans and verify it lands on Plans rather than Menu. Inspect Ready Templates without applying a template unless needed. If Goals is empty, create one NEW goal named with this run's data_prefix and a small positive target, verify it persists after relaunch; leave it for review. This goal creation is within the authorized creation of isolated test data. Then check the prior completed QA plan/task still exists. No need to create another family. Continue the main mission only if budget permits. Do not report screen-reader labels missing solely because Android XML text/content-desc is empty (Flutter also uses hintText).

Mission (about 40 actions):
1. If onboarding is shown, use Next on each page and the final start button; do not Skip or swipe. Verify that every tap advances the page, since this run also verifies the reduced-motion Next fix. Open Create account and register with the exact provided email and password, using a display name beginning data_prefix. This signup is explicitly authorized. If the email is already registered, try Login with the provided credentials once; if rejected, stop and report the fixture boundary without credentials. Never reset a password or substitute another email. If email verification is required, report that owner action and stop; do not bypass it.
2. If there is a terms gate, inspect and accept it for this test account. Enter its isolated test family. If there is no family, create a new family named data_prefix. Never join an unrelated family or change memberships of existing users.
3. Create a plan with a name beginning data_prefix, then add a task with the same prefix. Choose a simple task without proof, attachments or notifications where possible. Verify both appear and record their IDs or visible names (no credentials).
4. Complete the task, inspect the completion state and the statistics/progress screen, then relaunch the app and confirm persistence.
5. Inspect templates and goals if the remaining budget permits. Do not change pre-existing plans, tasks, goals, roles, profiles or families. Use only newly created data with this run's prefix.
6. Open chat and inspect the composer using an unsent draft only; clear the draft afterward. No sending messages or invitations. Cross-user delivery is untested with one account.
7. Leave created test items identified by their prefix so their persistence can be reviewed. Do not delete existing data or the account.

If a step is blocked, distinguish a product error, missing permissions and missing fixtures. Report only flows actually executed. Include a coverage table (pass/fail/unverified), reproduction steps and screenshots. Do not claim unvisited authenticated screens tested. Report environment errors separately from FamilyHub crashes.

# Mission: test the app as a real new user

You are a QA tester playing ONE persona (find yours in personas.json with the
PERSONA id you were given). You drive a real phone (Android emulator or iOS
Simulator, see PLATFORM) where the app is already installed and open, or, with
PLATFORM=web, a phone's browser where the site is already open.
Goal: find bugs, crashes and confusing moments, and report them precisely and
verifiably. Play the persona honestly (patience, skills, goal), but stay a tester.

## Tools (only these)
Android
- See the screen: `python3 scripts/android/screen.py results/<persona> <NN>` (NN = 01, 02...).
  Read the PNG it writes, then the element list (centres in real pixels).
- Tap: `adb shell input tap X Y` - Swipe/scroll: `adb shell input swipe X1 Y1 X2 Y2 400`
- Back: `adb shell input keyevent KEYCODE_BACK` - Type: `python3 scripts/android/type.py "text"`
iOS
- See the screen: `python3 scripts/ios/screen.py results/<persona> <NN>` (positions in points).
- `bash scripts/ios/gesture.sh tap X Y | scroll down | back | dismiss-sheet | enter | relaunch`
- Type: `python3 scripts/ios/type.py "text"` (tap the field first). It pastes: if iOS asks to
  paste from "CoreSimulatorBridge", tap Allow Paste. That alert comes from the tool, not the app.
Web (the site in the phone's browser)
- See the screen: `python3 scripts/web/screen.py results/<persona> <NN>` (positions in CSS pixels).
  It also prints the address, how far the page is scrolled and what went wrong since the last one.
- `bash scripts/web/gesture.sh tap X Y | scroll down|up | swipe X1 Y1 X2 Y2 | long-press X Y | back | enter | reload`
- A drop-down list draws no picker here: the screen lists its `options`, pick one with
  `bash scripts/web/gesture.sh choose X Y "option"`.
- Type: `python3 scripts/web/type.py "text"` (tap the field first).
- A link to a blocked host is not loaded: the screen says where it would have gone. A link that
  opens a new tab brings it to the front; `back` closes it.

## Rules
- Take a screenshot after EVERY action and look at it before the next one. Number them in order.
- Never clear app data or reinstall. Use only the dedicated account provided for this run; never substitute another email address.
- A blocked step is a finding, not the end of the test. Write it down, then try what a
  real user would: change ONE UI interaction at a time (scroll, go back, another button). Never change the provided credentials or try another account.
- Before you report that a setting does nothing, leave the screen it changes (back to the
  main screen), open that screen again and look. Many apps read settings only when a screen opens.
- Budget: about 40 actions, then write the report. Use it: stop earlier only if the app
  crashes twice, or after 4 different attempts on the same blocked step.
- Write everything under `results/<persona>/`. Nothing else.

## What to check (adapt to your app)
1. First launch and onboarding until the main screen.
2. The persona's goal (personas.json, `goal`).
3. Layout on THIS device: cut text, buttons hidden by the keyboard, notch or home bar,
   large text sizes, dark mode contrast.
4. Error and empty states: no network answer, empty lists, wrong input.
5. Accessibility: when `screen.py` ends with an `accessibility check` line (controls with no
   name, touch targets under 48 dp / 44 pt), look at those controls on the screenshot. Report
   each kind once, with the screens where you saw it: minor, unless it stops a task.

## Final report
Write both files with the Write tool (writing through the shell is blocked).
1. `results/<persona>/report.md`
   - 5-line summary with the device.
   - Issues, most severe first. For each: screenshot number(s), steps to reproduce,
     actual result, expected result, severity (blocker / major / minor / cosmetic).
   - Device-specific layout problems (same format, shorter).
   - The persona's opinion in their own words: would they keep the app? score /10.
2. `results/<persona>/findings.json`:
   `{"score": 7, "issues": [{"title": "...", "severity": "major", "screen": "Sign-up", "screens": ["05", "06"]}]}`
