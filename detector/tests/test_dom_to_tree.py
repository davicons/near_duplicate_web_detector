from django.test import SimpleTestCase

from detector.services.tree_kernels.dom_to_tree import dom_to_tree


class DomToTreeTests(SimpleTestCase):
    def test_converts_html_tags_to_tree_nodes(self):
        tree = dom_to_tree("<html><body><section><h1>A</h1><p>B</p></section></body></html>")

        self.assertEqual(tree.label, "html")
        body = tree.children[0]
        section = body.children[0]
        self.assertEqual(body.label, "body")
        self.assertEqual(section.label, "section")
        self.assertEqual([child.label for child in section.children], ["h1", "p"])

    def test_handles_malformed_html(self):
        tree = dom_to_tree("<html><body><section><h1>A<p>B")

        self.assertEqual(tree.label, "html")
        self.assertTrue(tree.children)
