# Development and Quantitative Assessment of an Elbow Joint Robot for Elderly Care Training (CaTARo)

- **Authors:** Miran Lee, Hirotake Yamazoe, Joo-Ho Lee *(and related Wu et al., 2018–2019 patient-joint resistance studies)*
- **Year:** 2018–2019
- **Journal:** *IEEE / International Conference & Journal Publications on Care-Training Robots (CaTARo)*
- **Category:** Care-Training Robot & Patient Joint Resistance Modeling

## Study Overview
Developed the **CaTARo (Care Training Assistant Robot)** elbow/arm patient simulator for nursing and caregiving ROM training. Embedded force/torque and pressure sensors measure caregiver handling forces and map joint angle (°) to passive resistance torque (Nm) and fuzzy-logic discomfort/pain feedback.

## Key Quantitative Findings
- **Angle-Dependent Resistance Profile:** Modeled elderly patient resistance torque (Nm) as a function of joint angle (°), where resistance rises sharply when the joint is pushed beyond comfortable thresholds.
- **Safe vs. Painful ROM Zone:** For elbow ROM training, forcing the joint outside the safe comfort zone (**<90°** or **>120°** in the tested care task) triggers a spike in resistance torque and fuzzy-logic pain expression on the patient avatar.
- **Reference Torque Scale (Used in `Sugiyama_B4_Progress_Summary.md`):** Static breakaway torque targets in the **0.42–0.73 Nm** range (measured at 45°–75° on the CaTARo-C friction prototype) reproduce the angle-dependent resistance trend of Wu et al. (2018).

## Pattern Candidate for `joint_v1` / CaTARo-C
- **Direct Hardware Baseline:** Establishes the target torque scale (**~0.4–0.8+ Nm** for friction-sheet prototypes; higher for hard stops) and the **angle-threshold pain-feedback trigger** that `joint_v1` (shoulder) and the elbow module share in the CaTARo-C platform.

