# Discovery notes — initial evidence scan (2026-12-05)

## Hypotheses (not user-validated)
Target merchant likely struggles with collecting longitudinal spend/revenue/control data, understanding model reliability, and translating estimates into cautious budget decisions. Focus MVP on data readiness and actionable what-if comparisons.

## Relevant market / framework references
- Attribuly MMM product page: https://attribuly.com/features/mmm/ — publicly describes incrementality-oriented MMM; thus company has a marketed MMM offering despite interview greenfield framing.
- Attribuly pricing page: https://attribuly.com/pricing/ — lists MMM as early access.
- PyMC-Marketing repository: https://github.com/pymc-labs/pymc-marketing — modeling, adstock, saturation and budget optimization.
- PyMC-Marketing budget optimizer API: https://www.pymc-marketing.io/en/stable/api/generated/pymc_marketing.mmm.budget_optimizer.html — model-based budget optimization requires fitted model, horizon and conditions.
- Google Meridian EDA: https://developers.google.com/meridian/docs/pre-modeling/perform-eda — stresses input data quality and pre-modeling review.
- Google Meridian calibration: https://developers.google.com/meridian/docs/advanced-modeling/roi-priors-and-calibration — experiment-based prior calibration and its limitations.

## What this does not establish
No merchant interview data, internal Attribuly usage or code access; no current verified PyMC library version/environment compatibility; no statistical guarantees on synthetic-demo recovery. Separate documented facts from MVP assumptions.

## Immediate product recommendation
Lead with real fitted model + explainable channel contributions + conservative scenario comparison. Avoid unvalidated "optimal allocation" claims.
