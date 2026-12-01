# The Relation Between Ashworth Scores and Neuromechanical Measurements of Spasticity Following Stroke

- **Authors:** Laila Alibiglou, William Z. Rymer, Richard L. Harvey, Mehdi M. Mirbagheri
- **Year:** 2008
- **Journal:** *Journal of NeuroEngineering and Rehabilitation* (2008; 5:18) *(Companion angle-dependence paper: Mirbagheri et al., 2008, J Neuroeng Rehabil 5:6)*
- **Category:** Pathological Stiffness, Contractures & Spasticity (Elderly & Care Settings)

## Study Overview
Applied abrupt joint stretches and pseudorandom binary sequence (PRBS) perturbations to the elbow and ankle of stroke survivors and healthy controls, using system identification to decompose dynamic joint stiffness into **intrinsic (passive/viscoelastic) stiffness ($K$)** and **reflex-mediated stiffness ($G_R$)**.

## Key Quantitative Findings
- **Healthy Elbow Intrinsic Stiffness ($K$):** Typically **2 to 25 Nm/rad** (~0.035 to 0.44 Nm/deg), depending on joint angle and proximity to full extension.
- **Post-Stroke / Contractured Elbow Stiffness:** Intrinsic + reflex stiffness escalates sharply toward full extension, reaching **40 to 80+ Nm/rad** (~0.70 to 1.40+ Nm/deg).
- **Normal Shoulder Reference Range:** Typically **10 to 35 Nm/rad** (~0.17 to 0.61 Nm/deg) under physiological conditions.
- **Clinical Scale Gap:** Objective neuromechanical $K$ and $G_R$ parameters did **not** correlate strongly with ordinal Modified Ashworth Scale (MAS) scores, underscoring the need for quantitative torque–angle–velocity targets in robotic simulators.

## Pattern Candidate for `joint_v1` / CaTARo-C
- **Decoupled Position ($K_\theta$) + Velocity ($K_\omega$) Control:** Directly validates `CaTARo-C`'s two-term resistance law ($\tau = -K_\theta(\theta - \theta_0) - K_\omega \omega$):
  - **Contracture:** High **position-dependent** $K$ (40–80 Nm/rad equivalent) with hard angular limit.
  - **Spasticity:** High **velocity-dependent** $G_R$ (spikes when a caregiver moves the limb too fast, relaxes when moved slowly).

