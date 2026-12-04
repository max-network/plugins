"""Build the ZIP for the OpenAI plugin directory (ChatGPT and Codex) from a plugin folder.

    python scripts/package_openai.py legal        ->  dist/legal-research-<version>.zip

The ZIP holds the Codex manifest with `mcpServers` pointed at `./.mcp.json` (the name the
directory requires; the repo keeps the Codex config as `.mcp.codex.json` beside Claude's), the
skills and the assets the manifest references. The Claude manifest stays out, so the package
has one manifest. A skill ships here only when `openai/<plugin>/skills/<skill>/agents/openai.yaml`
exists; it is kept outside the plugin folder because the Claude directory refuses `agents/` files
from unverified organizations. The other skills stay Claude-only and the build names them. Fails without writing anything when the plugin breaks a final-submission rule:
https://developers.openai.com/plugins/deploy/submission-errors
"""

import json
import re
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OVERLAY = ROOT / "openai"
CATEGORIES = {
    "Productivity", "Creativity", "Developer Tools", "Business & Operations", "Data & Analytics",
    "Communication", "Education & Research", "Security", "Finance", "Healthcare", "Travel",
    "Entertainment", "Other",
}
LISTING_URLS = ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL")
IMAGE_FIELDS = ("composerIcon", "composerIconDark", "logo", "logoDark")
EPOCH = (2020, 1, 1, 0, 0, 0)


def one_line(text, limit, field, problems):
    if not isinstance(text, str) or not text.strip():
        problems.append(f"{field} is required")
    elif "\n" in text:
        problems.append(f"{field} must be one line")
    elif len(text) > limit:
        problems.append(f"{field} is {len(text)} characters, the limit is {limit}")


def png_size(path):
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def frontmatter(text):
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, re.S)
    if not match:
        return None, ""
    fields = {}
    key = None
    for line in match.group(1).splitlines():
        top = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if top:
            key = top.group(1)
            fields[key] = top.group(2).strip().lstrip(">-|").strip()
        elif key and line.strip():
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields, match.group(2)


def openai_yaml(plugin_dir, skill_dir):
    return OVERLAY / plugin_dir.name / "skills" / skill_dir.name / "agents" / "openai.yaml"


def check(plugin_dir, manifest, mcp):
    problems = []
    name = manifest.get("name", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name or "") or len(name) > 64:
        problems.append("name must be lowercase letters, digits and single hyphens, at most 64 characters")
    if not re.fullmatch(r"\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?", manifest.get("version", "")):
        problems.append("version must be a semantic version such as 1.0.0")
    if len(manifest.get("description", "")) > 1024 or not manifest.get("description"):
        problems.append("description is required, at most 1,024 characters")
    if not (manifest.get("author") or {}).get("name"):
        problems.append("author.name is required")

    ui = manifest.get("interface") or {}
    one_line(ui.get("displayName"), 30, "interface.displayName", problems)
    one_line(ui.get("shortDescription"), 30, "interface.shortDescription", problems)
    one_line(ui.get("developerName"), 80, "interface.developerName", problems)
    if not ui.get("longDescription") or len(ui["longDescription"]) > 4000:
        problems.append("interface.longDescription is required, at most 4,000 characters")
    if ui.get("category", "Other") not in CATEGORIES:
        problems.append(f"interface.category must be one of {sorted(CATEGORIES)}")
    for i, cap in enumerate(ui.get("capabilities", [])[:21]):
        one_line(cap, 120, f"interface.capabilities[{i}]", problems)
    if len(ui.get("capabilities", [])) > 20:
        problems.append("interface.capabilities has more than 20 entries")
    prompts = ui.get("defaultPrompt", [])
    prompts = [prompts] if isinstance(prompts, str) else prompts
    if len(prompts) > 3:
        problems.append("interface.defaultPrompt has more than 3 entries")
    for i, prompt in enumerate(prompts):
        one_line(prompt, 128, f"interface.defaultPrompt[{i}]", problems)
        if "@" in prompt:
            problems.append(f"interface.defaultPrompt[{i}] must not @mention a server")
    for color in ("brandColor", "brandColorDark"):
        if color in ui and not re.fullmatch(r"#[0-9A-Fa-f]{6}", ui[color]):
            problems.append(f"interface.{color} must be a six-digit hex colour")

    servers = (mcp or {}).get("mcpServers", {})
    if servers:
        for field in LISTING_URLS:
            url = ui.get(field, "")
            if not url.startswith("https://") or len(url) > 1024:
                problems.append(f"interface.{field} is required for a remote MCP plugin: an HTTPS URL, at most 1,024 characters")
    for server_name, server in servers.items():
        if not str(server.get("url", "")).startswith("https://"):
            problems.append(f"MCP server {server_name} must be a remote HTTPS endpoint")
        if server.get("headers"):
            problems.append(f"MCP server {server_name} must not carry headers")

    images = []
    for field in IMAGE_FIELDS:
        rel = ui.get(field)
        if not rel:
            continue
        path = plugin_dir / rel
        if not rel.startswith("./") or not path.is_file():
            problems.append(f"interface.{field} must be a ./ path to a packaged file")
            continue
        size = png_size(path)
        if size and (size[0] != size[1] or size[0] < 48 or size[0] > 4096):
            problems.append(f"interface.{field} must be square, 48 to 4,096 pixels, not {size[0]}x{size[1]}")
        if path.stat().st_size > 5 * 1024 * 1024:
            problems.append(f"interface.{field} is larger than 5 MiB")
        images.append(path)

    skills, left_out = [], []
    skills_dir = plugin_dir / "skills"
    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []:
        agent = openai_yaml(plugin_dir, skill_dir)
        if not agent.is_file():
            left_out.append(skill_dir.name)
            continue
        skill_file = skill_dir / "SKILL.md"
        fields, body = frontmatter(skill_file.read_text(encoding="utf-8")) if skill_file.is_file() else (None, "")
        if skill_dir.name.startswith(".") or fields is None:
            problems.append(f"skills/{skill_dir.name}/SKILL.md needs a closed YAML front matter block")
            continue
        if not fields.get("name") or not fields.get("description") or len(fields["description"]) > 1024:
            problems.append(f"skills/{skill_dir.name}: name and a description of at most 1,024 characters are required")
        if not body.strip():
            problems.append(f"skills/{skill_dir.name}/SKILL.md has no body")
        if len(f"{name}:{fields.get('name', '')}") > 64:
            problems.append(f"{name}:{fields.get('name')} is longer than 64 characters")
        yaml = agent.read_text(encoding="utf-8")
        for key in ("display_name", "short_description"):
            if not re.search(rf"^\s+{key}:\s*\S", yaml, re.M):
                problems.append(f"skills/{skill_dir.name}/agents/openai.yaml needs interface.{key}")
        if "type: \"mcp\"" in yaml and "transport: \"streamable_http\"" not in yaml:
            problems.append(f"skills/{skill_dir.name}/agents/openai.yaml: an MCP dependency needs transport \"streamable_http\"")
        skills.append(skill_dir)
    if not skills:
        problems.append("a public plugin needs at least one skill with agents/openai.yaml")
    review = ((manifest.get("extensions") or {}).get("com.openai") or {}).get("review")
    if servers and review is None:
        problems.append("extensions.com.openai.review is required for a remote MCP plugin")
    if review is not None:
        cases = review.get("test_cases") or {}
        positive, negative = cases.get("positive", []), cases.get("negative", [])
        if len(positive) != 5 or len(negative) != 3:
            problems.append(f"review needs exactly 5 positive and 3 negative test cases, not {len(positive)} and {len(negative)}")
        for i, case in enumerate(positive):
            for field in ("description", "prompt", "tools_triggered", "expected_behavior"):
                if not str(case.get(field, "")).strip():
                    problems.append(f"review.test_cases.positive[{i}].{field} is required")
            if len(case.get("description", "")) > 4000:
                problems.append(f"review.test_cases.positive[{i}].description is over 4,000 characters")
        for i, case in enumerate(negative):
            for field in ("description", "prompt"):
                if not str(case.get(field, "")).strip():
                    problems.append(f"review.test_cases.negative[{i}].{field} is required")
        demo = review.get("demo_recording_url", "")
        if servers and not str(demo).startswith("https://"):
            problems.append("review.demo_recording_url must be an HTTPS URL for an MCP review")
        for forbidden in ("test_credentials", "reviewer_instructions"):
            if forbidden in review:
                problems.append(f"review.{forbidden} belongs in the portal, not the ZIP")
    publication = ((manifest.get("extensions") or {}).get("com.openai") or {}).get("publication") or {}
    if servers and not str(publication.get("release_notes", "")).strip():
        problems.append("publication.release_notes is required for a remote MCP submission")
    for locale, entry in (publication.get("translations") or {}).items():
        if not re.fullmatch(r"[a-z]{2,3}-[A-Z]{2}", locale):
            problems.append(f"publication.translations key {locale} should look like de-DE")
        if "subtitle" in entry:
            one_line(entry["subtitle"], 30, f"publication.translations.{locale}.subtitle", problems)
        text = entry.get("description") or ""
        if len(text) > 4000 or not text.strip() or re.search(r"[\t\x00-\x08\x0b-\x1f\u2028\u2029]", text):
            problems.append(f"publication.translations.{locale}.description must be 1 to 4,000 characters without tabs or control characters")
    for forbidden in ("hooks", ".app.json"):
        if (plugin_dir / forbidden).exists():
            problems.append(f"{forbidden} cannot be submitted to the public directory")
    return problems, skills, left_out, images


def build(folder):
    plugin_dir = ROOT / folder
    manifest = json.loads((plugin_dir / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    mcp_rel = manifest.get("mcpServers")
    mcp = json.loads((plugin_dir / mcp_rel).read_text(encoding="utf-8")) if mcp_rel else None
    problems, skills, left_out, images = check(plugin_dir, manifest, mcp)
    if problems:
        print(f"{folder}: not submittable", *(f"  - {p}" for p in problems), sep="\n")
        return False

    packaged = dict(manifest)
    if mcp_rel:
        packaged["mcpServers"] = "./.mcp.json"
    entries = {".codex-plugin/plugin.json": json.dumps(packaged, indent=2, ensure_ascii=False) + "\n"}
    if mcp is not None:
        entries[".mcp.json"] = json.dumps(mcp, indent=2, ensure_ascii=False) + "\n"
    files = {p.relative_to(plugin_dir).as_posix(): p for skill in skills for p in sorted(skill.rglob("*")) if p.is_file()}
    files.update({f"skills/{skill.name}/agents/openai.yaml": openai_yaml(plugin_dir, skill) for skill in skills})
    files.update({p.relative_to(plugin_dir).as_posix(): p for p in images})

    out = ROOT / "dist" / f"{manifest['name']}-{manifest['version']}.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for arcname, text in entries.items():
            archive.writestr(zipfile.ZipInfo(arcname, EPOCH), text)
        for arcname, path in files.items():
            data = path.read_bytes()
            if path not in images:
                data = data.replace(b"\r\n", b"\n")
            archive.writestr(zipfile.ZipInfo(arcname, EPOCH), data, zipfile.ZIP_DEFLATED)
    print(f"{folder}: {out.relative_to(ROOT).as_posix()} ({out.stat().st_size:,} bytes)")
    if left_out:
        print(f"  left out (no OpenAI skill metadata): {', '.join(left_out)}")
    return True


if __name__ == "__main__":
    folders = sys.argv[1:] or sorted(p.parent.parent.name for p in ROOT.glob("*/.codex-plugin/plugin.json"))
    results = [build(folder) for folder in folders]
    sys.exit(0 if all(results) else 1)
