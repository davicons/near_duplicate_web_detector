from django.test import SimpleTestCase, override_settings

from services.dom.normalizer import DomNormalizer
from services.similarity.combined_kernel import CombinedTreeKernel
from services.similarity.tree_kernels import PartialTreeKernel, SubsetTreeKernel, SubtreeKernel


class SubtreeKernelTests(SimpleTestCase):
    def setUp(self):
        self.normalizer = DomNormalizer()
        self.kernel = SubtreeKernel(lambda_=0.4)

    def test_identical_trees_gives_similarity_gt_zero(self):
        html = "<html><body><main><h1>A</h1><p>B</p></main></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compute(dom, dom)
        self.assertGreater(result.similarity, 0)

    def test_different_trees_give_lower_similarity(self):
        html_a = "<html><body><main><h1>A</h1><p>B</p></main></body></html>"
        html_b = "<html><body><nav><ul><li>A</li></ul></nav></body></html>"
        dom_a = self.normalizer.normalize(html_a)
        dom_b = self.normalizer.normalize(html_b)
        result_aa = self.kernel.compute(dom_a, dom_a)
        result_ab = self.kernel.compute(dom_a, dom_b)
        self.assertGreater(result_aa.similarity, result_ab.similarity)

    def test_kernel_metrics_are_present(self):
        html = "<html><body><h1>A</h1></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compute(dom, dom)
        self.assertEqual(result.metrics["kernel"], "STK")
        self.assertIn("lambda", result.metrics)
        self.assertIn("total_kernel_value", result.metrics)
        self.assertIn("positive_pairs", result.metrics)

    def test_totally_unrelated_trees_return_low_value(self):
        html_a = "<html><body><h1>A</h1></body></html>"
        html_b = "<html><body><footer>X</footer></body></html>"
        dom_a = self.normalizer.normalize(html_a)
        dom_b = self.normalizer.normalize(html_b)
        result = self.kernel.compute(dom_a, dom_b)
        self.assertGreaterEqual(result.similarity, 0)


class SubsetTreeKernelTests(SimpleTestCase):
    def setUp(self):
        self.normalizer = DomNormalizer()
        self.kernel = SubsetTreeKernel(lambda_=0.4)

    def test_identical_trees_gives_similarity_gt_zero(self):
        html = "<html><body><div><span>A</span><span>B</span></div></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compute(dom, dom)
        self.assertGreater(result.similarity, 0)

    def test_different_trees_give_lower_similarity(self):
        html_a = "<html><body><div><span>A</span><span>B</span></div></body></html>"
        html_b = "<html><body><table><tr><td>C</td></tr></table></body></html>"
        dom_a = self.normalizer.normalize(html_a)
        dom_b = self.normalizer.normalize(html_b)
        result_aa = self.kernel.compute(dom_a, dom_a)
        result_ab = self.kernel.compute(dom_a, dom_b)
        self.assertGreater(result_aa.similarity, result_ab.similarity)

    def test_sstk_metrics_are_present(self):
        html = "<html><body><h1>A</h1></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compute(dom, dom)
        self.assertEqual(result.metrics["kernel"], "SSTK")


class PartialTreeKernelTests(SimpleTestCase):
    def setUp(self):
        self.normalizer = DomNormalizer()
        self.kernel = PartialTreeKernel(lambda_=0.4, mu=0.4)

    def test_identical_trees_gives_similarity_gt_zero(self):
        html = "<html><body><main><h1>A</h1></main></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compute(dom, dom)
        self.assertGreater(result.similarity, 0)

    def test_different_trees_give_lower_similarity(self):
        html_a = "<html><body><main><h1>A</h1><p>B</p></main></body></html>"
        html_b = "<html><body><nav><ul><li>A</li></ul></nav></body></html>"
        dom_a = self.normalizer.normalize(html_a)
        dom_b = self.normalizer.normalize(html_b)
        result_aa = self.kernel.compute(dom_a, dom_a)
        result_ab = self.kernel.compute(dom_a, dom_b)
        self.assertGreater(result_aa.similarity, result_ab.similarity)

    def test_ptk_metrics_are_present(self):
        html = "<html><body><h1>A</h1></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compute(dom, dom)
        self.assertEqual(result.metrics["kernel"], "PTK")
        self.assertIn("mu", result.metrics)

    def test_ptk_tolerates_child_count_differences(self):
        html_a = "<html><body><div><p>A</p><p>B</p><p>C</p></div></body></html>"
        html_b = "<html><body><div><p>A</p><p>B</p></div></body></html>"
        dom_a = self.normalizer.normalize(html_a)
        dom_b = self.normalizer.normalize(html_b)
        result = self.kernel.compute(dom_a, dom_b)
        self.assertGreater(result.similarity, 0)

    def test_ptk_with_different_lambda_values(self):
        html = "<html><body><h1>A</h1></body></html>"
        dom = self.normalizer.normalize(html)
        kernel_high = PartialTreeKernel(lambda_=0.8, mu=0.4)
        kernel_low = PartialTreeKernel(lambda_=0.1, mu=0.4)
        result_high = kernel_high.compute(dom, dom)
        result_low = kernel_low.compute(dom, dom)
        self.assertGreater(result_high.similarity, result_low.similarity)


class CombinedTreeKernelTests(SimpleTestCase):
    def setUp(self):
        self.normalizer = DomNormalizer()
        self.kernel = CombinedTreeKernel()

    def test_identical_trees_give_normalized_similarity_one(self):
        html = "<html><body><main><h1>A</h1><p>B</p></main></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compare(dom, dom)
        self.assertEqual(result.similarity, 1.0)

    def test_different_trees_give_similarity_below_one(self):
        html_a = "<html><body><main><h1>A</h1><p>B</p></main></body></html>"
        html_b = "<html><body><nav><ul><li>A</li></ul></nav></body></html>"
        dom_a = self.normalizer.normalize(html_a)
        dom_b = self.normalizer.normalize(html_b)
        result = self.kernel.compare(dom_a, dom_b)
        self.assertLess(result.similarity, 1.0)
        self.assertGreaterEqual(result.similarity, 0.0)

    def test_combined_metrics_are_present(self):
        html = "<html><body><h1>A</h1></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compare(dom, dom)
        self.assertEqual(result.metrics["kernel"], "CombinedTK")
        self.assertIn("normalized_kernel_values", result.metrics)
        self.assertIn("weights", result.metrics)
        self.assertIn("raw_kernel_values", result.metrics)
        self.assertEqual(result.metrics["normalization"], "cosine")

    def test_custom_weights_are_respected(self):
        html_a = "<html><body><main><h1>A</h1><p>B</p></main></body></html>"
        html_b = "<html><body><nav><ul><li>A</li></ul></nav></body></html>"
        dom_a = self.normalizer.normalize(html_a)
        dom_b = self.normalizer.normalize(html_b)
        kernel_a = CombinedTreeKernel(weights={"stk": 1.0, "sstk": 0.0, "ptk": 0.0})
        kernel_b = CombinedTreeKernel(weights={"stk": 0.0, "sstk": 0.0, "ptk": 1.0})
        result_a = kernel_a.compare(dom_a, dom_b)
        result_b = kernel_b.compare(dom_a, dom_b)
        stk_score = result_a.metrics["normalized_kernel_values"]["stk"]
        ptk_score = result_b.metrics["normalized_kernel_values"]["ptk"]
        self.assertAlmostEqual(result_a.similarity, stk_score, places=5)
        self.assertAlmostEqual(result_b.similarity, ptk_score, places=5)

    def test_normalized_stk_gives_one_for_identical(self):
        html = "<html><body><h1>A</h1></body></html>"
        dom = self.normalizer.normalize(html)
        result = self.kernel.compare(dom, dom)
        self.assertEqual(result.metrics["normalized_kernel_values"]["stk"], 1.0)
        self.assertEqual(result.metrics["normalized_kernel_values"]["sstk"], 1.0)
        self.assertEqual(result.metrics["normalized_kernel_values"]["ptk"], 1.0)

    def test_api_classification_with_combined_kernel(self):
        html_clone_a = "<html><body><main><h1>Title</h1><button>Go</button></main></body></html>"
        html_clone_b = "<html><body><main><h1>Title</h1><button>Go</button></main></body></html>"
        dom_a = self.normalizer.normalize(html_clone_a)
        dom_b = self.normalizer.normalize(html_clone_b)
        result = self.kernel.compare(dom_a, dom_b)
        self.assertEqual(result.similarity, 1.0)


class TreeKernelConfigTests(SimpleTestCase):
    def test_different_lambda_affects_stk_result(self):
        normalizer = DomNormalizer()
        html = "<html><body><div><p>A</p></div></body></html>"
        dom = normalizer.normalize(html)
        kernel_high = SubtreeKernel(lambda_=0.9)
        kernel_low = SubtreeKernel(lambda_=0.1)
        high_result = kernel_high.compute(dom, dom)
        low_result = kernel_low.compute(dom, dom)
        self.assertGreater(high_result.similarity, low_result.similarity)

    def test_tree_kernel_name_is_correct(self):
        self.assertEqual(SubtreeKernel(lambda_=0.4).name, "tree_kernel_stk_v1")
        self.assertEqual(SubsetTreeKernel(lambda_=0.4).name, "tree_kernel_sstk_v1")
        self.assertEqual(PartialTreeKernel(lambda_=0.4, mu=0.4).name, "tree_kernel_ptk_v1")
        self.assertEqual(CombinedTreeKernel().name, "tree_kernel_combined_v1")
