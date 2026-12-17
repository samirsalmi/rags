# Getting Rags onto your phone

The setup below is **already done on this machine** — it is written out so it
can be redone on another, and so the choices are on the record.

`export_presets.cfg` exists locally but is **not committed**, and that is
deliberate: Godot writes the keystore path and passwords into it. This repo is
public, so a committed preset is one careless `git add` away from publishing a
signing key. `.gitignore` already covers it.

## What is installed

| Piece | Where | Note |
| --- | --- | --- |
| JDK | `C:\Program Files\Microsoft\jdk-17.0.21.103-hotspot` | Microsoft OpenJDK 17, via `winget` |
| Android SDK | `C:\Users\samir\Android\Sdk` | Command-line tools only — no Android Studio |
| Export templates | `%APPDATA%\Godot\export_templates\4.8.stable` | 36 files, ~2 GB |
| Debug keystore | `%APPDATA%\Godot\keystores\debug.keystore` | alias `androiddebugkey`, password `android` |

> **Not under `AppData\Local`.** The SDK deliberately lives in
> `C:\Users\samir\Android\Sdk`. Tooling that writes a *new* folder directly
> into `%LOCALAPPDATA%` can land in a per-application overlay rather than on
> the real filesystem, which looks like a successful install until something
> outside that application tries to run it. Keeping the SDK out of `AppData`
> avoids the whole class of problem.

## Redoing it elsewhere

**1. A JDK.** Android Studio is not needed — Godot only wants the SDK and a JDK.

```powershell
winget install --id Microsoft.OpenJDK.17 --accept-package-agreements --silent
```

**2. Android SDK command-line tools.** Download
`commandlinetools-win-*_latest.zip` from
<https://developer.android.com/studio#command-line-tools-only> (~136 MB) and
extract so that `sdkmanager.bat` ends up at
`<sdk>\cmdline-tools\latest\bin\sdkmanager.bat`. Google ships the zip with a
plain `cmdline-tools\` folder, so it has to be renamed to `latest`.

**3. Accept the licences, then install the packages.** The versions come from
Godot's own `config.gradle` inside `android_source.zip` — check them there
rather than guessing, because they move with each Godot release. For 4.8:

```powershell
$env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-17.0.21.103-hotspot'
& "$env:USERPROFILE\Android\Sdk\cmdline-tools\latest\bin\sdkmanager.bat" --licenses
& "$env:USERPROFILE\Android\Sdk\cmdline-tools\latest\bin\sdkmanager.bat" "platform-tools" "platforms;android-36" "build-tools;36.1.0"
```

About 413 MB. The **NDK is not needed** — Godot's prebuilt template ships the
native libraries, and the NDK is only required for a custom source build.

**4. A debug keystore.** Every Android build must be signed, even for testing.

```powershell
& "C:\Program Files\Microsoft\jdk-17.0.21.103-hotspot\bin\keytool.exe" -keyalg RSA -genkeypair -alias androiddebugkey -keypass android -keystore debug.keystore -storepass android -dname "CN=Android Debug,O=Android,C=US" -validity 9999 -deststoretype pkcs12
```

**5. Export templates.** In Godot: *Editor → Manage Export Templates → Download
and Install*, or fetch the `.tpz` and unzip its `templates/` folder to
`%APPDATA%\Godot\export_templates\<version>` — the folder must be named exactly
what the archive's `version.txt` says.

**6. Point Godot at it.** *Editor → Editor Settings → Export → Android*: the
SDK path, the JDK path, and the debug keystore. Godot shows a green tick when
it is satisfied.

## The export preset

Already written to `godot/export_presets.cfg`. The settings that matter:

| Setting | Value | Why |
| --- | --- | --- |
| Unique Name | `com.samirsalmi.rags` | Must stay the same forever once on Play |
| Name | Rags | |
| Versions → Code | `1`, going up every Play upload | Play rejects a repeated code |
| Versions → Name | `0.1` | What players see |
| Orientation | Landscape | From `project.godot` |
| Immersive Mode | On | Hides the system bars |
| Architectures | `arm64-v8a` only | Every phone since ~2017; halves the file |
| Use Gradle Build | Off | Prebuilt template, so no NDK needed |

Leave the release keystore blank until you are actually shipping.

> **ETC2/ASTC is required.** Android export refuses to run without
> `rendering/textures/vram_compression/import_etc2_astc=true` in
> `project.godot`. It is set. Textures re-import when it changes, so the first
> build after toggling it is slower.

## Building

```powershell
& $GODOT --headless --path godot --export-debug "Android"
```

Output goes to `build/rags-debug.apk`, signed with the debug keystore. Roughly
26 MB and about 12 seconds. `build/` and `*.apk` are gitignored.

To check a build is sound without a phone:

```powershell
& "$SDK\build-tools\36.1.0\apksigner.bat" verify --print-certs build\rags-debug.apk
& "$SDK\build-tools\36.1.0\aapt2.exe" dump badging build\rags-debug.apk
```

Expect `CN=Android Debug`, `package: name='com.samirsalmi.rags'`,
`minSdkVersion:'24'`, `targetSdkVersion:'36'` and
`native-code: 'arm64-v8a'`.

## Running it on your phone

1. On the phone: *Settings → About phone*, tap **Build number** seven times to
   unlock developer mode.
2. *Settings → Developer options*, turn on **USB debugging**.
3. Plug it in by USB and accept the "Allow USB debugging?" prompt.
4. In Godot, the phone appears in the top-right toolbar. Press the small
   Android icon, or **Ctrl+Shift+R**, and it installs and launches.

Or install the APK directly:

```powershell
& "$SDK\platform-tools\adb.exe" devices
& "$SDK\platform-tools\adb.exe" install -r build\rags-debug.apk
```

If the phone does not show up, `adb devices` is the place to look.
"unauthorized" means the prompt on the phone was missed.

## What to check on every build

From the production plan's phone check — a build is not done until it has
passed these:

- [ ] Runs in landscape, no stretched or blurry pixels
- [ ] Every button is comfortably thumb-sized
- [ ] Nothing important hides behind a notch or the gesture bar
- [ ] Still playable on a small screen
