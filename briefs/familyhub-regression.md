# FamilyHub regression verification

Test the uploaded FamilyHub revision after fixes. Supported app languages are Arabic and English. French and German devices may fall back to English; do not report that fallback as a missing translation. Arabic devices must start in Arabic with RTL layout. Devices in dark mode must start with a dark app appearance unless a user explicitly changes the app preference.

First verify these regressions with numbered screenshots:
1. Initial language and direction match the supported device locale. Test the visible Arabic/English language control on login and confirm the choice survives relaunch.
2. Onboarding Next and final start labels fit completely, especially at the iPad accessibility text size. Scroll if necessary and finish onboarding.
3. Login and registration are reachable on small screens. Scroll to the registration link and back; check each link appears once, with no duplicated words.
4. On Login, submit empty inputs and then correct the email and password. Required errors must update while typing. Do the same on Register without submitting a valid account. Check that the terms and privacy links are reachable.
5. Open password recovery, submit an empty and malformed email only. A clear inline validation message must appear, no success state should appear, and the form must remain available. Do not submit a valid email or send recovery mail.
6. Focus the login email, open and close recovery, then open Register and return. The keyboard must not reopen unexpectedly. With the keyboard visible, the primary action and registration route must remain reachable by scrolling or keyboard dismissal.
7. Verify that email/password controls, the password visibility action, and back buttons have meaningful accessible names. Use each control once. On Android, an empty EditText text/content-desc in UIAutomator XML alone is not proof of a missing accessible name: Flutter exports its field label through AccessibilityNodeInfo.hintText, which this XML capture may omit. Mark that case unverified without a real screen-reader check. Do not change a named field into an unnamed-field finding based only on this tool warning.

On an iPhone, also check for duplicated or overlapping provider buttons after empty Login validation, entering an email and opening/closing recovery. Confirm the typed email is retained. If it appears, record the frames and repeat once after relaunch; do not treat a single transition frame as persistent duplication. With large accessibility text, scroll the page to its primary action. This app currently targets iPhone only; iPad compatibility-window input coordinates are not valid evidence of an unreachable control.

Keep the full mission to about 35 actions; prioritize the above checks over generic exploration. Report each check as passed, failed or unverified, citing screenshots. Distinguish a confirmed failure from a test environment limitation.

No test account has been provided to this run. Do not create accounts, submit valid contact details, send messages or invitations, or modify existing backend data. Authenticated features are outside coverage and their login boundary is not an app bug. Do not claim them tested.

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
- Never clear app data or reinstall. Never use a real e-mail: use the test address pattern
  given in your persona (`email`), or `success+<persona>@simulator.amazonses.com`.
- A blocked step is a finding, not the end of the test. Write it down, then try what a
  real user would: change ONE thing at a time (another e-mail such as `<persona>@example.com`,
  all lower case, a longer password, scroll, go back, another button) until you get through.
- Before you report that a setting does nothing, leave the screen it changes (back to the
  main screen), open that screen again and look. Many apps read settings only when a screen opens.
- Budget: about 30 actions, then write the report. Use it: stop earlier only if the app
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
