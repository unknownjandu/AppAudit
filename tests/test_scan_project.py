import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
SCRIPT = ROOT / "scripts" / "scan_project.py"
SPEC = importlib.util.spec_from_file_location("scan_project", SCRIPT)
scanner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scanner)


class ScannerTests(unittest.TestCase):
    def files(self, contents):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root = Path(work.name)
        for name, content in contents.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        return root

    def test_native_build(self):
        report = scanner.scan_project(FIX / "native")
        self.assertEqual(report["projectTypes"], ["Native Android"])
        self.assertEqual(report["build"], dict(minSdk=26, targetSdk=35, compileSdk=36, versionCode=42,
            versionName="2.4", applicationId="org.example.trails", signingConfig="configured reference",
            minifyEnabled=True))
        self.assertEqual(report["findings"][0]["rule"], "BUILD-01")
        self.assertEqual(report["findings"][0]["line"], 8)
        self.assertEqual({s["name"] for s in report["sdks"]}, {"Google Play Billing", "Firebase Crashlytics"})

    def test_xml_and_hygiene_evidence(self):
        r = scanner.scan_project(FIX / "native")
        self.assertEqual([(p["category"], p["line"]) for p in r["permissions"]],
                         [("Normal", 2), ("Restricted/High-Risk", 4), ("Foreground Service", 6)])
        self.assertEqual(r["services"][0]["types"], "mediaPlayback")
        self.assertEqual([(f["rule"], f["line"]) for f in r["findings"] if "Screen.kt" in f["file"]],
                         [("UI-01", 3), ("UI-02", 4)])

    def test_form_factor(self):
        for form in ("wear", "tv", "automotive", "xr"):
            report = scanner.scan_project(FIX / "native", form)
            self.assertFalse(any(f["rule"] == "BUILD-01" for f in report["findings"]))

    def test_flutter_host_and_dependencies(self):
        r = scanner.scan_project(FIX / "flutter")
        self.assertEqual(r["projectTypes"], ["Flutter"])
        self.assertEqual((r["build"]["versionName"], r["build"]["versionCode"]), ("2.3.1", 19))
        self.assertIs(r["build"]["minifyEnabled"], False)
        self.assertEqual({s["name"] for s in r["sdks"]}, {"RevenueCat", "Firebase Auth"})

    def test_expo_and_removed_permissions(self):
        r = scanner.scan_project(FIX / "expo")
        self.assertEqual(r["projectTypes"], ["React Native / Expo"])
        self.assertEqual(r["build"]["applicationId"], "org.example.travel")
        self.assertEqual(r["build"]["targetSdk"], 36)
        self.assertEqual(len(r["permissions"]), 3)
        self.assertFalse(any(f["rule"] == "PERM-01" for f in r["findings"]))
        self.assertEqual({s["name"] for s in r["sdks"]}, {"RevenueCat", "Sentry"})
        for s in r["sdks"]:
            self.assertIsNone(s["collected"])
            self.assertIsNone(s["shared"])

    def test_js_literals(self):
        root = self.files({"app.config.js": """export default {
  android: {package: 'org.example.app', permissions: ['CAMERA'], versionCode: 77},
  plugins: [['expo-build-properties', {android: {targetSdkVersion: 36}}]], // release
};"""})
        r = scanner.scan_project(root)
        self.assertEqual(r["build"]["versionCode"], 77)
        self.assertEqual(r["build"]["targetSdk"], 36)
        self.assertEqual(r["permissions"][0]["name"], "android.permission.CAMERA")

    def test_dynamic_config_is_never_executed(self):
        root = self.files({"app.config.js": "require('fs').writeFileSync('ran','1'); module.exports = makeConfig();",
                           "app.json": '{"expo":{"android":{"versionCode":1}}}'})
        r = scanner.scan_project(root)
        self.assertIsNone(r["build"]["versionCode"])
        self.assertTrue(any("dynamic Expo" in x for x in r["limitations"]))
        self.assertFalse((root / "ran").exists())

    def test_groovy_root_ext(self):
        root = self.files({"android/build.gradle": "ext {\n targetSdkVersion = 36\n}",
                           "android/app/build.gradle": "android { defaultConfig { targetSdkVersion rootProject.ext.targetSdkVersion } }"})
        self.assertEqual(scanner.scan_project(root)["build"]["targetSdk"], 36)

    def test_root_plugin_declaration_is_not_shipping_app(self):
        root = self.files({"build.gradle.kts": 'plugins { id("com.android.application") version "9.0.0" apply false }',
                           "app/build.gradle.kts": "android { defaultConfig { targetSdk = 35 } }"})
        self.assertEqual(scanner.scan_project(root)["findings"][0]["severity"], "BLOCKER")

    def test_unknown_and_malformed(self):
        root = self.files({"app/build.gradle.kts": "android { defaultConfig { targetSdk = libs.target.get() } }",
                           "src/main/AndroidManifest.xml": "<manifest",
                           "node_modules/pkg/package.json": '{"dependencies":{"react-native-onesignal":"1"}}'})
        r = scanner.scan_project(root)
        self.assertIsNone(r["build"]["targetSdk"])
        self.assertTrue(any("ParseError" in x for x in r["limitations"]))
        self.assertEqual(r["sdks"], [])

    def test_used_catalog_alias_only(self):
        root = self.files({"gradle/libs.versions.toml": '[libraries]\nerrors = { module = "io.sentry:sentry-android" }\npush = "com.onesignal:OneSignal:1"',
                           "app/build.gradle.kts": "dependencies { implementation(libs.errors) }"})
        r = scanner.scan_project(root)
        self.assertEqual([s["name"] for s in r["sdks"]], ["Sentry"])
        self.assertEqual(r["sdks"][0]["evidence"][0]["catalog"]["line"], 2)

    def test_computed_gradle_and_named_release(self):
        root = self.files({"app/build.gradle.kts": '''android {
  defaultConfig { targetSdk = 35 + 1 }
  buildTypes { getByName("release") { isMinifyEnabled = true } }
}'''})
        build = scanner.scan_project(root)["build"]
        self.assertIsNone(build["targetSdk"])
        self.assertIs(build["minifyEnabled"], True)

    def test_active_expo_config_and_exact_locations(self):
        root = self.files({"app.config.json": '''{
  "extra": {"package":"old", "permissions":["CAMERA"]},
  "android": {"package":"org.example.release",
              "permissions":["CAMERA"]},
  "plugins":[["expo-build-properties", {"android": {"enableMinifyInReleaseBuilds":true}}]]
}''', "app.json": '{"expo":{"android":{"permissions":["READ_MEDIA_IMAGES"]}}}'})
        r = scanner.scan_project(root)
        self.assertEqual(r["build"]["applicationId"], "org.example.release")
        self.assertIs(r["build"]["minifyEnabled"], True)
        self.assertEqual([(p["name"], p["line"]) for p in r["permissions"]], [("android.permission.CAMERA", 4)])

    def test_debug_config_and_source_sets(self):
        root = self.files({"app/build.gradle": "android { buildTypes { debug { debuggable true }\nrelease { signingConfig signingConfigs.debug } } }",
                           "app/src/debug/AndroidManifest.xml": '<manifest xmlns:a="http://schemas.android.com/apk/res/android"><application a:debuggable="true"/></manifest>'})
        r = scanner.scan_project(root)
        self.assertEqual([f["rule"] for f in r["findings"]], ["BUILD-03"])

    def test_declaration_comparison(self):
        root = self.files({"answers.json": '{"privacyPolicyUrl":"","dataSafety":{"collectsOrShares":false}}'})
        r = scanner.scan_project(FIX / "expo", declarations=root / "answers.json")
        self.assertEqual(r["findings"][0]["rule"], "DATA-02")
        self.assertEqual(sum(f["rule"] == "DATA-01" for f in r["findings"]), 2)
        with self.assertRaises(ValueError):
            scanner.scan_project(FIX / "expo", declarations=ROOT / "templates/play-declarations.example.json")

    def test_deterministic_cli(self):
        args = [sys.executable, str(SCRIPT), str(FIX / "expo")]
        a = subprocess.check_output(args)
        self.assertEqual(a, subprocess.check_output(args))
        self.assertEqual(json.loads(a)["build"]["targetSdk"], 36)
        root = self.files({})
        result = subprocess.run([*args[:-1], str(root)], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["projectTypes"], [])

    def test_declared_submission_scope_and_cli_override(self):
        p = self.files({"answers.json": '{"scope":{"formFactor":"wear","package":"org.example.trails","versionCode":42}}'})
        answers = p / "answers.json"
        self.assertEqual(scanner.scan_project(FIX / "native", declarations=answers)["submission"]["targetFloor"], 35)
        self.assertEqual(scanner.scan_project(FIX / "native", "mobile", answers)["submission"]["targetFloor"], 36)
        for scope in ({"package": "wrong.package"}, {"versionCode": 43}, {"formFactor": "watch-device"}):
            answers.write_text(json.dumps({"scope": scope}), encoding="utf-8")
            with self.assertRaises(ValueError):
                scanner.scan_project(FIX / "native", declarations=answers)

    def test_form_contradictions_and_citations(self):
        p = self.files({"answers.json": '''{
  "privacyPolicyUrl": "  ",
  "deletionUrl": "",
  "dataSafety": {
    "collectsOrShares": false,
    "accountCreation": ["Username and password"],
    "data": [{"type": "Email address", "collected": true}]
  }
}'''})
        answers = p / "answers.json"
        findings = scanner.scan_project(FIX / "native", declarations=answers)["findings"]
        self.assertEqual({(f["rule"], f["line"]) for f in findings if f["file"].endswith("answers.json")},
                         {("DATA-02", 2), ("DATA-03", 3), ("DATA-01", 5)})
        answers.write_text('{"privacyPolicyUrl":null,"deletionUrl":null,"dataSafety":null}', encoding="utf-8")
        self.assertFalse(any(f["file"].endswith("answers.json") for f in
                             scanner.scan_project(FIX / "native", declarations=answers)["findings"]))

    def test_release_sources_exclude_test_only_signals(self):
        root = self.files({"package.json": '{"dependencies":{"react-native":"1"}}',
                           "src/Checkout.tsx": 'const api = "http://localhost:3000";',
                           "src/Checkout.test.tsx": 'const api = "http://localhost:3000";',
                           "test/example.dart": "final email = 'test@example.com';",
                           "integration_test/other/app.json": '{"expo":{"android":{"versionCode":13}}}'})
        r = scanner.scan_project(root)
        self.assertEqual([f["file"] for f in r["findings"]], ["src/Checkout.tsx"])
        self.assertIsNone(r["build"]["versionCode"])

    def test_gradle_text_is_not_configuration(self):
        root = self.files({"app/build.gradle.kts": '''android {
    defaultConfig {
        val message = "targetSdk = 31"
        targetSdk = 36
    }
    buildTypes { release { val label = "debuggable true" } }
}'''})
        r = scanner.scan_project(root)
        self.assertEqual(r["build"]["targetSdk"], 36)
        self.assertEqual(r["findings"], [])

    def test_bare_react_native_end_to_end(self):
        root = self.files({"package.json": '{"dependencies":{"react-native":"0.83","@stripe/stripe-react-native":"1"}}',
                           "app.json": '{"name":"Shop","displayName":"Shop"}',
                           "android/app/build.gradle": 'android { defaultConfig { targetSdkVersion 36 } }',
                           "src/CheckoutScreen.tsx": "// FIXME finish confirmation"})
        process = subprocess.run([sys.executable, str(SCRIPT), str(root)], check=True, capture_output=True)
        report = json.loads(process.stdout)
        self.assertEqual(report["projectTypes"], ["React Native / Expo"])
        self.assertEqual(report["build"]["targetSdk"], 36)
        self.assertEqual(report["sdks"][0]["name"], "Stripe")
        self.assertEqual([(f["severity"], f["file"], f["line"]) for f in report["findings"]],
                         [("MAYBE", "src/CheckoutScreen.tsx", 1)])

    def test_document_contract(self):
        rules = list((ROOT / "references/rules").glob("*/*.md"))
        self.assertGreaterEqual(len(rules), 24)
        ids = set()
        checklist_dir = ROOT / "references/checklists"
        linked_rules = set()
        for checklist in checklist_dir.glob("*.md"):
            for path in re.findall(r"\]\((\.\./rules/[^)]+)\)", checklist.read_text(encoding="utf-8")):
                linked_rules.add((checklist_dir / path).resolve())
        self.assertEqual(set(rules), linked_rules)
        for rule in rules:
            src = rule.read_text(encoding="utf-8")
            rule_id = re.search(r"(?m)^policy_id: (\S+)$", src)[1]
            self.assertNotIn(rule_id, ids)
            ids.add(rule_id)
            self.assertRegex(src, r"(?m)^severity: (BLOCKER|WARNING|MAYBE)$")
            for header in ("What to Check", "How to Detect", "Auto-Fix / Resolution", "Example Rejection"):
                self.assertIn("## " + header, src)
            self.assertEqual(src.count("\nBefore\n"), 3)
            self.assertEqual(src.count("\nAfter\n"), 3)
            self.assertRegex(src, r'(?m)^last_verified: "\d{4}-\d{2}"$')
            self.assertIn("**Policy reference**", src)
            for lang in ("kotlin", "dart", "typescript"):
                self.assertGreaterEqual(src.count("```" + lang), 2)
        for doc in ROOT.rglob("*.md"):
            for target in re.findall(r"\[[^\]]+\]\(([^ )]+)\)", doc.read_text(encoding="utf-8")):
                if "://" not in target and not target.startswith("#"):
                    self.assertTrue((doc.parent / target.split("#")[0]).exists(), f"{doc.name}: {target}")
        self.assertGreaterEqual(len(scanner.CATALOG), 30)


if __name__ == "__main__":
    unittest.main()
