from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/pages_external_artifacts.json"
SOURCE_COMMIT = "a36253e1c544075ba0a9cdb74f0c5440748bfcff"
ADDITIONAL_SOURCE_COMMIT = "846ef64803ce7adb60f486179cd7608b810771c9"
DECEMBER_9_SOURCE_COMMIT = "062578cc02f995e9fcda17ae9fc65ce46fd61ce9"
DECEMBER_10_SOURCE_COMMIT = "cb4bfd3e43ddc1493be1653ec552c6a5afc10c43"
DECEMBER_11_SOURCE_COMMIT = "0d58799e4bc252404ca083bbff527c4699a9cdeb"
DECEMBER_15_SOURCE_COMMIT = "7a51a853f17a0aeae8a84c06a7a8ee4e3d183d07"
DECEMBER_15_NOON_SOURCE_COMMIT = "17ac717172edd00a0843d52277bd0cc4b42847ff"
DECEMBER_15_AFTERNOON_SOURCE_COMMIT = "c0aee46cd30ca0316c903e996ead89b435c75301"
DECEMBER_17_SOURCE_COMMIT = "f0a303de47d68b54578e620ba43e6943e477ab4d"
DECEMBER_18_SOURCE_COMMIT = "bb651751efd05dc8879c03469582c4ff662b8a2f"
DECEMBER_20_SOURCE_COMMIT = "b997a04862075cb1f8dc8cf08ac9ff2b11e564a6"
DECEMBER_20_NOON_SOURCE_COMMIT = "3b24e6a016343e429bd5bc0074fa67beb8182682"
DECEMBER_22_SOURCE_COMMIT = "daaf3bf1404bb0a4de9ef9bbaa00fd9e6e62577b"
DECEMBER_22_NOON_SOURCE_COMMIT = "0d64285ec3770827129dcf25f8b5a481fe45167b"
DECEMBER_23_SOURCE_COMMIT = "5c02bfa3287f66b5c81aab48e99ada4a220d1d1c"
DECEMBER_24_SOURCE_COMMIT = "d8b0f5f5ddf6926ecd2a07fb1d5cc54438844d48"
DECEMBER_25_SOURCE_COMMIT = "109558a4e3c9681b224c2f1d3c36df7de90642c5"
SOURCE_COMMITS = {
    SOURCE_COMMIT,
    ADDITIONAL_SOURCE_COMMIT,
    DECEMBER_9_SOURCE_COMMIT,
    DECEMBER_10_SOURCE_COMMIT,
    DECEMBER_11_SOURCE_COMMIT,
    DECEMBER_15_SOURCE_COMMIT,
    DECEMBER_15_NOON_SOURCE_COMMIT,
    DECEMBER_15_AFTERNOON_SOURCE_COMMIT,
    DECEMBER_17_SOURCE_COMMIT,
    DECEMBER_18_SOURCE_COMMIT,
    DECEMBER_20_SOURCE_COMMIT,
    DECEMBER_20_NOON_SOURCE_COMMIT,
    DECEMBER_22_SOURCE_COMMIT,
    DECEMBER_22_NOON_SOURCE_COMMIT,
    DECEMBER_23_SOURCE_COMMIT,
    DECEMBER_24_SOURCE_COMMIT,
    DECEMBER_25_SOURCE_COMMIT,
}


class PagesExternalArtifactsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.items = cls.payload["artifacts"]

    def test_inventory_is_exact_and_unique(self) -> None:
        self.assertEqual(self.payload["source_commit"], SOURCE_COMMIT)
        self.assertEqual(set(self.payload["source_commits"]), SOURCE_COMMITS)
        self.assertEqual(self.payload["excluded_from_pages_count"], 656)
        paths = [item["path"] for item in self.items]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertEqual(
            self.payload["excluded_from_pages_bytes"],
            sum(item["size_bytes"] for item in self.items),
        )

    def test_only_old_root_aggregates_are_external(self) -> None:
        retained = {
            "artifacts/THE_RECORD_JULY_18_UPDATE_PACK_2026-07-18.zip",
            "artifacts/THE_RECORD_NATIONAL_UPDATE_PACK_2026-07-18.zip",
            "artifacts/THE_RECORD_IN6_UPDATE_PACK_2026-07-18.zip",
        }
        for item in self.items:
            path = item["path"]
            self.assertTrue(path.startswith("artifacts/"))
            self.assertEqual(len(Path(path).parts), 2)
            self.assertIn(Path(path).suffix.lower(), {".zip", ".pdf"})
            dates = re.findall(r"2026-\d{2}-\d{2}", Path(path).name)
            self.assertTrue(dates)
            self.assertLess(dates[-1], "2026-12-26")
            self.assertNotIn(path, retained)
            self.assertIn(item["source_commit"], SOURCE_COMMITS)
            self.assertTrue(
                item["url"].startswith(
                    "https://raw.githubusercontent.com/PauseBeforeHarmProtocol/the-record/"
                    f"{item['source_commit']}/"
                )
            )

    def test_pages_config_and_catalog_cover_every_item(self) -> None:
        config = (ROOT / "_config.yml").read_text(encoding="utf-8")
        catalog = (ROOT / "downloads/history/index.html").read_text(encoding="utf-8")
        for item in self.items:
            self.assertIn(json.dumps(item["path"]), config)
            self.assertIn(item["url"], catalog)
            self.assertIn(item["sha256"], catalog)

    def test_december_24_aggregate_versions_keep_exact_public_links(self) -> None:
        by_path = {item["path"]: item for item in self.items}
        for version in ("10.303.0", "10.304.0"):
            for scope in ("CURRENT", "NATIONAL"):
                path = f"artifacts/THE_RECORD_{scope}_UPDATE_PACK_2026-12-24_v{version}.zip"
                self.assertEqual(by_path[path]["source_commit"], DECEMBER_24_SOURCE_COMMIT)

    def test_december_25_aggregate_versions_keep_exact_public_links(self) -> None:
        by_path = {item["path"]: item for item in self.items}
        for version in ("10.305.0", "10.306.0"):
            for scope in ("CURRENT", "NATIONAL"):
                path = f"artifacts/THE_RECORD_{scope}_UPDATE_PACK_2026-12-25_v{version}.zip"
                self.assertEqual(by_path[path]["source_commit"], DECEMBER_25_SOURCE_COMMIT)

    def test_legacy_url_recovery_is_installed(self) -> None:
        page = (ROOT / "404.html").read_text(encoding="utf-8")
        script = (ROOT / "assets/historical-download-redirect.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("assets/historical-download-redirect.js", page)
        self.assertIn("pages_external_artifacts.json", script)
        self.assertIn("window.location.replace(match.url)", script)


if __name__ == "__main__":
    unittest.main()
