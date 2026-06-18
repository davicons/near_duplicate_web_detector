from django.test import SimpleTestCase

from services.dom.normalizer import DomNormalizer


class DomNormalizerTests(SimpleTestCase):
    def test_normalization_is_reproducible(self):
        html = """
        <HTML><Body id="volatile"><STYLE>.x{}</STYLE><!-- comment -->
        <DIV data-testid="a" class="hero" title="Title"> Hello    world </DIV>
        <SCRIPT>alert(1)</SCRIPT></Body></HTML>
        """

        normalizer = DomNormalizer()
        first = normalizer.normalize(html)
        second = normalizer.normalize(html)

        self.assertEqual(first, second)
        self.assertNotIn("script", first)
        self.assertNotIn("style", first)
        self.assertNotIn("comment", first)
        self.assertNotIn("data-testid", first)
        self.assertIn("<body>", first)
        self.assertIn('title="Title"', first)
        self.assertIn("Hello world", first)
