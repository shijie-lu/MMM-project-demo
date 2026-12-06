# Discovery evidence — historical scan, 2026-12-05/06

This is the evidence used for product decisions, not a live market survey. Target-merchant hypotheses remain unvalidated.

| Reference | Relevance |
| --- | --- |
| [Attribuly MMM](https://attribuly.com/features/mmm/) and [Chinese page](https://attribuly.com/zh-CN/features/mmm/) | Public positioning includes MMM, saturation, carryover and budget optimization; not proof of private implementation |
| [Attribuly pricing](https://attribuly.com/pricing/) | MMM described as early access in the initial scan |
| [PyMC-Marketing](https://github.com/pymc-labs/pymc-marketing) | MMM modeling, adstock, saturation |
| [Budget optimizer API](https://www.pymc-marketing.io/en/stable/api/generated/pymc_marketing.mmm.budget_optimizer.html) | Fitted-model optimization, deferred in this prototype |
| [Meridian EDA](https://developers.google.com/meridian/docs/pre-modeling/perform-eda) | Data quality and pre-modeling review |
| [Meridian calibration](https://developers.google.com/meridian/docs/advanced-modeling/roi-priors-and-calibration) | Experimental calibration and limitations |

Merchant hypotheses: data coverage, interpretability and safe budget decisions matter. The prototype prioritizes readiness, real fitted estimates and conservative comparison over an optimizer. Technical feasibility has since been demonstrated on the pinned Mac stack and synthetic data ([technical reference](docs/technical-reference.md), [status](STATUS.md)); no actual merchant interviews, internal product access, real-data predictive or causal validation. [Strategy](PRODUCT-STRATEGY.md) contains future hypotheses, not commitments.

[Original discovery notes](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/RESEARCH.md).
