#!/usr/bin/env python3
"""Compare the tables and examples of README.md and docs/ with the source.

Reads the files as text and as an AST. Imports only the standard library.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "ovos_PHAL_plugin_oauth" / "__init__.py"
TOKEN_TOPIC = "oauth.token.response.<key>"


def read_source():
    """Return (listened, sent, register_fields, port_default) from the plugin."""
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    cls = next(n for n in tree.body
               if isinstance(n, ast.ClassDef) and n.name == "OAuthPlugin")
    methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}

    handlers, port = {}, None
    for node in ast.walk(methods["__init__"]):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr == "on":
            handlers[node.args[0].value] = node.args[1].attr
        if node.func.attr == "get" and node.args[0].value == "port":
            port = node.args[1].value

    listened = {topic: data_reads(methods[name]) for topic, name in handlers.items()}
    listened["oauth.refresh"] |= {
        n.slice.value for n in ast.walk(methods["handle_oauth_refresh_token"])
        if isinstance(n, ast.Subscript) and is_message_data(n.value)}

    sent = {}
    incoming = {name: topic for topic, name in handlers.items()}
    for name, method in methods.items():
        for topic, keys in sends(method, incoming.get(name)):
            sent.setdefault(topic, set()).update(keys)

    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "oauth_callback":
            if any(isinstance(n, ast.JoinedStr)
                   and n.values[0].value == "oauth.token.response."
                   for n in ast.walk(node)):
                sent[TOKEN_TOPIC] = set()
    return listened, sent, data_reads(methods["handle_oauth_register"]), port


def is_message_data(node):
    return isinstance(node, ast.Attribute) and node.attr == "data" \
        and isinstance(node.value, ast.Name) and node.value.id == "message"


def data_reads(method):
    return {n.args[0].value for n in ast.walk(method)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr == "get" and is_message_data(n.func.value)}


def dict_keys(node):
    return {k.value for k in node.keys} if isinstance(node, ast.Dict) else set()


def sends(method, incoming):
    """Yield (topic, data keys) for each message the method builds."""
    for node in ast.walk(method):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Name) and func.id == "Message":
            data = node.args[1] if len(node.args) > 1 else None
            yield node.args[0].value, dict_keys(data)
        elif isinstance(func, ast.Attribute) and func.attr in ("reply", "forward"):
            yield node.args[0].value, dict_keys(node.args[1])
        elif isinstance(func, ast.Attribute) and func.attr == "response":
            keys = dict_keys(node.args[0])
            if isinstance(node.args[0], ast.Name):
                keys = variable_keys(method, node.args[0].id)
            elif "error" in keys:
                # the error replies hold an exception object, not listed
                continue
            yield incoming + ".response", keys


def variable_keys(method, name):
    """Keys of every dict literal and item assignment bound to `name`."""
    keys = set()
    for node in ast.walk(method):
        if not isinstance(node, ast.Assign):
            continue
        target = node.targets[0]
        if isinstance(target, ast.Name) and target.id == name:
            keys |= dict_keys(node.value)
        if isinstance(target, ast.Subscript) and getattr(target.value, "id", "") == name:
            keys.add(target.slice.value)
    return keys


def table(page, heading):
    """Rows of the first table under `heading`, as lists of cells."""
    text = (ROOT / page).read_text(encoding="utf-8")
    body = text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in body.splitlines() if line.startswith("|")]
    return [[c.strip() for c in row.strip("|").split("|")] for row in rows[2:]]


def names(cell):
    return set(re.findall(r"`([^`]+)`", cell))


def blocks(language):
    pages = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
    for page in pages:
        for block in re.findall(rf"^```{language}\n(.*?)^```", page.read_text(encoding="utf-8"),
                                re.S | re.M):
            yield page.name, block


def main():
    listened, sent, fields, port = read_source()
    errors = []

    def check(label, found, expected):
        if found != expected:
            errors.append(f"{label}: docs {found!r}, source {expected!r}")

    for heading, expected in (("Messages that the plugin listens to", listened),
                              ("Messages that the plugin sends", sent)):
        rows = {names(r[0]).pop(): names(r[1]) for r in table("docs/bus-messages.md", heading)}
        check(f"{heading} (types)", sorted(rows), sorted(expected))
        for topic in sorted(set(rows) & set(expected)):
            found = rows[topic]
            if topic == TOKEN_TOPIC:
                # the data is the provider answer; only expires_at comes from the plugin
                found = found - {"expires_at"}
            check(f"{heading}: {topic}", sorted(found), sorted(expected[topic]))
        print(f"compared {len(rows)} rows: {heading}")

    documented = {names(r[0]).pop() for r in table("docs/bus-messages.md", "Fields of `oauth.register`")}
    check("oauth.register fields", sorted(documented), sorted(fields))
    print(f"compared {len(documented)} oauth.register fields")

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    entry_point = next(iter(project["entry-points"]["opm.phal"]))
    configs = [json.loads(block) for _, block in blocks("json")]
    for config in configs:
        check("config block", config, {"PHAL": {entry_point: {"port": port}}})
    keys = {names(r[0]).pop(): names(r[1]).pop() for r in table("README.md", "Configuration")}
    check("port default in the key table", keys.get("port"), str(port))
    check("config keys", sorted(keys), ["enabled", "port"])
    print(f"compared {len(configs)} config block, entry point {entry_point}, port {port}; "
          "`enabled` is read by ovos-PHAL, not compared")

    count = 0
    for page, block in blocks("python"):
        count += 1
        for node in ast.walk(ast.parse(block)):
            if not isinstance(node, ast.Call) or not node.args \
                    or not isinstance(node.args[0], ast.Constant):
                continue
            topic = node.args[0].value
            func = getattr(node.func, "id", getattr(node.func, "attr", ""))
            if func == "Message":
                check(f"{page}: emitted type", topic if topic in listened else None, topic)
                if len(node.args) > 1 and isinstance(node.args[1], ast.Dict):
                    extra = dict_keys(node.args[1]) - listened.get(topic, set())
                    check(f"{page}: fields of {topic}", sorted(extra), [])
            elif func == "on":
                check(f"{page}: subscribed type", topic if topic in sent else None, topic)
    print(f"checked {count} Python blocks")

    for error in errors:
        print("DIFF", error)
    print(f"differences: {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
