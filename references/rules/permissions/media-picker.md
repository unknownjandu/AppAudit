---
policy_id: PERM-01
severity: BLOCKER
category: permissions
last_verified: "2026-12"
---

# Use a picker for occasional photo access

**Policy ID** PERM-01 · **Severity** BLOCKER · **Category** permissions

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/16935362) · Last verified 2026-12-02

## What to Check

Broad media access needs a qualifying core use and a Play declaration. An avatar, attachment or occasional upload ordinarily needs only the selected file.

## How to Detect

Inspect the merged manifest for READ_MEDIA_IMAGES and READ_MEDIA_VIDEO, including permissions added by plugins. Trace the upload button and check what happens if the user cancels.

## Auto-Fix / Resolution

Remove unnecessary broad reads, select a system-mediated picker, and handle empty results. In Flutter verify the plugin uses Photo Picker or a scoped document picker on each supported Android version. Inspect Expo's generated manifest and block unused library permissions.

### Kotlin / Android

Before

```kotlin
requestPermissions(arrayOf(Manifest.permission.READ_MEDIA_IMAGES), 1)
```

After

```kotlin
val pick = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri -> uri?.let(onSelected) }
Button(onClick = { pick.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) }) { Text("Choose photo") }
```

### Dart / Flutter

Before

```dart
await Permission.photos.request();
```

After

```dart
final photo = await ImagePicker().pickImage(source: ImageSource.gallery);
if (photo != null) await upload(photo);
```

### TypeScript / React Native or Expo

Before

```typescript
await MediaLibrary.requestPermissionsAsync();
```

After

```typescript
const result = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'] });
if (!result.canceled) await upload(result.assets[0].uri);
```

**Release verification** Upload a single photo after a fresh install with broad media access denied. Confirm the release merge removed broad reads, or verify eligibility and approval for the genuine core use.

## Example Rejection

Illustrative review or preflight outcome: The avatar flow asks to read the whole library and the developer cannot justify broad access.
