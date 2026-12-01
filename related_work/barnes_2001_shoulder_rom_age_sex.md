# The Effects of Age, Sex, and Shoulder Dominance on Range of Motion of the Shoulder

- **Authors:** C. J. Barnes, S. J. Van Steyn, R. A. Fischer
- **Year:** 2001
- **Journal:** *Journal of Shoulder and Elbow Surgery* (2001; 10(3):242–246)
- **Category:** Normative Age-Related Shoulder & Upper-Limb ROM Decline

## Study Overview
Cross-sectional goniometric evaluation of **active and passive** shoulder ROM across ages **4 to 70 years**, examining the effects of age, sex, and arm dominance on forward elevation, abduction, extension, external rotation, and internal rotation.

## Key Quantitative Findings
- **Progressive Multi-Plane Decline:** Forward elevation, abduction, **extension**, and external rotation all decreased steadily with advancing age.
- **Internal Rotation Exception:** Internal rotation remained preserved (or slightly increased) with age, contrasting with the losses in elevation and external rotation.
- **Sex & Dominance Effects:** Females exhibited greater overall shoulder ROM than males across age cohorts; dominance effects were small.

## Pattern Candidate for `joint_v1` / CaTARo-C
- **Extension (`θ1 < 0°`) vs. Flexion (`θ1 > 0°`) Asymmetry:** `joint_v1.py` currently allows `θ1 = −50°` extension and `+180°` flexion. Because extension also declines with age alongside forward elevation, an "Elderly" profile can tighten both ends of `T1` (e.g., `−35°` to `+145°`) rather than only capping overhead flexion.

