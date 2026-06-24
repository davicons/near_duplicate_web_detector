from detector.services.dom_representations import REPRESENTATION_NAMES, build_dom_representations
from detector.services.tree_kernels.dom_to_tree import dom_to_tree
from detector.services.tree_kernels.partial_tree_kernel import compute_partial_tree_kernel
from detector.services.tree_kernels.subset_tree_kernel import compute_subset_tree_kernel
from detector.services.tree_kernels.subtree_kernel import compute_subtree_kernel


VECTOR_VERSION = "tree_kernel_vector:v2"
KERNELS = (
    ("subtree_kernel", compute_subtree_kernel),
    ("subset_tree_kernel", compute_subset_tree_kernel),
    ("partial_tree_kernel", compute_partial_tree_kernel),
)


def compute_tree_kernel_vector(html_a: str, html_b: str) -> dict:
    representations_a = build_dom_representations(html_a)
    representations_b = build_dom_representations(html_b)
    similarity_vector: dict[str, float] = {}

    for representation_name in REPRESENTATION_NAMES:
        tree_a = dom_to_tree(representations_a[representation_name])
        tree_b = dom_to_tree(representations_b[representation_name])
        for kernel_name, kernel_fn in KERNELS:
            key = f"{representation_name}_{kernel_name}"
            similarity_vector[key] = kernel_fn(tree_a, tree_b)

    return {
        "version": VECTOR_VERSION,
        "similarity_vector": similarity_vector,
    }
