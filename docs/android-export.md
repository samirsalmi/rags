# Getting Rags onto your phone

Written out as settings to click rather than committed as `export_presets.cfg`,
and that is deliberate: Godot writes your **keystore path and passwords** into
that file. The repo is public, so a committed preset is one careless `git add`
away from publishing your signing key. Keep it untracked — `.gitignore` already
covers it.

Do this once. After that, exporting is one button.

## One-time setup

**1. Android build tools.** Install [Android Studio](https://developer.android.com/studio).
You do not need to open a project in it; Godot only wants the SDK it ships with.

**2. Point Godot at it.** In Godot: *Editor → Editor Settings → Export → Android*.
Set **Android SDK Path**, usually:

```
C:\Users\samir\AppData\Local\Android\Sdk
```

Godot shows a green tick when it is happy.

**3. A debug keystore.** Every Android build must be signed, even for testing.
Generate one with the JDK that came with Android Studio:

```powershell
& "$env:LOCALAPPDATA\Android\Sdk\..\..\Programs\Android Studio\jbr\bin\keytool.exe" -keyalg RSA -genkeypair -alias androiddebugkey -keypass android -keystore debug.keystore -storepass android -dname "CN=Android Debug,O=Android,C=US" -validity 9999 -deststoretype pkcs12
```

If `keytool` is not there, find it under your Android Studio install in
`jbr\bin\keytool.exe`. Put `debug.keystore` somewhere outside the repo —
`C:\Users\samir\.android\debug.keystore` is the conventional spot.

Then in *Editor Settings → Export → Android*, set **Debug Keystore** to that
file, with user `androiddebugkey` and password `android`.

**4. Export templates.** In Godot: *Editor → Manage Export Templates → Download
and Install*. About 800 MB.

## The export preset

*Project → Export → Add → Android*, then:

| Setting | Value | Why |
| --- | --- | --- |
| Unique Name | `com.samirsalmi.rags` | Must stay the same forever once on Play |
| Name | Rags | |
| Versions → Code | `1`, going up every Play upload | Play rejects a repeated code |
| Versions → Name | `0.1.0` | What players see |
| Screen → Orientation | Landscape | Matches `project.godot` |
| Screen → Immersive Mode | On | Hides the system bars |
| Architectures | `arm64-v8a` only | Every phone since ~2017; halves the file |
| Texture Format | Leave default | Irrelevant for 2D pixel art |

Leave the release keystore blank until you are actually shipping.

## Running it on your phone

1. On the phone: *Settings → About phone*, tap **Build number** seven times to
   unlock developer mode.
2. *Settings → Developer options*, turn on **USB debugging**.
3. Plug it in by USB and accept the "Allow USB debugging?" prompt.
4. In Godot, the phone appears in the top-right toolbar. Press the small
   Android icon, or **Ctrl+Shift+R**, and it installs and launches.

If the phone does not show up, check `adb devices` from the SDK's
`platform-tools` folder. "unauthorized" means you missed the prompt on the
phone.

## What to check on every build

From the production plan's phone check — a build is not done until it has
passed these:

- [ ] Runs in landscape, no stretched or blurry pixels
- [ ] Every button is comfortably thumb-sized
- [ ] Nothing important hides behind a notch or the gesture bar
- [ ] Still playable on a small screen
