import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("public-discovery-audit.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

class DiscoveryContracts(unittest.TestCase):
    def test_complete_head(self):
        url = "https://example.invalid/"
        body = f'<html lang="en"><head><title>Example</title><meta name="description" content="Test"><link rel="canonical" href="{url}"><meta property="og:title" content="Title"><meta property="og:description" content="Test"><meta property="og:url" content="{url}"><meta property="og:image" content="https://example.invalid/image.png"><meta name="twitter:card" content="summary"><script type="application/ld+json">{{"@type":"WebSite"}}</script></head></html>'
        result = audit.page_checks(body, url)
        self.assertTrue(all(result[x] for x in ("title_tag","description","canonical_exact","open_graph","social_image","social_card","jsonld_parseable")))
        self.assertFalse(result["noindex"])
    def test_wrong_canonical_invalid_json_and_noindex(self):
        result = audit.page_checks('<html><head><link rel="canonical" href="https://other.invalid/"><script type="application/ld+json">bad</script></head></html>', "https://example.invalid/", True)
        self.assertFalse(result["canonical_exact"])
        self.assertFalse(result["jsonld_parseable"])
        self.assertTrue(result["noindex"])
    def test_sitemap_rejects_declarations_and_external_locations(self):
        self.assertFalse(audit.sitemap_checks("<!DOCTYPE x><x/>", "https://example.invalid")["valid"])
        result = audit.sitemap_checks('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://other.invalid/</loc></url></urlset>', "https://example.invalid")
        self.assertFalse(result["same_origin"])
    def test_body_structured_data_and_malformed_blocks(self):
        head = '<html><head><title>Test</title></head><body>'
        schema = '<script type="application/ld+json">{"@type":"WebPage"}</script>'
        self.assertTrue(audit.page_checks(head + schema + '</body></html>', "https://example.invalid/")["jsonld_parseable"])
        self.assertFalse(audit.page_checks(head + schema + '<script type="application/ld+json">bad</script></body></html>', "https://example.invalid/")["jsonld_parseable"])

    def test_inventory_public_only(self):
        self.assertEqual(len(audit.SITES), 8)
        for _, paths in audit.SITES.values():
            self.assertNotIn("/scratchpad", paths)
            self.assertNotIn("/login", paths)

if __name__ == "__main__":
    unittest.main()
