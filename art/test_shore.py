import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw

import shore
from shoreline import TIDE, check, render, silhouette


class ShoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = self.folder / "source.png"
        image = Image.new("RGBA", (1100, 700))
        draw = ImageDraw.Draw(image)
        draw.polygon([(55, 520), (550, 60), (1045, 520), (1045, 559), (55, 559)], fill="#575747")
        draw.rectangle((530, 180, 545, 280), fill="#b02417")
        draw.point((555, 660), fill="black")
        image.save(self.source)

    def test_auto_fit_reflection_and_compact_registration(self):
        self.assertEqual(render(self.source, self.folder), 560)
        master, small = self.folder / "master.webp", self.folder / "compact.webp"
        with Image.open(master) as large, Image.open(small) as compact:
            for im, scale in [(large, 1), (compact, .75)]:
                self.assertGreater(im.getpixel((im.width // 2, int(scale*(TIDE-8))))[3], 240)
                self.assertEqual(im.getpixel((0, 0))[3], 0)
            self.assertGreater(large.getpixel((720, TIDE+15))[3], 50)
            self.assertEqual(large.getpixel((720, 1439))[3], 0)
        with self.assertRaises(ValueError):
            check(master, master)
        with Image.open(small) as image:
            different = image.copy()
        ImageDraw.Draw(different).rectangle((130, 100, 950, 300), fill="black")
        different.save(small)
        with self.assertRaisesRegex(ValueError, "does not match"):
            check(master, small)

    def test_invalid_cutouts_and_waterlines(self):
        for color in ["white", (0, 0, 0, 0)]:
            with self.assertRaisesRegex(ValueError, "transparency"):
                silhouette(Image.new("RGBA", (1000, 500), color))
        with Image.open(self.source) as image:
            with self.assertRaisesRegex(ValueError, "line"):
                silhouette(image, 680)
            self.assertEqual(silhouette(image, 540)[1], 540)

    def test_brief_from_catalogue_and_no_overwrite(self):
        project = {"title": "Lunar", "category": "Space", "summary": "Optical telescope"}
        shore.brief(self.folder, "lunar", None, project)
        self.assertIn(project["summary"], (self.folder / "prompt.txt").read_text())
        self.assertTrue((self.folder / "reference.png").exists())
        for name in ["../x", "a/b", "-flag"]:
            with self.assertRaises(argparse.ArgumentTypeError):
                shore.slug(name)
        master, small = self.folder / "occupied.webp", self.folder / "new.webp"
        master.write_bytes(b"already here")
        (self.folder / "compact.webp").write_bytes(b"new print")
        with self.assertRaises(FileExistsError):
            shore.install(self.folder, master, small)
        self.assertEqual(master.read_bytes(), b"already here")
        self.assertFalse(small.exists())

    def test_offline_assignment_only_changes_the_target_project(self):
        root = self.folder
        (root / "content").mkdir()
        (root / "scripts").mkdir()
        cli = Path(shore.__file__).resolve().parents[1] / "scripts/projects.mjs"
        (root / "scripts/projects.mjs").write_bytes(cli.read_bytes())
        catalogue = root / "content/projects.json"
        field = dict(title="Lunar", category="Space", url="https://example.org", summary="Telescope")
        data = [dict(field, id="lunar"), dict(field, id="other")]
        catalogue.write_text(json.dumps(data))
        with patch.multiple(shore, ROOT=root, INK=root / "public/ink", PRINTS=root / "src/world/prints"):
            args = ["art", "generate", "lunar", "--source", str(self.source), "--assign"]
            with patch("sys.argv", args):
                shore.main()
        self.assertEqual(json.loads(catalogue.read_text()), [dict(data[0], shore="lunar"), data[1]])
