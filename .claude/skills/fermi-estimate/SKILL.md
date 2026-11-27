---
name: fermi-estimate
description: Make fast order-of-magnitude estimates of quantities (energy, flows, costs, emissions, market size) with explicit assumptions and a sanity check. Use when data is missing or before building a detailed model.
---

# Fermi estimate

1. Write the target quantity with its unit.
2. Break it into a product/sum of factors you can estimate (population × use per person, power × hours, mass × factor...).
3. Estimate each factor with a range (low / central / high) and a tag.
4. Compute central value and range. Round to 1–2 significant figures.
5. **Sanity check** against something known (a known plant, national total, per-capita figure). If off by >10×, find the wrong factor.
6. Say which factor dominates the uncertainty and whether the decision depends on it.

Format:
| Factor | Low | Central | High | Unit | Tag |
Result: X (range Y–Z) unit. Sanity check: ...
