# EvalX: Standardized AI Evaluation Framework

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

**EvalX** is a research-quality, extensible framework designed for the rigorous evaluation of Large Language Models (LLMs) and ML systems. It abstracts away the complexity of running standardized benchmarks while providing deep insights into model performance, robustness, bias, and safety.

## 🚀 Why EvalX?

Existing evaluation tools are often:
*   **Wrappers:** Just thin layers over other APIs.
*   **Opaque:** Hard to reproduce specific numbers or understand the metric calculation.
*   **Rigid:** Difficult to extend with custom metrics or proprietary datasets.

**EvalX is different.** It is designed from the ground up for:
*   **Reproducibility:** Every run captures full config, seeds, and environment state.
*   **Extensibility:** Plugin-first architecture for models, datasets, and evaluators.
*   **Auditability:** Clear, deterministic metric implementations.

## ✨ Core Features

*   **Unified Pipeline:** Seamlessly load models, apply datasets, and run evaluations.
*   **Multi-Dimensional Evaluation:**
    *   **Accuracy:** Task success rates.
    *   **Robustness:** Adversarial testing and perturbation analysis.
    *   **Bias & Fairness:** Demographic and semantic probes.
    *   **Safety:** Toxicity and hallucination checks.
    *   **Efficiency:** Latency and token usage profiling.
*   **Rich Reporting:** Generate beautiful HTML reports and machine-readable JSON outputs.

## 📦 Installation

```bash
pip install evalx
```

## ⚡ Quick Start

```python
from evalx import Pipeline, Evaluator, Model

# 1. Load a model (can be local or API-based)
model = Model.from_config("gpt-4-turbo")

# 2. Define the evaluation pipeline
pipeline = Pipeline(
    model=model,
    tasks=["reading_comprehension", "logic_puzzles"],
    evaluators=[
        Evaluator("accuracy"),
        Evaluator("robustness", perturbation="typos")
    ]
)

# 3. Run and report
results = pipeline.run()
results.save_report("output/final_report.html")
```

## 📚 Documentation

Full documentation is available in the `docs/` directory.

## 🤝 Contributing

We welcome contributions! Please see `CONTRIBUTING.md` for details.

## 📜 License

This project is licensed under the MIT License - see the `LICENSE` file for details.
