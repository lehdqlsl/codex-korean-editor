from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = PLUGIN_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import scan_korean_style
import verify_fidelity


class StyleScanTests(unittest.TestCase):
    def test_masks_code_urls_and_quotes(self) -> None:
        text = (
            "결론적으로 이 선택은 중요하다.\n"
            "`결론적으로`는 코드다.\n"
            '"시사하는 바가 크다"는 직접 인용이다.\n'
            "https://example.com/결론적으로\n"
        )
        result = scan_korean_style.scan(text)
        findings = result["findings"]
        self.assertEqual([item["rule_id"] for item in findings], ["T01"])

    def test_route_becomes_strict_for_long_text(self) -> None:
        result = scan_korean_style.scan("자연스러운 문장입니다. " * 400)
        self.assertEqual(result["route_hint"], "strict")


class FidelityTests(unittest.TestCase):
    def test_passes_when_protected_atoms_are_preserved(self) -> None:
        original = "2026-08-14에 `make test`를 실행합니다. 자세한 내용은 https://example.com을 봅니다."
        revised = "`make test`는 2026-08-14에 실행합니다. 자세한 설명은 https://example.com에서 확인합니다."
        result = verify_fidelity.assess(original, revised)
        self.assertEqual(result["status"], "pass")
        self.assertFalse(result["missing_protected"])
        self.assertFalse(result["added_protected"])

    def test_fails_when_quantity_changes(self) -> None:
        original = "처리 시간은 30분이며 성공률은 98%입니다."
        revised = "처리 시간은 20분이며 성공률은 98%입니다."
        result = verify_fidelity.assess(original, revised)
        self.assertEqual(result["status"], "fail")
        self.assertIn("quantity", result["missing_protected"])
        self.assertIn("quantity", result["added_protected"])

    def test_fails_when_code_fence_changes(self) -> None:
        original = "설명\n```bash\nmake test\n```\n"
        revised = "설명\n```bash\nmake lint\n```\n"
        result = verify_fidelity.assess(original, revised)
        self.assertEqual(result["status"], "fail")
        self.assertIn("code_fence", result["missing_protected"])

    def test_warns_on_structural_change(self) -> None:
        original = "# 제목\n\n본문입니다."
        revised = "## 제목\n\n본문입니다."
        result = verify_fidelity.assess(original, revised)
        self.assertEqual(result["status"], "warn")
        self.assertIn("heading_levels", result["structure_changes"])


class PackageTests(unittest.TestCase):
    def test_manifest_and_marketplace_resolve(self) -> None:
        manifest = json.loads(
            (PLUGIN_ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8")
        )
        marketplace = json.loads(
            (REPOSITORY_ROOT / ".agents/plugins/marketplace.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(manifest["name"], "codex-korean-editor")
        self.assertEqual(marketplace["name"], "codex-korean-editor")
        entry = marketplace["plugins"][0]
        self.assertEqual(entry["name"], manifest["name"])
        self.assertTrue((REPOSITORY_ROOT / entry["source"]["path"]).resolve().is_dir())
        self.assertTrue(
            (PLUGIN_ROOT / manifest["interface"]["composerIcon"]).resolve().is_file()
        )

    def test_public_listing_metadata_and_policies(self) -> None:
        manifest = json.loads(
            (PLUGIN_ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8")
        )
        interface = manifest["interface"]
        self.assertEqual(manifest["version"], "0.2.0")
        self.assertEqual(len(interface["defaultPrompt"]), 3)
        self.assertTrue(interface["privacyPolicyURL"].startswith("https://"))
        self.assertTrue(interface["termsOfServiceURL"].startswith("https://"))
        self.assertTrue((REPOSITORY_ROOT / "PRIVACY.md").is_file())
        self.assertTrue((REPOSITORY_ROOT / "TERMS.md").is_file())
        self.assertTrue((REPOSITORY_ROOT / "SUPPORT.md").is_file())
        self.assertTrue((PLUGIN_ROOT / interface["logo"]).resolve().is_file())

    def test_submission_materials_have_required_cases(self) -> None:
        submission = (REPOSITORY_ROOT / "submission/portal-copy.md").read_text(
            encoding="utf-8"
        )
        self.assertEqual(len(re.findall(r"^### Positive [1-5]$", submission, re.M)), 5)
        self.assertEqual(len(re.findall(r"^### Negative [1-3]$", submission, re.M)), 3)
        self.assertIn("Initial public submission", submission)

    def test_skills_include_cross_surface_fallbacks(self) -> None:
        polish = (PLUGIN_ROOT / "skills/polish-korean/SKILL.md").read_text(
            encoding="utf-8"
        )
        audit = (PLUGIN_ROOT / "skills/audit-korean/SKILL.md").read_text(
            encoding="utf-8"
        )
        diff = (PLUGIN_ROOT / "skills/polish-diff/SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("If execution is unavailable", polish)
        self.assertIn("If execution is unavailable", audit)
        self.assertIn("If not, do not simulate a diff", diff)

    def test_skill_metadata_is_complete(self) -> None:
        for skill_dir in sorted((PLUGIN_ROOT / "skills").iterdir()):
            skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            match = re.match(
                r"---\nname: ([a-z0-9-]+)\ndescription: (.+?)\n---\n",
                skill_text,
                re.DOTALL,
            )
            self.assertIsNotNone(match, skill_dir.name)
            assert match is not None
            self.assertEqual(match.group(1), skill_dir.name)
            self.assertGreater(len(match.group(2)), 80)
            openai_yaml = (skill_dir / "agents/openai.yaml").read_text(encoding="utf-8")
            self.assertIn(f"${skill_dir.name}", openai_yaml)
            self.assertNotIn("TODO", skill_text + openai_yaml)


if __name__ == "__main__":
    unittest.main()
