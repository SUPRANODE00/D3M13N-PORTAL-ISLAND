# Build the Glass OS APK (Erik, with your own signing key)

by ERIK IVAN RIVERA AKA "S𖤐S" DBA "D3M13N 𖤐 CAPSULECRAFT"

Prerequisites: JDK 17+, Android SDK, Node.js. Never share your keystore
or its password with anyone, including in chat.

Note: live icons are SVG; PNG icons (192/512/maskable) are in the
app zip under `assets/` — host the PNGs and point the manifest at
them if Bubblewrap requires PNG.

## Route A — Bubblewrap (TWA, recommended)
    npm i -g @bubblewrap/cli
    bubblewrap init --manifest https://supranode00.github.io/D3M13N-PORTAL-ISLAND/glass-os.webmanifest
    bubblewrap build
This produces a signed APK/AAB using a keystore you create locally.
For the TWA to open full-screen, publish the generated
`.well-known/assetlinks.json` fingerprint file on the host domain root.

## Route B — Capacitor
    npm i @capacitor/core @capacitor/cli @capacitor/android
    npx cap init "D3M13N Glass OS" com.d3m13n.capsulecraft.glassos
    npx cap add android
    npx cap open android   # build/sign in Android Studio

Trial remains FREE; full-version amount and update fees are UNSET and
no payment is collected by the app.
