# SPDX-License-Identifier: Apache-2.0
"""Spanish interface translation (ui/i18n/es.json, SUPPORTED, language switch).

Run:  python -m unittest tests.test_i18n_es -v
"""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import i18n  # noqa: E402

EN = os.path.join(ROOT, "ui", "i18n", "en.json")
ES = os.path.join(ROOT, "ui", "i18n", "es.json")
INDEX = os.path.join(ROOT, "ui", "index.html")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class SpanishTableTests(unittest.TestCase):
    def test_spanish_is_supported(self):
        self.assertIn("es", i18n.SUPPORTED)
        self.assertIn("es", i18n.SETTINGS)

    def test_spanish_table_has_every_english_key(self):
        self.assertEqual(set(load(EN)), set(load(ES)))

    def test_every_language_table_has_the_same_keys(self):
        en_keys = set(load(EN))
        for lang in i18n.SUPPORTED:
            with self.subTest(lang=lang):
                path = os.path.join(ROOT, "ui", "i18n", f"{lang}.json")
                self.assertEqual(set(load(path)), en_keys)

    def test_resolve_lang_knows_spanish(self):
        self.assertEqual(i18n.resolve_lang("es", "fr_FR.UTF-8"), "es")
        self.assertEqual(i18n.resolve_lang("auto", "es_ES.UTF-8"), "es")
        self.assertEqual(i18n.resolve_lang("auto", "es_AR.UTF-8"), "es")

    def test_loading_spanish_returns_spanish_not_english_fallback(self):
        i18n.clear_cache()
        en = load(EN)
        es = i18n.load_strings("es")
        self.assertEqual(i18n.tr("calib.cancel", "es"), "Cancelar")
        self.assertEqual(i18n.tr("settings.language", "es"), "Idioma")
        self.assertEqual(i18n.tr("lang.auto", "es"), "Automática")
        self.assertNotEqual(i18n.tr("settings.language", "es"), en["settings.language"])
        self.assertEqual(set(es), set(en))
        # Every key is present in es.json and most values are actually translated.
        table = load(ES)
        translated = sum(1 for k, v in table.items() if v != en[k])
        self.assertGreater(translated, len(en) // 2)

    def test_spanish_preserves_placeholders_and_markup(self):
        en = load(EN)
        es = load(ES)
        placeholder = re.compile(r"\{[^{}]+\}")
        tag = re.compile(r"</?[a-zA-Z][^>]*>")
        for key in en:
            with self.subTest(key=key):
                self.assertEqual(sorted(placeholder.findall(es[key])), sorted(placeholder.findall(en[key])))
                self.assertEqual(sorted(tag.findall(es[key])), sorted(tag.findall(en[key])))

    def test_language_switch_has_spanish_button(self):
        with open(INDEX, encoding="utf-8") as f:
            html = f.read()
        blocks = html.split('data-key="ui_lang"')[1:]
        self.assertTrue(blocks, "no ui_lang language switch found")
        for block in blocks:
            seg = block.split("</div>", 1)[0]
            m = re.search(r'<button[^>]*data-v="es"[^>]*>(.*?)</button>', seg, re.S)
            with self.subTest(block=seg[:80]):
                self.assertIsNotNone(m, "language switch has no es button")
                self.assertEqual(m.group(1).strip(), "Español")
        self.assertEqual(load(ES)["lang.es"], "Español")

    def test_existing_languages_are_unchanged(self):
        self.assertEqual(i18n.tr("calib.cancel", "en"), "Cancel")
        self.assertEqual(i18n.tr("calib.cancel", "fr"), "Annuler")
        self.assertEqual(i18n.tr("calib.cancel", "de"), "Abbrechen")
        self.assertEqual(i18n.tr("settings.language", "fr"), "Langue")
        self.assertEqual(i18n.tr("settings.language", "de"), "Sprache")

    def test_server_payload_for_spanish(self):
        payload = i18n.i18n_payload({"ui_lang": "es"}, None)
        self.assertEqual((payload["lang"], payload["setting"]), ("es", "es"))
        self.assertEqual(payload["strings"]["calib.cancel"], "Cancelar")


if __name__ == "__main__":
    unittest.main()
