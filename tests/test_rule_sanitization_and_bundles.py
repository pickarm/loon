"""Regression tests for Loon 3.5.5 rule sanitization, no-resolve, ChinaIP ordering, and Streaming deduplication."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build
import render_config as rc


class RuleSanitizationTests(unittest.TestCase):
    def test_rule_set_is_not_allowed_and_returns_none(self):
        self.assertNotIn("RULE-SET", build.RULE_TYPES)
        self.assertIsNone(build.normalize_rule("RULE-SET,https://example.com/a.list,PROXY"))

    def test_ipv6_in_ip_cidr_is_corrected_to_ip_cidr6(self):
        self.assertEqual(
            build.normalize_rule("IP-CIDR,2001:67c:4e8::/48"),
            "IP-CIDR6,2001:67c:4e8::/48",
        )
        self.assertEqual(
            build.normalize_rule("IP-CIDR,2001:67c:4e8::/48", force_no_resolve=True),
            "IP-CIDR6,2001:67c:4e8::/48,no-resolve",
        )

    def test_ipv4_in_ip_cidr6_is_corrected_to_ip_cidr(self):
        self.assertEqual(
            build.normalize_rule("IP-CIDR6,1.2.3.0/24"),
            "IP-CIDR,1.2.3.0/24",
        )

    def test_invalid_ip_cidr_raises_value_error(self):
        with self.assertRaises(ValueError):
            build.normalize_rule("IP-CIDR,not-a-cidr/24")

    def test_non_canonical_cidr_is_normalized_to_network_address(self):
        self.assertEqual(
            build.normalize_rule("IP-CIDR,205.164.56.29/24,no-resolve"),
            "IP-CIDR,205.164.56.0/24,no-resolve",
        )
        self.assertEqual(
            build.normalize_rule("IP-CIDR6,2400:3200:1500::169/32,no-resolve"),
            "IP-CIDR6,2400:3200::/32,no-resolve",
        )

    def test_invalid_ip_asn_raises_value_error(self):
        with self.assertRaises(ValueError):
            build.normalize_rule("IP-ASN,abc")

    def test_url_regex_quotes_only_when_needed(self):
        self.assertEqual(
            build.normalize_rule(r"URL-REGEX,assets\d+\.xboxlive\.(com|cn)"),
            r"URL-REGEX,assets\d+\.xboxlive\.(com|cn)",
        )
        self.assertEqual(
            build.normalize_rule(r'URL-REGEX,"assets\d+\.xboxlive\.(com|cn)"'),
            r"URL-REGEX,assets\d+\.xboxlive\.(com|cn)",
        )
        self.assertEqual(
            build.normalize_rule(r'URL-REGEX,"^https://a\.com/x{1,3}",PROXY'),
            r'URL-REGEX,"^https://a\.com/x{1,3}"',
        )

    def test_user_agent_quotes_only_when_needed(self):
        self.assertEqual(
            build.normalize_rule("USER-AGENT,AppleNews*"),
            "USER-AGENT,AppleNews*",
        )
        self.assertEqual(
            build.normalize_rule('USER-AGENT,"Apple*"'),
            "USER-AGENT,Apple*",
        )
        self.assertEqual(
            build.normalize_rule('USER-AGENT,"Foo,Bar*"'),
            'USER-AGENT,"Foo,Bar*"',
        )

    def test_logical_rule_strips_spaces_outside_quotes(self):
        self.assertEqual(
            build.normalize_rule(
                "AND,((DOMAIN-KEYWORD, chatgpt-async-webps-prod-), (DOMAIN-SUFFIX, webpubsub.azure.com))"
            ),
            "AND,((DOMAIN-KEYWORD,chatgpt-async-webps-prod-),(DOMAIN-SUFFIX,webpubsub.azure.com))",
        )
        self.assertEqual(
            build.normalize_rule(
                'AND,((PROCESS-NAME, "Google Chrome"), (DOMAIN-SUFFIX, example.com))'
            ),
            'AND,((PROCESS-NAME,"Google Chrome"),(DOMAIN-SUFFIX,example.com))',
        )

    def test_override_ai_list_uses_space_free_logical_rules(self):
        lines = [
            line.strip()
            for line in (ROOT / "override" / "ai.list").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        expected = {
            "AND,((DOMAIN-KEYWORD,chatgpt-async-webps-prod-),(DOMAIN-SUFFIX,webpubsub.azure.com))",
            "AND,((DOMAIN-KEYWORD,openaicom-api-),(DOMAIN-SUFFIX,azurefd.net))",
        }
        self.assertTrue(expected.issubset(set(lines)))
        spaced = [line for line in lines if line.startswith(("AND,", "OR,", "NOT,")) and ", " in line]
        self.assertEqual(spaced, [])


class NoResolveAndBundleOrderingTests(unittest.TestCase):
    def test_allow_dns_resolve_rulesets_only_contains_china_ip(self):
        self.assertEqual(build.ALLOW_DNS_RESOLVE_RULESETS, frozenset({"China/ChinaIP.list"}))

    def test_force_no_resolve_behavior(self):
        self.assertEqual(
            build.normalize_rule("IP-CIDR,91.108.8.0/21", force_no_resolve=True),
            "IP-CIDR,91.108.8.0/21,no-resolve",
        )
        self.assertEqual(
            build.normalize_rule("IP-ASN,62041", force_no_resolve=True),
            "IP-ASN,62041,no-resolve",
        )
        self.assertEqual(
            build.normalize_rule("IP-CIDR,1.1.8.0/24", force_no_resolve=False),
            "IP-CIDR,1.1.8.0/24",
        )

    def test_bundle_specs_order_and_streaming_deduplication(self):
        specs = rc.BUNDLE_SPECS
        paths = [spec["path"] for spec in specs]
        self.assertEqual(paths.count("Bundles/Streaming.list"), 1)
        self.assertNotIn("Bundles/YouTube.list", paths)
        self.assertNotIn("Bundles/Netflix.list", paths)

        china_idx = paths.index("Bundles/ChinaIP.list")
        blacklist_idx = paths.index("Bundles/Blacklist.list")
        fallback_idx = paths.index("Bundles/Fallback.list")
        self.assertGreater(china_idx, blacklist_idx)
        self.assertGreater(china_idx, fallback_idx)
        self.assertEqual(specs[china_idx]["policy"], "DIRECT")
        self.assertEqual(specs[china_idx].get("kind"), "china_ip")

    def test_validate_bundle_rules_rejects_bad_rules(self):
        normal_spec = {"policy": "📲 电报消息", "path": "Bundles/Telegram.list", "tag": "📲 电报消息"}
        invalid_cases = [
            {"RULE-SET,https://example.com/a.list"},
            {"IP-CIDR,2001:67c:4e8::/48,no-resolve"},
            {"IP-CIDR6,1.2.3.0/24,no-resolve"},
            {"IP-CIDR,205.164.56.29/24,no-resolve"},
            {"IP-CIDR6,2400:3200:1500::169/32,no-resolve"},
            {r'URL-REGEX,"assets\d+\.xboxlive\.(com|cn)"'},
            {'USER-AGENT,"AppleNews*"'},
            {"URL-REGEX,^https://a\\.com/x{1,3}"},
            {"AND,((DOMAIN-KEYWORD, foo), (DOMAIN-SUFFIX, bar.com))"},
            {"IP-CIDR,91.108.8.0/21"},
            {"IP-CIDR6,2001:67c:4e8::/48"},
            {"IP-ASN,62041"},
            {"IP-ASN,abc,no-resolve"},
        ]
        for rules in invalid_cases:
            with self.subTest(rules=rules):
                with self.assertRaises(ValueError):
                    rc.validate_bundle_rules(normal_spec, rules)

    def test_all_flavors_use_direct_github_raw_without_cdn_or_mirror(self):
        for name, flavor in rc.FLAVORS.items():
            with self.subTest(flavor=name):
                self.assertEqual(flavor["github_mode"], "raw")
                self.assertTrue(flavor["rules_base"].startswith("https://raw.githubusercontent.com/"))
                self.assertNotIn("cdn.jsdelivr.net", flavor["rules_base"])
                self.assertNotIn("githubproxy.cc", flavor["rules_base"])

    def test_template_personal_rule_order_and_validation(self):
        rc.validate_template_policy_groups()
        match = re.search(r"(?ms)^\[Remote Rule\]\s*$\n(.*?)(?=^\[|\Z)", rc.TEMPLATE)
        self.assertIsNotNone(match)
        block = match.group(1)
        markers = [
            "/personal/loon/reject.list",
            "/personal/loon/direct.list",
            "/personal/loon/ai.list",
            "/personal/loon/telegram.list",
            "/personal/loon/finance.list",
            "/personal/loon/media.list",
            "/personal/loon/proxy.list",
            "/personal/loon/auto.list",
        ]
        positions = [block.index(m) for m in markers]
        self.assertEqual(positions, sorted(positions))

    def test_template_omits_local_sections_to_prevent_overwrite(self):
        for section in rc.FORBIDDEN_LOCAL_SECTIONS:
            self.assertIsNone(
                re.search(rf"(?m)^{re.escape(section)}\s*$", rc.TEMPLATE),
                f"template must omit {section}",
            )
        for required_section in (
            "[General]",
            "[Remote Filter]",
            "[Proxy Group]",
            "[Remote Rule]",
            "[Plugin]",
        ):
            self.assertIsNotNone(
                re.search(rf"(?m)^{re.escape(required_section)}\s*$", rc.TEMPLATE),
                f"template missing {required_section}",
            )

    def test_global_remote_filter_syntax_and_matching(self):
        match = re.search(r'(?m)^全球节点 = NameRegex,FilterKey="([^"]+)"\s*$', rc.TEMPLATE)
        self.assertIsNotNone(match, "全球节点 must use NameRegex,FilterKey=\"...\" without spaces")
        pattern_str = match.group(1)
        self.assertNotIn("\\", pattern_str, "FilterKey must not contain raw backslash escapes")
        pattern = re.compile(pattern_str)
        for valid_name in (
            "🇭🇰 香港 01",
            "🇺🇸 US-VLESS-Reality",
            "日本东京-01",
            "House-Node",
            "SG-Auto",
        ):
            self.assertIsNotNone(pattern.search(valid_name), f"should keep node: {valid_name}")
        for noise_name in (
            "剩余流量：100GB",
            "套餐到期：2026-12-31",
            "官网：example.com",
            "Expire: 2026",
            "Traffic: 50GB",
        ):
            self.assertIsNone(pattern.search(noise_name), f"should filter noise node: {noise_name}")

    def test_global_select_supports_auto_and_manual_nodes(self):
        rc.validate_template_policy_groups()
        self.assertEqual(rc.group_line("♻️ 全局优选"), "select,⚡ 自动测速,全球节点")
        auto_line = rc.group_line("⚡ 自动测速")
        self.assertIsNotNone(auto_line)
        self.assertTrue(auto_line.startswith("url-test,全球节点,"))
        self.assertNotIn("hidden", auto_line)

    def test_build_bundles_splits_china_ip_merges_streaming_and_writes_stubs(self):
        with tempfile.TemporaryDirectory() as tmp:
            rule_dir = Path(tmp) / "rules"
            synthetic = {
                "AI/OpenAI.list": "DOMAIN-SUFFIX,openai.com\n",
                "Social/Telegram.list": "DOMAIN-SUFFIX,telegram.org\nIP-CIDR,91.108.8.0/21,no-resolve\n",
                "Streaming/YouTube.list": "DOMAIN-SUFFIX,youtube.com\n",
                "Streaming/Netflix.list": "DOMAIN-SUFFIX,netflix.com\n",
                "Finance/PayPal.list": "DOMAIN-SUFFIX,paypal.com\n",
                "Basic/LAN.list": "IP-CIDR,192.168.0.0/16,no-resolve\n",
                "China/Direct.list": "DOMAIN-SUFFIX,baidu.com\n",
                "China/ChinaIP.list": "IP-CIDR,1.1.8.0/24\nIP-CIDR6,2400:3200::/32\n",
                "Blacklist/Blocked.list": "DOMAIN-SUFFIX,blocked.example\nIP-CIDR,1.1.8.0/24,no-resolve\nIP-CIDR6,2400:3200::/32,no-resolve\n",
                "Proxy/Global.list": "DOMAIN-SUFFIX,global.example\n",
            }
            cfg = {
                "rulesets": [
                    {"name": "OpenAI", "path": "AI/OpenAI.list", "policy": "🤖 OpenAI"},
                    {"name": "Telegram", "path": "Social/Telegram.list", "policy": "💬 Telegram"},
                    {"name": "YouTube", "path": "Streaming/YouTube.list", "policy": "📺 YouTube"},
                    {"name": "Netflix", "path": "Streaming/Netflix.list", "policy": "🎬 Netflix"},
                    {"name": "PayPal", "path": "Finance/PayPal.list", "policy": "💳 金融支付"},
                    {"name": "LAN", "path": "Basic/LAN.list", "policy": "DIRECT"},
                    {"name": "ChinaDirect", "path": "China/Direct.list", "policy": "DIRECT"},
                    {"name": "ChinaIP", "path": "China/ChinaIP.list", "policy": "DIRECT"},
                    {
                        "name": "BlockedSites",
                        "path": "Blacklist/Blocked.list",
                        "policy": "🌍 国外网站",
                        "blacklist_residual": True,
                    },
                    {"name": "GlobalProxy", "path": "Proxy/Global.list", "policy": "🌍 国外网站"},
                ]
            }
            for rel, content in synthetic.items():
                p = rule_dir / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(content, encoding="utf-8")

            orig_rule_dir = rc.RULE_DIR
            orig_cfg = rc.CFG
            try:
                rc.RULE_DIR = rule_dir
                rc.CFG = cfg
                built = rc.build_bundles()
            finally:
                rc.RULE_DIR = orig_rule_dir
                rc.CFG = orig_cfg

            direct_rules = rc.file_rules(rule_dir / "Bundles" / "Direct.list")
            self.assertIn("DOMAIN-SUFFIX,baidu.com", direct_rules)
            self.assertIn("IP-CIDR,192.168.0.0/16,no-resolve", direct_rules)
            self.assertNotIn("IP-CIDR,1.1.8.0/24", direct_rules)
            self.assertNotIn("IP-CIDR6,2400:3200::/32", direct_rules)
            for r in direct_rules:
                if r.startswith(("IP-CIDR,", "IP-CIDR6,", "IP-ASN,")):
                    self.assertTrue(r.endswith(",no-resolve"), r)

            china_ip_rules = rc.file_rules(rule_dir / "Bundles" / "ChinaIP.list")
            self.assertEqual(china_ip_rules, {"IP-CIDR,1.1.8.0/24", "IP-CIDR6,2400:3200::/32"})

            blacklist_rules = rc.file_rules(rule_dir / "Bundles" / "Blacklist.list")
            self.assertEqual(blacklist_rules, {"DOMAIN-SUFFIX,blocked.example"})

            streaming_rules = rc.file_rules(rule_dir / "Bundles" / "Streaming.list")
            self.assertEqual(streaming_rules, {"DOMAIN-SUFFIX,youtube.com", "DOMAIN-SUFFIX,netflix.com"})

            for stub_name in ("YouTube.list", "Netflix.list"):
                stub_path = rule_dir / "Bundles" / stub_name
                self.assertTrue(stub_path.exists(), stub_name)
                stub_rules = rc.file_rules(stub_path)
                self.assertEqual(stub_rules, {"DOMAIN,deprecated-merged-into-streaming.invalid"})

            remote = rc.remote_rules("https://example.com/rules", built)
            self.assertIn("https://example.com/rules/Bundles/Streaming.list", remote)
            self.assertIn("https://example.com/rules/Bundles/ChinaIP.list", remote)
            self.assertNotIn("Bundles/YouTube.list", remote)
            self.assertNotIn("Bundles/Netflix.list", remote)
            self.assertGreater(
                remote.index("Bundles/ChinaIP.list"),
                remote.index("Bundles/Fallback.list"),
            )


if __name__ == "__main__":
    unittest.main()
