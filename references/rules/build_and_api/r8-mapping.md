---
policy_id: BUILD-04
severity: WARNING
category: build_and_api
last_verified: "2026-12"
---

# Match obfuscated crashes to their release mapping

**Policy ID** BUILD-04 · **Severity** WARNING · **Category** build_and_api

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9848633) · Last verified 2026-12-02

## What to Check

When shrinking or obfuscating, retain the matching mapping for every version code. Disabled minification alone is no policy violation. Missing mapping affects diagnosis.

## How to Detect

Read release minifyEnabled or isMinifyEnabled. Find mapping.txt under outputs/mapping for that variant and check App Bundle Explorer for deobfuscation files. Dart split-debug-info and JS source maps are separate artifacts.

## Auto-Fix / Resolution

Preserve mappings before the next build overwrites them. Modern AGP bundles include R8 mapping automatically. Examples show CI archive paths under an artifact root and assume versionCode comes from the release manifest.

### Kotlin / Android

Before

```kotlin
mapping.copyTo(File(archive, "mapping.txt"), overwrite = true)
```

After

```kotlin
mapping.copyTo(File(archive, "$versionCode-mapping.txt"))
```

### Dart / Flutter

Before

```dart
await mapping.copy('$archive/mapping.txt');
```

After

```dart
await mapping.copy('$archive/$versionCode-mapping.txt');
```

### TypeScript / React Native or Expo

Before

```typescript
copyFileSync(mapping, join(archive, 'mapping.txt'));
```

After

```typescript
copyFileSync(mapping, join(archive, versionCode + '-mapping.txt'));
```

**Release verification** Retrace a known obfuscated test stack with that version's mapping. Symbolicate Flutter AOT and Hermes reports with their own matched outputs when applicable.

## Example Rejection

Illustrative review or preflight outcome: Release engineering cannot resolve a crash in checkout because the mapping for this version was overwritten.
