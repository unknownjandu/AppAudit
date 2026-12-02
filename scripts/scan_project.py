"""Offline Play submission inventory. Inspect one application checkout at a time."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent.parent
EXPO_CONFIGS = ("app.config.ts", "app.config.js", "app.config.json", "app.json")
CATALOG = json.loads((HERE / "references/sdk-fingerprints.json").read_text(encoding="utf-8"))
PACKAGES = {pkg: sdk for sdk in CATALOG for pkg in sdk["packages"]}
FLOORS = {"mobile": 36, "wear": 35, "automotive": 35, "tv": 34, "xr": 34}
FIELDS = ("minSdk", "targetSdk", "compileSdk", "versionCode", "versionName",
          "applicationId", "signingConfig", "minifyEnabled")
IGNORE = {".git", ".gradle", ".dart_tool", "node_modules", "build", "dist", "ios",
          "Pods", ".expo", ".venv", "coverage", ".claude", ".agents", ".cursor", ".gemini",
          "__tests__", "androidTest", "test", "tests", "integration_test", "testFixtures"}
ANDROID = "{http://schemas.android.com/apk/res/android}"
TOOLS = "{http://schemas.android.com/tools}"
HIGH = set("""READ_MEDIA_IMAGES READ_MEDIA_VIDEO ACCESS_BACKGROUND_LOCATION
QUERY_ALL_PACKAGES MANAGE_EXTERNAL_STORAGE REQUEST_INSTALL_PACKAGES READ_SMS RECEIVE_SMS
SEND_SMS READ_CALL_LOG WRITE_CALL_LOG PROCESS_OUTGOING_CALLS USE_FULL_SCREEN_INTENT
USE_EXACT_ALARM READ_MEDIA_AUDIO READ_CONTACTS WRITE_CONTACTS ACCESS_FINE_LOCATION
ACCESS_COARSE_LOCATION RECORD_AUDIO CAMERA READ_PHONE_STATE READ_EXTERNAL_STORAGE
WRITE_EXTERNAL_STORAGE BODY_SENSORS BODY_SENSORS_BACKGROUND""".split())
NORMAL = set("INTERNET ACCESS_NETWORK_STATE ACCESS_WIFI_STATE VIBRATE WAKE_LOCK RECEIVE_BOOT_COMPLETED".split())
PERM_RULE = {"READ_MEDIA_IMAGES": "PERM-01", "READ_MEDIA_VIDEO": "PERM-01",
             "ACCESS_BACKGROUND_LOCATION": "PERM-02", "QUERY_ALL_PACKAGES": "PERM-03"}
HYGIENE = {
    "work marker": (r"\b(?:TODO|FIXME)\b", "MAYBE", "UI-01"),
    "sample content": (r"lorem ipsum|test@example\.com", "WARNING", "UI-01"),
    "loopback endpoint": (r"(?:https?|wss?)://(?:localhost|10\.0\.2\.2|127\.0\.0\.1)\b", "WARNING", "UI-02"),
}
# Preserve line/character offsets while removing comments outside strings.
LEX = re.compile(r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|//[^\n]*|/\*[\s\S]*?\*/""")
def blank(value):
    return re.sub(r"[^\n]", " ", value)


def uncomment(source):
    return LEX.sub(lambda m: blank(m[0]) if m[0].startswith("/") else m[0], source)


def code_matches(pattern, source):
    """Match DSL names outside literals while retaining quoted argument values."""
    masked = LEX.sub(lambda m: blank(m[0]), source)
    return (m for m in re.finditer(pattern, source) if not masked[m.start()].isspace())


def location(path, source, offset):
    return {"file": path, "line": source.count("\n", 0, offset) + 1}


def json_lines(source):
    """Index value locations by object/array path in already validated JSON."""
    tokens = iter(re.finditer(r'"(?:\\.|[^"\\])*"|[{}\[\],:]|[^{}\[\],:\s]+', source))
    lines = {}
    line = 1
    last = 0

    def visit(path, token):
        nonlocal line, last
        line += source.count("\n", last, token.start())
        last = token.start()
        lines[path] = line
        if token[0] == "{":
            key = next(tokens)
            while key[0] != "}":
                next(tokens)  # colon
                visit((*path, json.loads(key[0])), next(tokens))
                key = next(tokens)
                if key[0] == ",":
                    key = next(tokens)
        elif token[0] == "[":
            value = next(tokens)
            index = 0
            while value[0] != "]":
                visit((*path, index), value)
                index += 1
                value = next(tokens)
                if value[0] == ",":
                    value = next(tokens)

    visit((), next(tokens))
    return lines


def block(source, name):
    """Return direct DSL block contents with their original offsets preserved."""
    masked = LEX.sub(lambda m: blank(m[0]), source)
    match = re.search(r"\b" + name + r"\s*\{", masked)
    if not match:
        return ""
    depth = 1
    for token in re.finditer(r"[{}]", masked[match.end():]):
        depth += 1 if token[0] == "{" else -1
        if not depth:
            end = match.end() + token.start()
            return blank(source[:match.end()]) + source[match.end():end]
    return ""


def literal(token):
    if token is None:
        return None
    if re.fullmatch(r"-?\d+", token):
        return int(token)
    if token in ("true", "false"):
        return token == "true"
    if len(token) >= 2 and token[0] == token[-1] and token[0] in "\"'" and "$" not in token:
        return token[1:-1]
    return None


def new_report(form):
    return {"schemaVersion": 1, "projectTypes": [], "submission": {"formFactor": form, "targetFloor": FLOORS[form]},
            "build": dict.fromkeys(FIELDS), "buildEvidence": {}, "permissions": [], "services": [],
            "sdks": [], "findings": [], "limitations": [], "nativeLibraries": []}


class Scan:
    def __init__(self, root, form):
        self.root = root
        self.report = new_report(form)
        self.types = set()
        self.facts = {}
        self.sdks = {}
        self.application_modules = set()
        self.gradle_constants = {}
        self.references = []
        self.catalog_aliases = {}
        self.catalog_uses = []

    def finding(self, rule, severity, message, loc):
        self.report["findings"].append(dict(rule=rule, severity=severity, message=message, **loc))

    def fact(self, key, value, loc, priority, expression=False):
        self.facts.setdefault(key, []).append((priority, value, loc, expression))

    def sdk(self, pkg, loc):
        item = PACKAGES.get(pkg)
        if item:
            row = self.sdks.setdefault(item["name"], {
                "name": item["name"], "candidateDataTypes": item["dataTypes"], "verify": item["verify"],
                "collected": None, "shared": None, "evidence": []})
            row["evidence"].append(dict(package=pkg, **loc))

    def permission(self, name, loc, origin, **attrs):
        short = name.removeprefix("android.permission.")
        if short.startswith("FOREGROUND_SERVICE"):
            category = "Foreground Service"
        elif short in HIGH or short.startswith("health."):
            category = "Restricted/High-Risk"
        elif short in NORMAL:
            category = "Normal"
        else:
            category = "Other/verify protection level"
        self.report["permissions"].append(dict(name=name, category=category, origin=origin, **loc, **attrs))
        if short in PERM_RULE and attrs.get("operation") != "remove":
            self.finding(PERM_RULE[short], "MAYBE", f"Verify release use and declaration for {short}.", loc)

    def manifest(self, path, src):
        self.types.add("Native Android")
        doc = ET.fromstring(src)
        clean = re.sub(r"<!--[\s\S]*?-->", lambda m: blank(m[0]), src)
        tags = iter(re.finditer(r"<(?![!?/])[\w.:-]+(?=[\s/>])", clean))
        for node, tag in zip(doc.iter(), tags):
            loc = location(path, src, tag.start())
            attr = lambda key: node.get(ANDROID + key)
            if node.tag.startswith("uses-permission") and attr("name"):
                self.permission(attr("name"), loc, "manifest", maxSdkVersion=attr("maxSdkVersion"),
                                operation=node.get(TOOLS + "node", "merge"))
            if node.tag == "service":
                self.report["services"].append(dict(name=attr("name"), types=attr("foregroundServiceType"), **loc))
            if node.tag == "application" and attr("debuggable") == "true":
                self.finding("BUILD-03", "WARNING", "Manifest enables debugging. Confirm final release merge.", loc)
            if node.tag == "uses-sdk":
                for key in ("minSdk", "targetSdk"):
                    if attr(key + "Version"):
                        self.fact(key, literal(attr(key + "Version")), loc, 0)

    def gradle(self, path, source):
        src = uncomment(source)
        for match in re.finditer(r"(?m)^[ \t]*(minSdkVersion|targetSdkVersion|compileSdkVersion)\s*=\s*(\d+)\s*$", src):
            self.gradle_constants.setdefault(match[1], []).append(
                (int(match[2]), location(path, src, match.start())))
        for m in code_matches(r"""(?m)\b(?:implementation|api|runtimeOnly|releaseImplementation|platform)\s*[\s(]*["']([\w.-]+:[\w.-]+)(?::[^"']*)?["']""", src):
            self.sdk(m[1], location(path, src, m.start(1)))
        for m in re.finditer(r"\b(?:implementation|api|runtimeOnly|releaseImplementation)\s*[\s(]*libs\.([\w.]+)", src):
            self.catalog_uses.append((m[1], location(path, src, m.start(1))))
        android = block(src, "android")
        is_app = (re.search(r"\bapplicationId\b", android) or Path(path).parent.name == "app"
                  or (android and ("com.android.application" in src or "libs.plugins.android.application" in src)))
        if not is_app:
            return
        self.types.add("Native Android")
        self.application_modules.add(path)
        default = block(src, "defaultConfig")
        build_types = block(src, "buildTypes")
        release = block(build_types, "release")
        if not release:
            named = re.search(r"""\b(?:getByName|named)\(\s*["']release["']\s*\)\s*\{""", build_types)
            if named:
                # Mask the accessor as a DSL name while preserving source offsets.
                start, end = named.span()
                alias = "release".ljust(end - start - 1) + "{"
                release = block(build_types[:start] + alias + build_types[end:], "release")
        for field in FIELDS:
            area = android if field == "compileSdk" else default
            if field in ("signingConfig", "minifyEnabled"):
                area = release
            key = {"minifyEnabled": "(?:isMinifyEnabled|minifyEnabled)"}.get(field, field)
            if field.endswith("Sdk"):
                key += "(?:Version)?"
            pattern = r"\b" + key + r"""(?:\s*=\s*|\s*\(\s*|[ \t]+)("[^"\n]*"|'[^'\n]*'|[^\s;}]+)"""
            assignments = list(code_matches(pattern, area))
            if len(assignments) > 1:
                self.fact(field, None, location(path, src, assignments[0].start()), 4, True)
                self.report["limitations"].append(f"{path}: multiple assignments for {field}; inspect release variant.")
                continue
            if not assignments:
                continue
            match = assignments[0]
            token = match[1].rstrip(")") if field != "signingConfig" else match[1]
            val = literal(token)
            if re.match(r"[ \t]*[+\-*/?:.]", area[match.end():]):
                val = None  # computed expression, even if the first operand is a literal
                token = ""
            if field == "signingConfig":
                if token == "null":
                    val = "explicitly unset"
                else:
                    val = "debug key referenced" if re.search(r"\bdebug\b", token) else "configured reference"
            loc = location(path, src, match.start())
            self.fact(field, val, loc, 4, val is None)
            if token.startswith("rootProject.ext.") or token in ("flutter.versionCode", "flutter.versionName"):
                self.references.append((field, token, loc))
            if field == "signingConfig" and val == "debug key referenced":
                self.finding("BUILD-03", "BLOCKER", "Release uses the debug signing configuration.", loc)
        debug_settings = list(code_matches(r"\b(?:isDebuggable|debuggable)\s*(?:=\s*)?(true|false)\b", release))
        for setting in debug_settings:
            if setting[1] == "true":
                tier = "BLOCKER" if len(debug_settings) == 1 else "MAYBE"
                self.finding("BUILD-03", tier, "Release build type contains an explicit debug setting.",
                             location(path, src, setting.start()))
        if re.search(r"\bproductFlavors\b", src):
            self.report["limitations"].append(f"{path}: product flavors require final variant verification.")

    def pubspec(self, path, src):
        section = ""
        dep_indent = None
        for line, raw in enumerate(src.splitlines(), 1):
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            top = re.match(r"^([\w-]+):\s*(.*?)\s*(?:#.*)?$", raw)
            loc = {"file": path, "line": line}
            if top:
                section = top[1]
                dep_indent = None
                if section == "version":
                    m = re.fullmatch(r"""["']?([\w.-]+)(?:\+(\d+))?["']?""", top[2].split("#")[0].strip())
                    if m:
                        self.fact("versionName", m[1], loc, 1)
                        if m[2]:
                            self.fact("versionCode", int(m[2]), loc, 1)
                continue
            dep = re.match(r"^( +)([\w-]+):", raw)
            if section == "dependencies" and dep:
                if dep_indent is None:
                    dep_indent = len(dep[1])
                if dep_indent == len(dep[1]):
                    if dep[2] == "flutter":
                        self.types.add("Flutter")
                    self.sdk(dep[2], loc)

    def expo(self, path, config, src, prefix):
        self.types.add("React Native / Expo")
        lines = json_lines(src)
        priority = 3

        def loc(*keys):
            return {"file": path, "line": lines[prefix + keys]}

        android = config.get("android") or {}
        if not isinstance(android, dict):
            raise ValueError("android config must be an object")
        for field, key, obj in [("applicationId", "package", android), ("versionCode", "versionCode", android),
                                ("versionName", "version", config)]:
            if isinstance(obj.get(key), (str, int)):
                keys = (key,) if obj is config else ("android", key)
                self.fact(field, obj[key], loc(*keys), priority)
        for key, operation in (("permissions", "merge"), ("blockedPermissions", "remove")):
            permissions = android.get(key, [])
            if isinstance(permissions, list):
                for index, name in enumerate(permissions):
                    if isinstance(name, str):
                        full = name if "." in name else "android.permission." + name
                        self.permission(full, loc("android", key, index), "expo", operation=operation)
        for index, plugin in enumerate(config.get("plugins", [])):
            if not (isinstance(plugin, list) and len(plugin) == 2 and plugin[0] == "expo-build-properties"
                    and isinstance(plugin[1], dict)):
                continue
            props = plugin[1].get("android", {})
            if isinstance(props, dict):
                for key in ("minSdk", "targetSdk", "compileSdk"):
                    if type(props.get(key + "Version")) is int:
                        self.fact(key, props[key + "Version"], loc("plugins", index, 1, "android", key + "Version"), priority)
                minify = "enableMinifyInReleaseBuilds"
                if isinstance(props.get(minify), bool):
                    self.fact("minifyEnabled", props[minify], loc("plugins", index, 1, "android", minify), priority)

    def config_js(self, path, source):
        # Accept literal Expo config trees only. Never import user JS or run a plugin.
        src = uncomment(source)
        self.types.add("React Native / Expo")
        wrapper = re.fullmatch(r"\s*(?:module\.exports\s*=|export\s+default)\s*(\{[\s\S]*\})\s*;?\s*", src)
        if wrapper:
            # Tokenize strings before translating the limited JS object syntax.
            tokens = re.findall(r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|[A-Za-z_$][\w$]*|\s+|.""", wrapper[1], re.S)
            output = []
            for idx, token in enumerate(tokens):
                if token.startswith("'"):
                    token = json.dumps(token[1:-1].replace("\\'", "'")) if "\\" not in token[1:-1] else token
                elif re.fullmatch(r"[A-Za-z_$][\w$]*", token):
                    following = idx + 1
                    while following < len(tokens) and tokens[following].isspace():
                        following += 1
                    if following < len(tokens) and tokens[following] == ":":
                        token = json.dumps(token)
                if token == ",":
                    following = idx + 1
                    while following < len(tokens) and tokens[following].isspace():
                        following += 1
                    if following < len(tokens) and tokens[following] in ("}", "]"):
                        continue
                output.append(token)
            converted = "\n" * src.count("\n", 0, wrapper.start(1)) + "".join(output)
            try:
                cfg = json.loads(converted)
            except ValueError:
                cfg = None
            if isinstance(cfg, dict):
                self.expo(path, cfg.get("expo", cfg), converted, ("expo",) if "expo" in cfg else ())
                return
        self.report["limitations"].append(f"{path}: dynamic Expo config; inspect resolved release config.")
        for key in FIELDS:
            self.fact(key, None, location(path, src, 0), 3, True)

    def catalog(self, path, src):
        """Recognize standard [libraries] coordinates in the default Gradle catalog."""
        section = ""
        for line, raw in enumerate(src.splitlines(), 1):
            value = raw.split("#", 1)[0].strip()
            if value.startswith("["):
                section = value
                continue
            if section != "[libraries]" or "=" not in value:
                continue
            alias, spec = value.split("=", 1)
            fields = dict(re.findall(r"""(\w+)\s*=\s*["']([^"']+)["']""", spec))
            module = fields.get("module")
            if "group" in fields and "name" in fields:
                module = fields["group"] + ":" + fields["name"]
            if module is None:
                coordinate = re.fullmatch(r"""\s*["']([\w.-]+:[\w.-]+)(?::[^"']+)?["']\s*""", spec)
                module = coordinate[1] if coordinate else None
            if module in PACKAGES:
                accessor = re.sub(r"[-_]", ".", alias.strip())
                self.catalog_aliases.setdefault(accessor, []).append((module, {"file": path, "line": line}))

    def read(self, path, src):
        name = Path(path).name
        if name == "AndroidManifest.xml":
            self.manifest(path, src)
        elif name in ("build.gradle", "build.gradle.kts"):
            self.gradle(path, src)
        elif name == "libs.versions.toml":
            self.catalog(path, src)
        elif name == "pubspec.yaml":
            self.pubspec(path, src)
        elif name == "package.json":
            pkg = json.loads(src)
            deps = pkg.get("dependencies", {})
            if not isinstance(deps, dict):
                raise ValueError("dependencies must be an object")
            if {"expo", "react-native"} & deps.keys():
                self.types.add("React Native / Expo")
            lines = json_lines(src)
            for dep in deps:
                self.sdk(dep, {"file": path, "line": lines[("dependencies", dep)]})
        elif name in ("app.json", "app.config.json"):
            cfg = json.loads(src)
            if "expo" in cfg:
                self.expo(path, cfg["expo"], src, ("expo",))
            elif isinstance(cfg, dict) and ("slug" in cfg or "android" in cfg):
                self.expo(path, cfg, src, ())
        elif name in ("app.config.js", "app.config.ts"):
            self.config_js(path, src)
        else:
            for label, (pattern, severity, rule) in HYGIENE.items():
                for m in re.finditer(pattern, src, re.I):
                    self.finding(rule, severity, label + "; verify reachable release UI.", location(path, src, m.start()))

    def run(self):
        def walk_error(err):
            self.report["limitations"].append(f"Could not enumerate {Path(err.filename).name}.")
        for base, dirs, files in os.walk(self.root, onerror=walk_error):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in IGNORE
                             and not (Path(base) / d).is_symlink()
                             and not (Path(base).name == "src" and d in ("test", "debug", "profile")))
            if Path(base).resolve() == HERE and self.root != HERE:
                dirs.clear()
                continue
            active_expo_config = next((name for name in EXPO_CONFIGS if name in files), None)
            for name in sorted(files):
                if re.search(r"(?:\.(?:spec|test)\.[cm]?[jt]sx?|_test\.dart)$", name):
                    continue
                if name in EXPO_CONFIGS and name != active_expo_config:
                    continue
                p = Path(base) / name
                path = p.relative_to(self.root).as_posix()
                if p.is_symlink():
                    continue
                if p.suffix == ".so":
                    self.report["nativeLibraries"].append(path)
                    continue
                if name not in ("AndroidManifest.xml", "build.gradle", "build.gradle.kts", "libs.versions.toml", "pubspec.yaml",
                                "package.json", *EXPO_CONFIGS) and p.suffix not in (
                                    ".kt", ".java", ".dart", ".tsx", ".ts", ".js", ".jsx"):
                    continue
                try:
                    self.read(path, p.read_text(encoding="utf-8-sig"))
                except (OSError, UnicodeError, ET.ParseError, ValueError, AttributeError, TypeError) as err:
                    self.report["limitations"].append(f"{path}: {type(err).__name__}; inspect manually.")
        for alias, loc in self.catalog_uses:
            definitions = self.catalog_aliases.get(alias, [])
            if len(definitions) == 1:
                pkg, declaration = definitions[0]
                self.sdk(pkg, dict(catalog=declaration, **loc))
        for field, token, loc in self.references:
            if token.startswith("rootProject.ext."):
                resolved = self.gradle_constants.get(token.split(".")[-1], [])
            else:
                resolved = [(v, source) for p, v, source, _ in self.facts.get(field, []) if p == 1]
            if resolved and len({v for v, _ in resolved}) == 1:
                # Replace this reference only, preserving conflicts from other modules.
                self.facts[field] = [row for row in self.facts[field] if row[2] != loc]
                self.fact(field, resolved[0][0], loc, 4)
                self.fact(field, resolved[0][0], resolved[0][1], 1)
        for key, entries in self.facts.items():
            priority = max(row[0] for row in entries)
            best = [row for row in entries if row[0] == priority]
            self.report["buildEvidence"][key] = [dict(value=v, unresolved=expr, **loc) for _, v, loc, expr in entries]
            values = {v for _, v, _, _ in best}
            if len(values) == 1:
                self.report["build"][key] = values.pop()
            else:
                self.report["limitations"].append(f"Conflicting {key} declarations; select the shipping module.")
        target = self.report["build"]["targetSdk"]
        floor = self.report["submission"]["targetFloor"]
        if type(target) is int and target < floor:
            entry = next(e for e in reversed(self.report["buildEvidence"]["targetSdk"]) if e["value"] == target)
            uncertain = len(self.application_modules) > 1 or any("flavors" in s for s in self.report["limitations"])
            self.finding("BUILD-01", "MAYBE" if uncertain else "BLOCKER",
                         f"Declared target {target} is below the selected submission floor {floor}.",
                         {k: entry[k] for k in ("file", "line")})
        if target is None:
            self.report["limitations"].append("Effective targetSdk unresolved; inspect the release bundle.")
        self.report["projectTypes"] = sorted(self.types - {"Native Android"} if len(self.types) > 1 else self.types)
        self.report["sdks"] = sorted(self.sdks.values(), key=lambda s: s["name"])
        self.report["findings"].sort(key=lambda f: (("BLOCKER", "WARNING", "MAYBE").index(f["severity"]),
                                                    f["file"], f["line"], f["rule"]))
        return self.report


def compare_declarations(report, data, lines, display):
    """Compare explicit developer answers with leads. Never infer an SDK's collection."""
    safety = data.get("dataSafety", {})
    if safety is None:
        safety = {}
    if not isinstance(safety, dict):
        raise ValueError("dataSafety must be an object or null")
    rows = safety.get("data")
    if rows is not None and not isinstance(rows, list):
        raise ValueError("dataSafety.data must be an array inside a dataSafety object")
    def issue(rule, severity, key, message):
        report["findings"].append(dict(rule=rule, severity=severity, message=message,
                                       file=display, line=lines[key]))

    declared = set()
    for row in rows or []:
        if not isinstance(row, dict) or not isinstance(row.get("type"), str):
            raise ValueError("each dataSafety.data row must have a string type")
        if row.get("collected") is True or row.get("shared") is True:
            declared.add(row["type"])
    if declared and safety.get("collectsOrShares") is False:
        issue("DATA-01", "WARNING", ("dataSafety", "collectsOrShares"),
              "Top-level answer says no collection or sharing, but data rows declare: " + ", ".join(sorted(declared)))
    for key in ("privacyPolicyUrl", "deletionUrl"):
        if data.get(key) is not None and not isinstance(data[key], str):
            raise ValueError(f"{key} must be a string or null")
    if isinstance(data.get("privacyPolicyUrl"), str) and not data["privacyPolicyUrl"].strip():
        issue("DATA-02", "BLOCKER", ("privacyPolicyUrl",), "Intended privacy policy URL is empty.")
    content = data.get("appContent")
    if content is not None and not isinstance(content, dict):
        raise ValueError("appContent must be an object or null")
    creates_accounts = (content or {}).get("createsAccountsInApp")
    methods = safety.get("accountCreation")
    if creates_accounts is None and isinstance(methods, list):
        creates_accounts = any(method in ("Username and password", "OAuth") for method in methods)
    if (creates_accounts is True and isinstance(data.get("deletionUrl"), str)
            and not data["deletionUrl"].strip()):
        issue("DATA-03", "BLOCKER", ("deletionUrl",),
              "App declares in-app account creation, but its intended public deletion URL is blank.")
    for sdk in report["sdks"]:
        missing = sorted(set(sdk["candidateDataTypes"]) - declared)
        if missing and (rows is not None or safety.get("collectsOrShares") is False):
            loc = sdk["evidence"][0]
            report["findings"].append(dict(rule="DATA-01", severity="WARNING", file=loc["file"], line=loc["line"],
                message=f"{sdk['name']}: verify undeclared candidates: {', '.join(missing)}.",
                declarationsFile=display))
    report["declarationsFile"] = display


def scan_project(root, form_factor=None, declarations=None):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("project path must be a directory")
    if declarations:
        path = Path(declarations).resolve()
        src = path.read_text(encoding="utf-8-sig")
        data = json.loads(src)
        if not isinstance(data, dict) or data.get("exampleOnly") is True:
            raise ValueError("supply the actual declarations object and remove exampleOnly")
        scope = data.get("scope")
        if scope is None:
            scope = {}
        if not isinstance(scope, dict):
            raise ValueError("scope must be an object or null")
        if form_factor is None:
            form_factor = scope.get("formFactor")
    if form_factor is None:
        form_factor = "mobile"
    if not isinstance(form_factor, str) or form_factor not in FLOORS:
        raise ValueError("unknown form factor; choose one of " + ", ".join(FLOORS))
    report = Scan(root, form_factor).run()
    if declarations:
        for key, field in (("package", "applicationId"), ("versionCode", "versionCode")):
            actual = report["build"][field]
            intended = scope.get(key)
            if intended is not None and actual is not None and intended != actual:
                raise ValueError(f"Declaration scope.{key} ({intended}) differs from source {field} ({actual}); "
                                 "select matching declarations or scan without them and verify the final variant.")
        display = Path(os.path.relpath(path, root)).as_posix() if path.drive == root.drive else path.as_posix()
        compare_declarations(report, data, json_lines(src), display)
        report["findings"].sort(key=lambda f: (("BLOCKER", "WARNING", "MAYBE").index(f["severity"]),
                                                f["file"], f["line"], f["rule"]))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--form-factor", choices=FLOORS, help="override declarations scope.formFactor (default mobile)")
    parser.add_argument("--declarations", help="JSON file with the publisher's intended Console answers")
    args = parser.parse_args()
    try:
        report = scan_project(args.project, args.form_factor, args.declarations)
    except (ValueError, OSError) as err:
        parser.error(str(err))
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return 0 if report["projectTypes"] else 2


if __name__ == "__main__":
    sys.exit(main())
