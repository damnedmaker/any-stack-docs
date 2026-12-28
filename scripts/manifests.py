"""Checks every ```yaml block in docs/ as Kubernetes manifests against the CRDs that
scripts/fetch.sh pins. Unknown fields fail, and so does a manifest without a name. Core
kinds (apiVersion v1, a Secret for example) are not schema checked and are named as such.
CEL rules of the CRDs and whether named objects exist are not checked. A line with an
any-agents.io apiVersion outside a checked block fails."""

import json
import pathlib
import re
import subprocess
import sys
import tempfile

GROUP = "any-agents.io"
FETCH = pathlib.Path(__file__).resolve().parent / "fetch.sh"
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})\s*([^\s`{]*)")
UNCHECKED = re.compile(r"""apiVersion:\s*["']?any-agents\.io""")
METADATA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string"},
        "generateName": {"type": "string"},
        "namespace": {"type": "string"},
        "labels": {"type": "object", "additionalProperties": {"type": "string"}},
        "annotations": {"type": "object", "additionalProperties": {"type": "string"}},
    },
}


def run(*command):
    return subprocess.run(command, capture_output=True, text=True)


def documents(path):
    """The YAML documents of a file, as objects."""
    done = run("yq", "-o=json", "-I=0", ".", str(path))
    if done.returncode:
        raise ValueError(done.stderr.strip())
    return [json.loads(line) for line in done.stdout.splitlines() if line != "null"]


def strict(schema):
    """The CRD schema as a JSON schema that refuses what the API server would drop."""
    if schema.get("x-kubernetes-preserve-unknown-fields"):
        return schema
    out = dict(schema)
    if "properties" in out:
        out["properties"] = {name: strict(value) for name, value in out["properties"].items()}
    if isinstance(out.get("additionalProperties"), dict):
        out["additionalProperties"] = strict(out["additionalProperties"])
    elif out.get("type") == "object":
        out.setdefault("additionalProperties", False)
    if "items" in out:
        out["items"] = strict(out["items"])
    if out.pop("nullable", False) and "type" in out:
        out["type"] = [out["type"], "null"]
    return out


def schemas(directory):
    """Writes the pinned CRDs as schema files and returns the kinds they define."""
    crds = directory / "crds"
    done = run(str(FETCH), "crds", str(crds))
    if done.returncode:
        sys.exit(done.stderr)
    kinds = set()
    for path in sorted(crds.glob("*.yaml")):
        for crd in documents(path):
            kind = crd["spec"]["names"]["kind"]
            for version in crd["spec"]["versions"]:
                schema = version["schema"]["openAPIV3Schema"]
                schema = strict(schema)
                schema["properties"]["metadata"] = METADATA
                (directory / f"{kind.lower()}_{version['name']}.json").write_text(json.dumps(schema))
            kinds.add(kind)
    return kinds


def blocks(text):
    """(line of the fence, content) of each YAML block; the content is None when it is not closed."""
    fence, start, indent, body = "", 0, 0, None
    for number, line in enumerate(text.splitlines(), 1):
        found = FENCE.match(line)
        if not fence:
            if found:
                fence, start, indent = found[1], number, len(line) - len(line.lstrip())
                body = [] if found[2].lower() in ("yaml", "yml") else None
        elif found and found[1].startswith(fence) and not line.strip().strip(fence[0]):
            if body is not None:
                yield start, "".join(x + "\n" for x in body)
            fence = ""
        elif body is not None:
            body.append(line[min(indent, len(line) - len(line.lstrip())) :])
    if fence and body is not None:
        yield start, None


def block(where, content, kinds, directory):
    """(errors, kinds not checked, number of manifests checked) of one block."""
    if content is None:
        return [f"{where}: block not closed"], [], 0
    manifest = directory / "block.yaml"
    manifest.write_text(content)
    try:
        found = documents(manifest)
    except ValueError as error:
        return [f"{where}: {error}"], [], 0
    errors, skipped, checked = [], [], 0
    if not found:
        errors.append(f"{where}: no manifest in the block")
    for document in found:
        document = document if isinstance(document, dict) else {}
        version, kind = str(document.get("apiVersion", "")), str(document.get("kind", ""))
        metadata = document.get("metadata")
        metadata = metadata if isinstance(metadata, dict) else {}
        if not version or not kind:
            errors.append(f"{where}: not a manifest: apiVersion or kind missing")
        elif not (metadata.get("name") or metadata.get("generateName")):
            errors.append(f"{where}: {kind}: metadata.name missing")
        elif version == "v1" and kind not in kinds:
            skipped.append(kind)
        elif version.split("/")[0] != GROUP or kind not in kinds:
            errors.append(f"{where}: unknown kind {kind} of {version}")
        else:
            checked += 1
    if errors:
        return errors, skipped, checked
    command = ["kubeconform", "-strict", "-output", "json"]
    command += ["-schema-location", f"{directory}/{{{{.ResourceKind}}}}_{{{{.ResourceAPIVersion}}}}.json"]
    if skipped:
        command += ["-skip", ",".join(f"v1/{kind}" for kind in skipped)]
    done = run(*command, str(manifest))
    if done.returncode:
        try:
            for found in json.loads(done.stdout)["resources"]:
                errors.append(f"{where}: {found['kind']} {found['name']}: {found['msg']}")
        except (ValueError, KeyError):
            pass
        errors = errors or [f"{where}: kubeconform failed: {done.stdout}{done.stderr}"]
    return errors, skipped, checked


def check(root, kinds, directory):
    errors, skipped, checked = [], [], 0
    for path in sorted((root / "docs").rglob("*.md")):
        text, inside = path.read_text(), set()
        for line, content in blocks(text):
            inside.update(range(line + 1, line + 1 + (content or "").count("\n")))
            found = block(f"{path}:{line}", content, kinds, directory)
            errors += found[0]
            skipped += [f"{path}:{line}: {kind}" for kind in found[1]]
            checked += found[2]
        for number, line in enumerate(text.splitlines(), 1):
            if number not in inside and UNCHECKED.search(line):
                errors.append(f"{path}:{number}: any-agents.io manifest outside a checked ```yaml block")
    return errors, skipped, checked


def main():
    with tempfile.TemporaryDirectory() as tmp:
        directory = pathlib.Path(tmp)
        errors, skipped, checked = check(pathlib.Path("."), schemas(directory), directory)
    for name in skipped:
        print(f"manifests: not schema checked (core kind): {name}", file=sys.stderr)
    for error in errors:
        print(error, file=sys.stderr)
    print(f"manifests: {checked} checked against the pinned CRDs, {len(skipped)} core not checked; CEL rules not checked")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
