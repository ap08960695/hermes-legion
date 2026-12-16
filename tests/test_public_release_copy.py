"""Check complete reader-facing release copy, including unchanged history."""
from html import unescape
from ipaddress import ip_address
import json
from pathlib import Path
import re
import shlex
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
# Keep product names such as Create with AI and version strings intact.
INTERNAL = re.compile(
    r"(?-i:\bai\b)|\b(?:P0|SSH0|ESTOP|r\d+[a-z]?-\d+|REVIEW-\d+|Desktop lane|driver handoff|this round)\b"
    r"|\blead review\b|\b(?:owner decision|lead decision) \d+\b"
    r"|\b(?:round[ \t#-]*\d+|INVALID/STOP/noACK)\b"
    r"|/(?:home|Users|media)(?![\w.-])|\b[\w-]+\.(?:local|lan|internal)\b"
    r"|\blocalhost\b",
    re.IGNORECASE,
)
# Include network shares and transfer links. A sentence-ending period
# terminates a short host, but a dot inside a public domain does not.
SHORT_URL = re.compile(
    # A network-path reference can omit the scheme. Require a boundary
    # before // so a doubled slash inside a path cannot start a new host.
    r"(?:\b(?:https?|wss?|ssh|scp|sftp|smb|ftps?|file|git):|(?<!\S)|(?<=[(<`'\"=]))"
    r"//(?:[^/?#\s@]+@)?"
    r"[\w-]+(?=[:/?#<\"’”]|(?:'|\*{1,3}|~~)?[.,;!]?(?:[\s)\]>`]|$))",
    re.IGNORECASE,
)
# Native Windows paths can appear in shell examples or escaped JSON.
# Match UNC shares, including the extended prefix, but allow local drives.
WINDOWS_PATH = re.compile(
    r"\\Users(?![\w.-])|\\\\(?:\?\\UNC\\)?[\w.-]+\\[^\\\s]",
    re.IGNORECASE,
)
# Short SSH destinations also occur without a URL scheme. Limit bare
# aliases to shell examples so prose about SSH profiles stays public.
SSH_TARGET = re.compile(r"(?<![\w.-])[\w.-]+@[\w-]+:(?=\S)")
SHELL_COMMAND = re.compile(r"(?:^|[`$])\s*(ssh|scp|sftp)\s+([^`]+)")
# Options with a separate argument unless attached to the option itself.
OPTION_ARGS = {"ssh": "BbcDEeFIiJLlmOoPpQRSWw", "scp": "cDFiJloPSX", "sftp": "BbcDFiJloPRSXs"}


def short_destination(value):
    return re.fullmatch(r"(?:[\w.-]+@)?\w[\w-]*", value.partition(":")[0])


def short_option_host(flag, value):
    if flag == "o":
        setting = re.fullmatch(r"(ProxyJump|HostName)(?:\s*=\s*|\s+)(.+)", value, re.I)
        if not setting:
            return False
        value = setting[2]
        if setting[1].lower() == "hostname":
            return bool(short_destination(value))
    elif flag != "J":
        return False
    # ProxyJump may list several hops or explicitly disable jumping.
    return value.lower() != "none" and any(short_destination(hop) for hop in value.split(","))


def has_short_host(line):
    if "@" in line and SSH_TARGET.search(line):
        return True
    if "ssh" not in line and "scp" not in line and "sftp" not in line:
        return False
    for match in SHELL_COMMAND.finditer(line):
        tool, arguments = match.groups()
        try:
            words = shlex.split(arguments)
        except ValueError:  # Incomplete quoting in a Markdown example.
            words = arguments.split()
        index = 0
        while index < len(words) and words[index].startswith("-"):
            option = words[index]
            index += 1
            if option == "--":
                break
            for pos, flag in enumerate(option[1:], 1):
                if flag in OPTION_ARGS[tool]:
                    value = option[pos + 1:]
                    if not value and index < len(words):
                        value = words[index]
                        index += 1
                    if short_option_host(flag, value):
                        return True
                    break
        # Either end of scp can be remote. SSH and SFTP take one destination.
        for word in words[index:] if tool == "scp" else words[index:index + 1]:
            if (":" in word or tool != "scp") and short_destination(word):
                return True
    return False


IPV4 = re.compile(r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b(?!\.\d)")
IPV6 = re.compile(r"[0-9a-fA-F:.]+")


def has_address(line):
    # A colon can introduce a label, separate a port, or belong to IPv6.
    if line.count(".") >= 3:
        for match in IPV4.finditer(line):
            try:
                ip_address(match.group())
            except ValueError:
                continue
            return True
    if line.count(":") < 2:
        return False
    for token in IPV6.findall(line):
        if token.count(":") < 2:
            continue
        # A label may contribute both a colon and trailing hex digits
        # (e.g. Node). Try the intact address first to preserve a leading ::.
        token = token.rstrip(".")
        for candidate in (token, token.partition(":")[2]):
            if candidate.count(":") < 2:
                continue
            try:
                ip_address(candidate)
            except ValueError:
                continue
            return True
    return False


def has_private_reference(line):
    return (INTERNAL.search(line) or ("//" in line and SHORT_URL.search(line))
            or has_address(line) or has_short_host(line)
            or ("\\" in line and WINDOWS_PATH.search(line)))


# Unlike asterisks, underscores count as word characters at both ends
# of an emphasized label. Leave intraword underscores in identifiers alone.
EMPHASIS = re.compile(r"(?<![\w\\])(_{1,3})(?!\s)([^_\n]+)(?<![\s\\])\1(?!\w)")


def flagged_lines(text):
    flagged = []
    for number, line in enumerate(text.splitlines(), 1):
        # Markdown links can contain character references and URL escapes.
        # Check both spellings and keep diagnostics on the original line.
        rendered = unescape(line) if "&" in line else line
        decoded = unquote(rendered) if "%" in rendered else rendered
        plain = EMPHASIS.sub(r"\2", decoded) if "_" in decoded else decoded
        if (has_private_reference(line)
                or (decoded != line and has_private_reference(decoded))
                or (plain != decoded and has_private_reference(plain))):
            flagged.append(number)
    return flagged


VERSION = r"v\d+\.\d+\.\d+"
# Compare whole versions so a preview or build cannot pass as its stable prefix.
COPY_VERSION = VERSION + r"(?:[.+-]\w+)*"
# ATX headings allow up to three leading spaces and horizontal whitespace
# after the hashes. Use the same boundaries for ordering and evidence.
SECTION = r"^ {0,3}##(?:[ \t]+|$)"
RELEASE_HEADING = re.compile(rf"{SECTION}({COPY_VERSION}|Unreleased)(?=\s|$)", re.M)
# Keep incomplete destinations visible, even when another link follows.
# Bound label matching to avoid rescanning a run of unmatched open brackets.
LINK_LABEL = r"(?<!!)\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]\("
NOTE_LINK = re.compile(LINK_LABEL + r"((?:[\w.-]+/)*release-notes-[^)\s]*)(\)?)")
BLOCK_OPEN = re.compile(r"^ {0,3}(<!--|`{3,}|~{3,})(.*)")
INLINE_MARKUP = re.compile(r"\\[\\<`!\[]|(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)|<!--.*?(?:-->|$)")


def visible_line(line, inline_comment):
    # Unlike block comments, inline comments can end before visible prose.
    # Preserve line boundaries so hidden text cannot splice a link together.
    if inline_comment:
        _, end, suffix = line.partition("-->")
        if not end:
            return "\n", True
        line = " " + suffix
    if "<!--" not in line and ("](" not in line or ("`" not in line and "\\" not in line)):
        return line, False

    open_comment = False

    def mask(match):
        nonlocal open_comment
        # Literal brackets and image alt text cannot open a clickable link.
        # Keep code-formatted version text inside real link labels.
        if match[1]:
            return match[0].replace("[", " ").replace("]", " ")
        if match[0] in ("\\[", "\\!"):
            return "  "
        if not match[0].startswith("<!--"):
            return match[0]
        open_comment = not match[0].endswith("-->")
        return " "

    return INLINE_MARKUP.sub(mask, line), open_comment


def release_prose(text):
    # Skip top-level fences and HTML comment blocks for structure only.
    # Private-copy checks still examine the original source.
    if ("```" not in text and "~~~" not in text and "<!--" not in text
            and not ("](" in text and ("`" in text or "\\" in text))):
        return text
    closing = None
    in_comment = False
    inline_comment = False
    prose = []
    for line in text.splitlines(keepends=True):
        if closing:
            if closing.fullmatch(line):
                closing = None
            continue
        if in_comment:
            in_comment = "-->" not in line
            continue
        # A block comment consumes its closing line, even with trailing text.
        opening = None if inline_comment else BLOCK_OPEN.match(line)
        if opening and opening[1] == "<!--":
            in_comment = "-->" not in line
            prose.append("\n")
            continue
        if opening and (opening[1][0] == "~" or "`" not in opening[2]):
            fence = opening[1]
            closing = re.compile(r" {0,3}" + fence + fence[0] + r"*[ \t]*\r?\n?")
            prose.append("\n")
        else:
            visible, inline_comment = visible_line(line, inline_comment)
            prose.append(visible)
    # An unfinished example or draft can hide the rest of the document.
    if closing:
        raise AssertionError("unclosed code fence in release copy")
    if in_comment:
        raise AssertionError("unclosed block comment in release copy")
    if inline_comment:
        raise AssertionError("unclosed inline comment in release copy")
    return "".join(prose)


class PublicReleaseCopyTests(unittest.TestCase):
    def assert_announcement(self, readme):
        # Only the first announcement is current. Older notes and minimum
        # supported versions elsewhere in the README are intentional.
        # Search only above the download instructions. A later release index
        # can repeat the current version even when the top link is missing.
        readme = release_prose(readme)
        downloads = list(re.finditer(rf"\b({COPY_VERSION}) source ZIP\b", readme))
        self.assertEqual(len(downloads), 1, "source ZIP")
        introduction = readme[:downloads[0].start()]
        links = re.finditer(LINK_LABEL + r"([^)\n]*)(\)?)", introduction)
        link = next((m for m in links if m[2].startswith("docs/release-notes-")
                     or re.search(rf"\b{VERSION}\b", m[1])), None)
        self.assertIsNotNone(link, "missing release announcement")
        label, target, closing = link.groups()
        self.assertTrue(closing, "unclosed release link")
        destination = re.fullmatch(rf"docs/release-notes-({VERSION})\.md", target)
        self.assertIsNotNone(destination, "release link")
        version = destination.group(1)
        self.assertEqual(re.findall(rf"\b{COPY_VERSION}\b", label), [version], "release label")
        self.assertEqual(downloads[0][1], version, "source ZIP")
        return version

    def assert_changelog(self, version, release, changelog):
        headings = RELEASE_HEADING.findall(release_prose(changelog))
        # Working kits may have one pending section before the latest release.
        if release != "unreleased":
            self.assertEqual(version, release)
        elif headings[:1] == ["Unreleased"]:
            headings = headings[1:]
        self.assertEqual(headings[:1], [version], "latest changelog release")
        self.assertNotIn("Unreleased", headings, "unexpected pending section")
        self.assertEqual(len(headings), len(set(headings)), "duplicate changelog release")
        # Compare stable versions numerically. Consolidated ranges and
        # prereleases do not name a newer stable release.
        current = tuple(map(int, version[1:].split(".")))
        for heading in headings[1:]:
            if re.fullmatch(VERSION, heading):
                self.assertLess(tuple(map(int, heading[1:].split("."))), current,
                                "newer release below announcement")

    def test_working_manifest_still_requires_latest_announcement(self):
        current = "## v1.2.3 — Current"
        previous = "## v1.2.2 — Earlier"
        history = current + "\n" + previous
        for prefix in ("", "## Unreleased\n"):
            with self.subTest(prefix=prefix):
                self.assert_changelog("v1.2.3", "unreleased", prefix + history)
                with self.assertRaises(AssertionError):
                    self.assert_changelog("v1.2.2", "unreleased", prefix + history)
        self.assert_changelog("v1.2.3", "v1.2.3", history)
        with self.assertRaises(AssertionError):
            self.assert_changelog("v1.2.3", "v1.2.3", "## Unreleased\n" + history)

    def test_later_sections_cannot_hide_pending_duplicate_or_newer_releases(self):
        current = "## v1.9.10 — Current"
        previous = "## v1.9.9 — Earlier"
        history = current + "\n" + previous
        for release in ("v1.9.10", "unreleased"):
            self.assert_changelog("v1.9.10", release, history + "\n## v1.0.0–v1.8.0")
            for extra in ("## Unreleased", current, previous, "## v1.9.11", "## v1.10.0", "## v2.0.0"):
                with self.subTest(release=release, extra=extra), self.assertRaises(AssertionError):
                    self.assert_changelog("v1.9.10", release, history + "\n" + extra)

    def test_changelog_heading_spacing_keeps_release_and_evidence_in_sync(self):
        current = "## v1.2.3"
        notes = {Path(f"docs/release-notes-{v}.md"): v for v in ("v1.2.2", "v1.2.3")}
        for prefix in (" ## ", "   ## ", "##  ", "##\t"):
            with self.subTest(prefix=prefix):
                for hidden in ("Unreleased", "v1.2.3", "v1.3.0"):
                    with self.subTest(hidden=hidden), self.assertRaises(AssertionError):
                        self.assert_changelog("v1.2.3", "v1.2.3", f"{current}\n{prefix}{hidden}")
                history = f"{current}\n{prefix}v1.2.2\n[Checks](docs/release-notes-v1.2.2.md)"
                self.assert_note_references(Path("CHANGELOG.md"), history, notes)
                with self.assertRaisesRegex(AssertionError, "changelog evidence"):
                    self.assert_note_references(Path("CHANGELOG.md"), history.replace(
                        "v1.2.2.md", "v1.2.3.md"), notes)
        self.assert_changelog("v1.2.3", "v1.2.3", current + "\n    ## v1.3.0\n### v1.3.0")

    def test_fenced_examples_are_not_changelog_releases(self):
        current = "## v1.2.3"
        previous = "## v1.2.2"
        notes = {Path(f"docs/release-notes-{v}.md"): v for v in ("v1.2.2", "v1.2.3")}
        for fence in ("```", "~~~~"):
            example = f"  {fence}markdown\n{current}\n~~~\n{previous}\n{fence}{fence[0]}  \n"
            with self.subTest(fence=fence):
                with self.assertRaisesRegex(AssertionError, "latest changelog"):
                    self.assert_changelog("v1.2.3", "v1.2.3", example)
                self.assert_changelog("v1.2.3", "v1.2.3", current + "\n" + example + previous)
                history = current + "\n" + example + "[Checks](docs/release-notes-v1.2.2.md)"
                with self.assertRaisesRegex(AssertionError, "changelog evidence"):
                    self.assert_note_references(Path("CHANGELOG.md"), history, notes)

    def test_unnumbered_lead_review_is_internal(self):
        self.assertEqual(flagged_lines("Intro\nReady for lead review\nLead review pending"), [2, 3])
        self.assertEqual(flagged_lines("Owner decisions and review history"), [])

    def test_announced_release_matches_kit(self):
        version = self.assert_announcement((ROOT / "README.md").read_text(encoding="utf-8"))
        manifest = json.loads((ROOT / "RELEASE-MANIFEST.json").read_bytes())
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assert_changelog(version, manifest["release"], changelog)
        self.assertTrue((ROOT / "docs" / f"release-notes-{version}.md").is_file())

    def assert_note_references(self, path, text, notes):
        text = release_prose(text)
        if path in notes:
            title = text.partition("\n")[0]
            self.assertEqual(re.findall(rf"\b{COPY_VERSION}\b", title), [notes[path]], "note title")
        if "release-notes-" not in text:
            return
        if path == Path("CHANGELOG.md"):
            # A generic evidence link inherits its release from the level-two
            # heading. Reset at every section, including consolidated history.
            for section in re.split(rf"(?m)(?={SECTION})", text):
                heading = RELEASE_HEADING.match(section)
                version = heading[1] if heading and heading[1] != "Unreleased" else None
                self.assert_note_links(path, section, notes, version)
        else:
            self.assert_note_links(path, text, notes)

    def assert_note_links(self, path, text, notes, section_version=None):
        for label, target, closing in NOTE_LINK.findall(text):
            self.assertTrue(closing, "unclosed release note link")
            # Resolve against the referring document without opening arbitrary paths.
            destination = path.parent / target.partition("#")[0]
            self.assertTrue(destination in notes, "missing release note")
            versions = re.findall(rf"\b{COPY_VERSION}\b", label)
            if versions:
                self.assertEqual(versions, [notes[destination]], "note link label")
            elif section_version:
                self.assertEqual(section_version, notes[destination], "changelog evidence")

    def test_historical_note_references(self):
        old = Path("docs/release-notes-v1.2.2.md")
        current = Path("docs/release-notes-v1.2.3.md")
        notes = {old: "v1.2.2", current: "v1.2.3"}
        self.assert_note_references(current, f"# v1.2.3\n[Earlier]({old.name}#checks)", notes)
        index = f"[v1.2.3]({current.as_posix()}) "
        self.assert_note_references(Path("README.md"), index, notes)
        for link in ("[Earlier](docs/release-notes-v1.2.1.md)",
                     "[v1.2.1](docs/release-notes-v1.2.2.md)",
                     "[v1.2.2-rc.1](docs/release-notes-v1.2.2.md)"):
            with self.subTest(link=link), self.assertRaises(AssertionError):
                self.assert_note_references(Path("README.md"), index + link, notes)
        with self.assertRaisesRegex(AssertionError, "note title"):
            self.assert_note_references(old, "# v1.2.1\nSee v1.2.2", notes)

    def test_changelog_evidence_belongs_to_its_release(self):
        path = Path("CHANGELOG.md")
        old = "docs/release-notes-v1.2.2.md"
        current = "docs/release-notes-v1.2.3.md"
        notes = {Path(old): "v1.2.2", Path(current): "v1.2.3"}
        intro = f"## v1.2.3 — Current\n[Checks and limits]({current})\n"
        earlier = f"## v1.2.2 — Earlier\n### Adoption\n[release notes]({old})"
        self.assert_note_references(path, intro + earlier, notes)
        for wrong in (intro.replace(current, old) + earlier,
                      intro + earlier.replace(old, current)):
            with self.assertRaisesRegex(AssertionError, "changelog evidence"):
                self.assert_note_references(path, wrong, notes)
        # Explicit comparisons and consolidated history can cite older releases.
        self.assert_note_references(path, intro + f"[v1.2.2]({old})", notes)
        self.assert_note_references(path, intro + f"## v1.2.2–v1.2.3\n[Notes]({old})", notes)

    def test_unclosed_historical_note_link(self):
        old = Path("docs/release-notes-v1.2.2.md")
        notes = {old: "v1.2.2"}
        self.assert_note_references(Path("README.md"), "[[v1.2.2]](./docs/release-notes-v1.2.2.md)", notes)
        for suffix in ("", "\nSee more.", " and [More](docs/guide.md)"):
            with self.subTest(suffix=suffix), self.assertRaisesRegex(AssertionError, "unclosed"):
                self.assert_note_references(Path("README.md"), f"[Earlier]({old.as_posix()}" + suffix, notes)

    def test_readme_examples_cannot_supply_the_announcement_or_download(self):
        link = "[v1.2.3](docs/release-notes-v1.2.3.md)"
        download = "Extract the v1.2.3 source ZIP."
        for fence in ("```", "~~~"):
            example = fence + "markdown\n{}\n" + fence + "\n"
            with self.subTest(fence=fence):
                with self.assertRaisesRegex(AssertionError, "missing release"):
                    self.assert_announcement(example.format(link) + download)
                with self.assertRaisesRegex(AssertionError, "source ZIP"):
                    self.assert_announcement(link + "\n" + example.format(download))
                current = link + "\n" + download
                stale = example.format(current.replace("1.2.3", "1.2.2"))
                self.assertEqual(self.assert_announcement(stale + current), "v1.2.3")

    def test_commented_out_release_copy_cannot_supply_visible_instructions(self):
        link = "[v1.2.3](docs/release-notes-v1.2.3.md)"
        download = "Extract the v1.2.3 source ZIP."
        with self.assertRaisesRegex(AssertionError, "missing release"):
            self.assert_announcement(f"<!-- {link} -->\n{download}")
        with self.assertRaisesRegex(AssertionError, "source ZIP"):
            self.assert_announcement(f"{link}\n  <!-- draft\n{download}\n-->")

    def test_inline_comments_cannot_supply_announcement_or_download(self):
        link = "[v1.2.3](docs/release-notes-v1.2.3.md)"
        download = "Extract the v1.2.3 source ZIP."
        with self.assertRaisesRegex(AssertionError, "missing release"):
            self.assert_announcement(f"Latest <!-- {link} -->\n{download}")
        with self.assertRaisesRegex(AssertionError, "source ZIP"):
            self.assert_announcement(f"{link}\nInstall <!-- {download} -->")
        example = f"Latest <!-- stale --> {link} <!-- draft -->\n{download}"
        self.assertEqual(self.assert_announcement(example), "v1.2.3")

    def test_inline_comments_cannot_supply_note_version_or_link(self):
        path = Path("docs/release-notes-v1.2.3.md")
        notes = {path: "v1.2.3"}
        for title in ("<!-- v1.2.3 -->", "<!-- draft --> v1.2.3", "# Changes <!-- v1.2.3 -->"):
            with self.subTest(title=title), self.assertRaisesRegex(AssertionError, "note title"):
                self.assert_note_references(path, title + "\nSee v1.2.3", notes)
        text = "# v1.2.3 <!-- v1.2.2 -->\nDraft <!-- [Lead review](release-notes-v1.2.2.md) -->"
        self.assert_note_references(path, text, notes)
        self.assertEqual(flagged_lines(text), [2])

    def test_multiline_inline_comments_cannot_supply_release_copy(self):
        link = "[v1.2.3](docs/release-notes-v1.2.3.md)"
        download = "Extract the v1.2.3 source ZIP."
        for hidden in (f"{link}\nmore", f"draft\n{link}", f"draft\n{link}\nmore"):
            with self.subTest(hidden=hidden), self.assertRaisesRegex(AssertionError, "missing release"):
                self.assert_announcement(f"Latest <!-- {hidden} --> today\n{download}")
        with self.assertRaisesRegex(AssertionError, "source ZIP"):
            self.assert_announcement(f"{link}\nInstall <!-- draft\n{download} --> here")

    def test_multiline_inline_comments_keep_visible_suffix_and_private_review(self):
        link = "[v1.2.3](docs/release-notes-v1.2.3.md)"
        text = (f"Latest <!-- draft\nLead review\n--> {link} <!-- old\n"
                "v1.2.2 source ZIP --> Extract the v1.2.3 source ZIP.")
        self.assertEqual(self.assert_announcement(text), "v1.2.3")
        self.assertEqual(flagged_lines(text), [2])
        with self.assertRaisesRegex(AssertionError, "unclosed inline comment"):
            self.assert_changelog("v1.2.3", "v1.2.3", "## v1.2.3\nDraft <!-- old\n## v1.2.4")

    def test_literal_comment_markers_leave_visible_links_intact(self):
        link = "[v1.2.3](docs/release-notes-v1.2.3.md)"
        for marker in ("`<!--`", "``<!-- ` example``", r"\<!--"):
            with self.subTest(marker=marker):
                line = f"Marker {marker} {link} <!-- draft -->"
                self.assertEqual(self.assert_announcement(line + "\nv1.2.3 source ZIP"), "v1.2.3")

    def test_comment_blocks_and_fences_do_not_close_each_other(self):
        current = "## v1.2.3 — Current"
        with self.assertRaisesRegex(AssertionError, "unclosed block comment"):
            self.assert_changelog("v1.2.3", "v1.2.3", "<!--\n" + current)
        example = "<!-- draft\n~~~\n## Unreleased\n-->\n```\n<!--\n```\n"
        self.assert_changelog("v1.2.3", "v1.2.3", example + current)

    def test_unclosed_blocks_cannot_hide_later_releases(self):
        current = "## v1.2.3\n"
        for opener, body in (("<!-- draft", "```"), ("````md", "```"), ("  ~~~", "-->")):
            text = current + f"{opener}\n{body}\n## v1.2.4"
            with self.subTest(opener=opener), self.assertRaisesRegex(AssertionError, "unclosed"):
                self.assert_changelog("v1.2.3", "v1.2.3", text)

    def test_unclosed_blocks_after_valid_release_links(self):
        link = "[v1.2.3](docs/release-notes-v1.2.3.md)"
        readme = f"{link}\nExtract the v1.2.3 source ZIP.\n"
        with self.assertRaisesRegex(AssertionError, "unclosed"):
            self.assert_announcement(readme + "```sh\ninstall")
        path = Path("docs/release-notes-v1.2.3.md")
        text = f"# v1.2.3\n<!-- draft\n[Earlier]({path.name})"
        with self.assertRaisesRegex(AssertionError, "unclosed"):
            self.assert_note_references(path, text, {path: "v1.2.3"})
        self.assert_note_references(path, text + "\n-->", {path: "v1.2.3"})
        with self.assertRaisesRegex(AssertionError, "unclosed block comment"):
            self.assert_note_references(path, "# v1.2.3\n<!-- draft", {path: "v1.2.3"})
        self.assert_note_references(path, "# v1.2.3 <!-- draft\n-->", {path: "v1.2.3"})

    def test_commented_note_links_still_get_private_copy_review(self):
        path = Path("docs/release-notes-v1.2.3.md")
        text = "# v1.2.3\n<!--\n[Lead review](release-notes-v1.2.2.md)\n-->"
        self.assertEqual(flagged_lines(text), [3])
        self.assert_note_references(path, text, {path: "v1.2.3"})

    def test_note_examples_do_not_create_links_or_hide_private_copy(self):
        path = Path("docs/release-notes-v1.2.3.md")
        text = "# v1.2.3\n~~~markdown\n[Lead review](release-notes-v1.2.2.md)\n~~~"
        self.assertEqual(flagged_lines(text), [3])
        self.assert_note_references(path, text, {path: "v1.2.3"})
        with self.assertRaisesRegex(AssertionError, "missing release note"):
            self.assert_note_references(path, text + "\n[Previous](release-notes-v1.2.2.md)",
                                        {path: "v1.2.3"})

    def test_literal_links_and_images_cannot_supply_an_announcement(self):
        link = "[v1.2.3](docs/release-notes-v1.2.3.md)"
        download = "\nExtract the v1.2.3 source ZIP."
        for real in ("\\!" + link, link.replace("[v1.2.3]", "[![v1.2.3](badge.svg)]")):
            self.assertEqual(self.assert_announcement(real + download), "v1.2.3")
        for literal in (f"`{link}`", f"``example ` {link}``", "\\" + link, "!" + link):
            with self.subTest(literal=literal):
                with self.assertRaisesRegex(AssertionError, "missing release"):
                    self.assert_announcement(literal + download)
                real = link.replace("[v1.2.3]", "[`v1.2.3`]")
                self.assertEqual(self.assert_announcement(
                    literal.replace("1.2.3", "1.2.2") + " " + real + download), "v1.2.3")

    def test_literal_note_links_are_still_checked_for_private_copy(self):
        path = Path("README.md")
        link = "[Lead review](docs/release-notes-v1.2.2.md)"
        text = f"Example `{link}`"
        self.assertEqual(flagged_lines(text), [1])
        self.assert_note_references(path, text, {})
        with self.assertRaisesRegex(AssertionError, "missing release note"):
            self.assert_note_references(path, text + " " + link, {})

    def test_stale_announcement_cannot_hide_behind_current_link(self):
        readme = ("[**v1.2.3 · Changes**](docs/release-notes-v1.2.3.md)\n"
                  "Extract the v1.2.3 source ZIP.\n"
                  "[Earlier release](docs/release-notes-v1.2.2.md)")
        self.assertEqual(self.assert_announcement(readme), "v1.2.3")
        for field in ("**v1.2.3", "v1.2.3.md", "v1.2.3 source ZIP"):
            with self.subTest(field=field), self.assertRaises(AssertionError):
                self.assert_announcement(readme.replace(field, field.replace("1.2.3", "1.2.30")))

    def test_later_link_cannot_mask_broken_announcement_destination(self):
        readme = ("[**v1.2.3 · Changes**](docs/release-notes-v1.2.3.md)\n"
                  "Extract the v1.2.3 source ZIP.\n"
                  "[Changes in v1.2.3](docs/release-notes-v1.2.3.md)")
        self.assertEqual(self.assert_announcement(readme), "v1.2.3")
        with self.assertRaises(AssertionError):
            self.assert_announcement(readme.replace(")", "", 1))
        with self.assertRaises(AssertionError):
            self.assert_announcement(readme.replace("**v1.2.3", "**Latest", 1))
        for target in ("docs/release-notes-v1.2.md", "doc/release-notes-v1.2.3.md",
                       "docs/release-notes-v1.2.3.md.bak", "", "CHANGELOG.md"):
            with self.subTest(target=target), self.assertRaises(AssertionError):
                self.assert_announcement(readme.replace("docs/release-notes-v1.2.3.md", target, 1))

    def test_release_index_cannot_replace_a_missing_announcement(self):
        link = "[**v1.2.3 · Changes**](docs/release-notes-v1.2.3.md)"
        rest = "\nExtract the v1.2.3 source ZIP.\n" + link
        for broken in ("", link[1:], link.replace("](", "] ("), link.replace("](", "]")):
            with self.subTest(header=broken), self.assertRaisesRegex(AssertionError, "missing release"):
                self.assert_announcement(broken + rest)

    def test_version_prefix_cannot_stand_in_for_the_announced_release(self):
        stable = ("[**v1.2.3 · Changes**](docs/release-notes-v1.2.3.md)\n"
                  "Extract the v1.2.3 source ZIP.")
        for suffix in ("-rc.1", "+preview", ".4"):
            other = "v1.2.3" + suffix
            with self.subTest(label=other), self.assertRaises(AssertionError):
                self.assert_announcement(stable.replace("v1.2.3", other, 1))
            with self.subTest(link=other), self.assertRaises(AssertionError):
                self.assert_announcement(f"[{other}](docs/release-notes-{other}.md)\n" + stable)
            with self.subTest(download=other), self.assertRaises(AssertionError):
                self.assert_announcement(stable + f" Or extract the {other} source ZIP.")

    def test_release_copy(self):
        notes = {p.relative_to(ROOT): p.stem[len("release-notes-"):]
                 for p in sorted((ROOT / "docs").glob("release-notes-*.md"))}
        self.assertTrue(notes)
        for path in [Path("README.md"), Path("CHANGELOG.md"), *notes]:
            with self.subTest(document=path.name):
                # Report line numbers only. Never copy the flagged text to CI logs.
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertEqual(flagged_lines(text), [])
                self.assert_note_references(path, text, notes)

    def test_product_and_version_are_public(self):
        self.assertEqual(flagged_lines("Create with AI in v0.38.0\nOwner Inbox decisions"), [])

    def test_underscore_emphasis_does_not_hide_private_copy(self):
        address = ".".join(("192", "0", "2", "1"))
        values = ("round 12", "lead review", "lab" + ".local", "localhost", "/media", address)
        for index, value in enumerate(values):
            for mark in ("_", "__", "___", "&#95;", "%5F"):
                with self.subTest(case=index, mark=mark):
                    self.assertEqual(flagged_lines(f"Intro\nSee ({mark}{value}{mark})."), [2])
        self.assertEqual(flagged_lines("_Create with AI_ and __v1.2.3__"), [])
        self.assertEqual(flagged_lines("allow_localhost_access and is_round_12"), [])
        self.assertEqual(flagged_lines("Intro\n_round 1_ and __round 2__"), [2])

    def test_machine_references_in_markdown(self):
        node = "example-node"
        cases = (f"https://{node}:8000/path", f"ssh://user@{node}/repo",
                 f"ws://{node}/", f"[link](https://{node})", "localhost",
                 "Host:" + ":".join(("2001", "db8", "", "1")) + ",",
                 "`/media`", "`/home`", "`/Users`")
        for i, case in enumerate(cases):
            with self.subTest(case=i):
                self.assertEqual(flagged_lines(case), [1])
        self.assertEqual(flagged_lines("[Source](https://github.com/example/repo) "
                                       "docs/media-guide.md and docs/home.md"), [])

    def test_short_hosts_in_transfer_links_and_prose(self):
        for scheme in ("scp", "sftp", "smb", "ftp", "ftps", "file", "git", "https"):
            with self.subTest(scheme=scheme):
                prefix = scheme + "://"
                for target in ("example-node/share", "user@example-node/share",
                               "example-node.", "example-node, then continue",
                               "example-node:22/share", "example%2Dnode/share"):
                    self.assertEqual(flagged_lines(f"Intro\nSee {prefix}{target}"), [2])
                for target in ("example.org/share", "user@example.org:22/share",
                               "example.org.", "/docs/guide.md"):
                    self.assertEqual(flagged_lines(f"See {prefix}{target}"), [])

    def test_network_path_links_and_authority_boundaries(self):
        for link in ("[Guide](//example-node/share)", "![Badge](//example-node)",
                     '<a href="//user@example-node:22/">Guide</a>',
                     '<img src=//example-node/icon>', "[ref]: //example-node/path",
                     "[Guide](&#47;%2Fexample%2Dnode/share)"):
            with self.subTest(link=link):
                self.assertEqual(flagged_lines("Intro\n" + link), [2])
        for public in ("[Guide](//example.org/share)", "//user@example.org/path",
                       "https://example.org//chapter/", "docs//chapter/index.md",
                       "file:///docs/guide.md", "https://example.org?mention=@reader",
                       "https://example.org#@reader", "count // divisor"):
            with self.subTest(public=public):
                self.assertEqual(flagged_lines(public), [])

    def test_short_hosts_at_markup_boundaries(self):
        for wrapper in ('"{}"', "'{}'", '“{}”', '‘{}’', '**{}**', '~~{}~~',
                        '<a href="{}">link</a>', '<code>{}</code>', '&quot;{}&quot;'):
            with self.subTest(wrapper=wrapper):
                for scheme in ("https", "ws", "ssh"):
                    prefix = scheme + "://"
                    self.assertEqual(flagged_lines("Intro\n" + wrapper.format(prefix + "example-node")), [2])
                    self.assertEqual(flagged_lines(wrapper.format(prefix + "example.org")), [])
        # Apostrophes, stars and tildes are legal within a URL. A closing
        # delimiter must not turn part of a public authority into a short host.
        for user in ("o'neil", "a*b", "a~b"):
            self.assertEqual(flagged_lines(f"https://{user}@example.org"), [])

    def test_encoded_references_keep_source_line_numbers(self):
        for link in ("file:///%68ome/demo", "%2Fmedia%2Fdemo", "&#47;Users/demo",
                     "https://example%2Dnode/", "https://demo&#x2e;internal/",
                     "https://" + "%2E".join(("192", "0", "2", "1")) + "/",
                     "file://&#37;2Fhome/demo"):
            with self.subTest(link=link):
                self.assertEqual(flagged_lines(f"Intro\n[details]({link})"), [2])
        self.assertEqual(flagged_lines("[Guide](docs/user%20guide.md)" + " &amp; [API](https://example.org/?q=100%25)"), [])

    def test_windows_profile_and_network_paths(self):
        for path in (r"C:\Users\demo\Desktop", r"d:\users\demo", r"\Users\demo",
                     r"C:\\Users\\demo", "file:///C:%5CUsers%5Cdemo",
                     r"\\example-node\share\file", r"\\?\UNC\example-node\share",
                     r"\\?\C:\Users\demo", r"\\example-node.example.org\folder"):
            with self.subTest(path=path):
                self.assertEqual(flagged_lines(f"Intro\n`{path}`"), [2])
        for path in (r"C:\Program Files\Commroom", r"C:\\Program\\Commroom", r"docs\users-guide.md",
                     r"docs\users.md", r"\\?\C:\Program Files\Commroom",
                     r"Use `\\` to escape a backslash"):
            with self.subTest(path=path):
                self.assertEqual(flagged_lines(path), [])

    def test_short_hosts_in_shell_examples(self):
        node = "example-node"
        for command in (f"ssh user@{node}", f"git clone git@{node}:org/repo.git",
                        f"scp file user@{node}:folder/", f"ssh {node} uptime",
                        f"ssh -p 2222 user@{node}"):
            with self.subTest(command=command):
                self.assertEqual(flagged_lines(f"Example\n`{command}`"), [2])
        for public in ("git clone git@github.com:org/repo.git", "ssh git@example.org",
                       "SSH status is available", "Desktop SSH profiles", "@scope/package",
                       "Write to user@example.org", "ssh -V", "package@latest: changes"):
            with self.subTest(public=public):
                self.assertEqual(flagged_lines(public), [])

    def test_short_hosts_after_ssh_options_and_in_file_transfers(self):
        node = "example-node"
        for command in (f"ssh -v -p2222 {node}", f"ssh -o BatchMode=yes user@{node}",
                        f'ssh -i "demo key" -T {node} uptime', f"ssh -- {node}",
                        f"scp -P 2222 file {node}:folder/", f"scp {node}:file .",
                        f"sftp -b commands {node}", f"sftp -C {node}:folder/",
                        f"ssh -vp2222 {node}", f"ssh -oUser=demo {node}"):
            with self.subTest(command=command):
                self.assertEqual(flagged_lines(f"Example\n`{command}`"), [2])
        for command in ("ssh -p2222 git@example.org", "ssh -o BatchMode=yes example.org uptime",
                        "ssh -i 'demo key' example.org", "ssh -V", "ssh -Q key",
                        "scp file example.org:folder/",
                        "scp ./notes:today .", "sftp -b commands example.org"):
            with self.subTest(command=command):
                self.assertEqual(flagged_lines(f"`{command}`"), [])

    def test_intermediate_ssh_hosts_even_with_public_destination(self):
        for option in ("-J jump", "-Jjump", "-vJ jump:2222", "-J user@jump",
                       "-J example.org,user@jump:2222", "-o ProxyJump=jump",
                       '-o "ProxyJump jump"', "-oproxyjump=jump", "-o HostName=jump"):
            for tool, target in (("ssh", "example.org"), ("scp", "file example.org:dir"),
                                 ("sftp", "example.org")):
                with self.subTest(tool=tool, option=option):
                    self.assertEqual(flagged_lines(f"`{tool} {option} {target}`"), [1])
        for option in ("-J user@example.org:2222,example.net", "-o ProxyJump=none",
                       "-o HostName=example.org", "-o User=demo", "-iJ"):
            with self.subTest(option=option):
                self.assertEqual(flagged_lines(f"`ssh {option} example.org`"), [])

    def test_internal_copy_is_flagged_even_in_old_sections(self):
        self.assertEqual(flagged_lines("## Current\n## Older\nREVIEW-42\nround 7"), [3, 4])
        for entry in ("lab" + ".local", "/media/example", ".".join(["192", "0", "2", "1"]) + ":80",
                      "[" + ":" * 2 + "1]"):
            self.assertEqual(flagged_lines(entry), [1])

    def test_compact_run_labels_in_evidence_tables(self):
        for label in ("Round179", "ROUND-180", "Round #181", "Round186's", "INVALID/STOP/noACK"):
            with self.subTest(label=label):
                self.assertEqual(flagged_lines(f"| Evidence | {label} |"), [1])
        self.assertEqual(flagged_lines("Round-trip time. Round numbers to two digits."), [])

    def test_ipv6_next_to_labels_and_punctuation(self):
        full = ":".join(("2001", "db8", "0", "0", "0", "0", "0", "1"))
        loopback = ":" * 2 + "1"
        for index, line in enumerate(("Node:" + full, "Host:" + loopback,
                                      "Address:" + full + ".", "Address:" + loopback,
                                      "Node:" + loopback, "Code:" + full + "/64")):
            with self.subTest(case=index):
                self.assertEqual(flagged_lines(line), [1])
        self.assertEqual(flagged_lines("Time:12:34:56. Node:ready. Code:abc:def"), [])

    def test_address_boundaries_and_internal_labels(self):
        address = ".".join(["192", "0", "2", "1"])
        examples = ("Host:" + address, address + ":80.", "lab" + ".LOCAL",
                    "Lead review 7", "This round", "SSH0", "review-42")
        for i, example in enumerate(examples):
            with self.subTest(case=i):
                self.assertEqual(flagged_lines(example), [1])
        self.assertEqual(flagged_lines("Create with AI. Round the parsed numbers. "
                                       "Select a revision round."), [])
