from django.test import SimpleTestCase

from detector.services.tree_kernels.dom_to_tree import dom_to_tree
from detector.services.tree_kernels.partial_tree_kernel import compute_partial_tree_kernel
from detector.services.tree_kernels.subset_tree_kernel import compute_subset_tree_kernel
from detector.services.tree_kernels.subtree_kernel import compute_subtree_kernel


class TreeKernelApproximationTests(SimpleTestCase):
    def setUp(self):
        self.tree_a = dom_to_tree("<html><body><main><h1>A</h1><p>B</p></main></body></html>")
        self.tree_b = dom_to_tree("<html><body><main><h1>C</h1><p>D</p></main></body></html>")
        self.tree_c = dom_to_tree("<html><body><nav><ul><li>A</li></ul></nav></body></html>")

    def test_subtree_kernel_returns_normalized_value(self):
        value = compute_subtree_kernel(self.tree_a, self.tree_b)

        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)

    def test_subset_tree_kernel_returns_normalized_value(self):
        value = compute_subset_tree_kernel(self.tree_a, self.tree_b)

        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)

    def test_partial_tree_kernel_returns_normalized_value(self):
        value = compute_partial_tree_kernel(self.tree_a, self.tree_b)

        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)

    def test_similar_trees_score_above_distinct_tree(self):
        similar = compute_subtree_kernel(self.tree_a, self.tree_b)
        distinct = compute_subtree_kernel(self.tree_a, self.tree_c)

        self.assertGreater(similar, distinct)
