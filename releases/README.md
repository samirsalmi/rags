# Builds

`rags-0.1-debug.apk` — the milestone 1 demo, built from the commit that added
it. Debug build: signed with a throwaway debug key, so Android will warn that
it comes from an unknown developer. That warning is expected and is not a
problem; it only means the APK is not signed with a Play Store key.

- `com.samirsalmi.rags`, version 0.1
- arm64-v8a, minSdk 24 (Android 7 and up), targetSdk 36
- About 26 MB

Install by copying it to the phone and tapping it, allowing "install unknown
apps" for whichever app you open it from. Or over USB:

```powershell
adb install -r rags-0.1-debug.apk
```

Being a debug build, the hidden test menu is reachable: tap the top-left
corner three times within a second.

> **This folder is a stopgap.** Committed binaries live in the repository's
> history forever, so every clone pays for them. One build is fine; a habit of
> it is not. Once `gh auth login` has been run once, future builds should go
> to GitHub Releases instead:
>
> ```powershell
> gh release create v0.1.1 build\rags-debug.apk --title "Rags 0.1.1" --notes "..."
> ```
>
> See `../docs/android-export.md` for how builds are produced.
