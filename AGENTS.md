# Agent Rules

## Required Initial Workflow

Before implementing algorithmic or architectural changes:

1. Inspect the repository.
2. Read the complete paper.
3. Analyze its methodology.
4. Identify the algorithms and kernels used.
5. Document reproducible elements.
6. Define requirements.
7. Design the architecture.
8. Create or update the functional project skeleton.
9. Implement only an initial structural baseline.

## General Rules

- Read the paper before modifying algorithms.
- Preserve the final objective: Tree Kernel-based redundant state detection to reduce unnecessary automated E2E tests.
- Do not implement Tree Kernels in the current phase.
- In the current phase, the only permitted similarity method is the initial structural baseline.
- Do not invent methodological details.
- Do not invent formulas, results, parameters, datasets, thresholds, metrics, or experimental details that do not appear in the paper.
- Clearly label engineering-only decisions as implementation decisions, not as paper methodology.
- Do not call the baseline Tree Kernel.
- Maintain traceability between code, paper concepts, and academic documentation.
- Clearly separate original paper method, project adaptation, provisional baseline, proposed improvement, and future work.
- Separate API code from business logic.
- Execute tests before finalizing.
- Do not add dependencies without justification.
- Do not store secrets.
- Do not add Docker or Docker Compose files before the planned infrastructure phase.
- Report files created and modified.
- Report commands executed.
- Report passed and failed tests.
- Report limitations.
