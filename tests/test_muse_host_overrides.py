"""Regression checks for Meta Muse iOS AI routing overrides."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import render_config as renderer


EXPECTED_MUSE_RULES = {
    "DOMAIN-SUFFIX,muse.ai",
    "DOMAIN-SUFFIX,museai.com",
    "DOMAIN-SUFFIX,meta.ai",
    "DOMAIN-SUFFIX,metaaivm.com",
    "DOMAIN-SUFFIX,metaaiusercontent.com",
    "DOMAIN-SUFFIX,ecto1.ai",
    "DOMAIN-SUFFIX,ecto1usercontent.com",
    "DOMAIN-SUFFIX,ai.meta.com",
    "DOMAIN-SUFFIX,aidemos.meta.com",
    "DOMAIN-SUFFIX,customer.prod.willow606.com",
    "DOMAIN-SUFFIX,meta-agents-apps.workers.dev",
    "DOMAIN,node.hatch.one",
    "DOMAIN,auth.meta.com",
    "DOMAIN,accountscenter.meta.com",
    "DOMAIN,ar-genai.graph.meta.com",
    "DOMAIN,imagine.meta.com",
    "DOMAIN,meta.graph.meta.com",
    "DOMAIN,genai-hatch-realtime.facebook.com",
    "DOMAIN,meta-ai-realtime.facebook.com",
    "DOMAIN,shortwave.facebook.com",
    "DOMAIN,connect.facebook.net",
    "DOMAIN,nest-static.fbcdn.net",
    "DOMAIN,meta-ohttp-config-prod.fastly-edge.com",
    "DOMAIN,meta-ohttp-relay-prod.fastly-edge.com",
    "DOMAIN,meta.hpke-keys.privacy-gateway.cloudflare.com",
    "DOMAIN,meta.privacy-gateway.cloudflare.com",
    "DOMAIN,ohttp-gateway.atmeta.com",
}

FORBIDDEN_BROAD_RULES = {
    "DOMAIN-SUFFIX,facebook.com",
    "DOMAIN-SUFFIX,fbcdn.net",
    "DOMAIN-SUFFIX,meta.com",
    "DOMAIN-SUFFIX,cloudflare.com",
    "DOMAIN-SUFFIX,fastly-edge.com",
    "DOMAIN-KEYWORD,meta",
    "DOMAIN-KEYWORD,facebook",
}


class MuseOverridesTest(unittest.TestCase):
    def test_expected_muse_rules_are_complete_and_scoped(self):
        override = ROOT / "override" / "muse.list"
        entries = {
            line.strip()
            for line in override.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        }
        self.assertEqual(entries, EXPECTED_MUSE_RULES)
        self.assertTrue(entries.isdisjoint(FORBIDDEN_BROAD_RULES))

    def test_ai_bundle_precedes_direct_and_blacklist(self):
        names = [spec["path"] for spec in renderer.BUNDLE_SPECS]
        self.assertLess(names.index("Bundles/AI.list"), names.index("Bundles/Direct.list"))
        self.assertLess(names.index("Bundles/AI.list"), names.index("Bundles/Blacklist.list"))


if __name__ == "__main__":
    unittest.main()
