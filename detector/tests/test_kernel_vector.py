from django.test import SimpleTestCase

from detector.services.tree_kernels.kernel_vector import VECTOR_VERSION, compute_tree_kernel_vector


class KernelVectorTests(SimpleTestCase):
    def test_compute_tree_kernel_vector_returns_nine_components(self):
        result = compute_tree_kernel_vector(
            "<html><body><main><h1>A</h1><script>x()</script></main></body></html>",
            "<html><body><main><h1>B</h1><script>y()</script></main></body></html>",
        )

        self.assertEqual(result["version"], VECTOR_VERSION)
        self.assertEqual(len(result["similarity_vector"]), 9)
        self.assertEqual(
            set(result["similarity_vector"]),
            {
                "as_is_subtree_kernel",
                "as_is_subset_tree_kernel",
                "as_is_partial_tree_kernel",
                "only_body_subtree_kernel",
                "only_body_subset_tree_kernel",
                "only_body_partial_tree_kernel",
                "only_body_no_scripts_subtree_kernel",
                "only_body_no_scripts_subset_tree_kernel",
                "only_body_no_scripts_partial_tree_kernel",
            },
        )
        for value in result["similarity_vector"].values():
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, 1.0)
        self.assertEqual(result["implementation_limits"]["max_tree_nodes"], 400)

    def test_only_body_no_scripts_representation_removes_scripts(self):
        result = compute_tree_kernel_vector(
            "<html><body><main><h1>A</h1><script>x()</script></main></body></html>",
            "<html><body><main><h1>A</h1><script>different()</script></main></body></html>",
        )

        self.assertEqual(result["similarity_vector"]["only_body_no_scripts_subtree_kernel"], 1.0)
