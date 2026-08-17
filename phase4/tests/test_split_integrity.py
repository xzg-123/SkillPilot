"""ID-only Phase 4 split verification; no benchmark record fields are read."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SALT = "skillpilot-phase4-architecture-v2::unused-v1::"
EXPECTED = (
    "d9eb08b1b64547c5c5bf0302fa2a536af20128f6593fad80c4a4da2deaf19117",
    "9d7b0a4ca5565133092dedac5ae2fabc10224dc25b72b4b35c011c5211d32ada",
    "3353fc061c31253cbef64248286b77963bf9e870a70787f241fe87770649dbdc",
)


def ids(path: Path) -> list[str]:
    return [str(record["instance_id"]) for record in json.loads(path.read_text(encoding="utf-8"))]


def digest(values: list[str]) -> str:
    return hashlib.sha256(("\n".join(values) + "\n").encode("utf-8")).hexdigest()


class Phase4SplitIntegrityTests(unittest.TestCase):
    def test_phase4_derivation_and_all_base_split_disjointness(self) -> None:
        development = ids(ROOT / "phase1a/development-ids.json")
        heldout = ids(ROOT / "phase1a/heldout-validation-ids.json")
        reserve = ids(ROOT / "phase1a/reserve-ids.json")
        unused = ids(ROOT / "phase1a/unused-ids.json")
        self.assertEqual([len(x) for x in (development, heldout, reserve, unused)], [80, 80, 40, 547])
        self.assertEqual(len(set(development) | set(heldout) | set(reserve) | set(unused)), 747)
        self.assertFalse(set(development) & set(heldout) or set(development) & set(reserve) or set(heldout) & set(reserve))

        ordered = sorted(unused, key=lambda item: (hashlib.sha256((SALT + item).encode("utf-8")).hexdigest(), item))
        design, architecture_dev, sealed = ordered[:40], ordered[40:120], ordered[120:]
        self.assertEqual([len(design), len(architecture_dev), len(sealed)], [40, 80, 427])
        self.assertEqual((digest(design), digest(architecture_dev), digest(sealed)), EXPECTED)
        self.assertFalse(set(design) & set(architecture_dev) or set(design) & set(sealed) or set(architecture_dev) & set(sealed))
        self.assertEqual(set(design) | set(architecture_dev) | set(sealed), set(unused))
        for partition in (design, architecture_dev, sealed):
            self.assertFalse(set(partition) & (set(development) | set(heldout) | set(reserve)))


if __name__ == "__main__":
    unittest.main()
