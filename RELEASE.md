# Building and publishing releases

The GitHub Actions release workflow builds Android from this repository’s Flutter source and rebrands Linux, Windows, and LG webOS packages from the selected upstream release. Dispatch `Release OnyzTV` to build downloadable workflow artifacts, or push a tag named `onyztv-v<version>` (for example `onyztv-v1.1.4`) to publish a GitHub Release.

## Android signing setup (required)

Android APKs must keep the same private signing key between versions so users can update in place. Never commit the keystore or its password. Configure these **repository Actions secrets** before dispatching or tagging a release:

- `ANDROID_KEYSTORE_BASE64`: base64-encoded JKS or PKCS#12 keystore.
- `ANDROID_KEYSTORE_PASSWORD`: store password.
- `ANDROID_KEY_ALIAS`: signing key alias.
- `ANDROID_KEY_PASSWORD`: key password.

Generate a **new key** locally (never reuse the exposed one). With a recent JDK installed, run:

```sh
keytool -genkeypair -v \
  -keystore onyz-release.jks -storetype JKS \
  -keyalg RSA -keysize 4096 -validity 10000 \
  -alias onyz-release
```

Choose a strong, unique keystore password when prompted; use the same password for the key password if convenient. Keep `onyz-release.jks` and both passwords in a private backup. Do not upload or commit the keystore itself.

In GitHub, open **MeerTech0/OnyzTV → Settings → Secrets and variables → Actions → New repository secret** and add:

- `ANDROID_KEYSTORE_BASE64`: the **one-line base64 encoding** of `onyz-release.jks` (`base64 -w0 onyz-release.jks`; on macOS: `base64 < onyz-release.jks | tr -d '\n'`).
- `ANDROID_KEYSTORE_PASSWORD`: the keystore password you chose.
- `ANDROID_KEY_ALIAS`: `onyz-release` (or the exact alias you specified with `-alias`).
- `ANDROID_KEY_PASSWORD`: the password for that alias.

Enter each as its own secret; never paste these values into chat, issues, commits, or release assets. Once configured, run the **Release OnyzTV** workflow manually with `upstream_version=1.1.4` and `publish_tag=onyztv-v1.1.4` to add source-built Android APKs to the existing release.

The first keystore was mistakenly committed to the public repository history and is compromised. Do not reuse it. APKs signed with the replacement key cannot update any installation signed by the exposed key; those users will need to uninstall the old app before installing the newly signed one.

Samsung Tizen packages are not produced by this workflow because those packages require a device/user-specific Samsung signing certificate. Apple artifacts are also not included in this first automated release workflow.
