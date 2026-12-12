# Related Work Survey: Elderly Joint Stiffness, ROM Decline & Reproducible Resistance Patterns

This survey compiles **14 peer-reviewed biomechanical, clinical, and care-robotics studies** with quantitative metrics (degrees of ROM, passive torque in $\text{Nm}$, rotational stiffness in $\text{Nm/rad}$ and $\text{Nm/}^\circ$, and tissue shear modulus in $\text{kPa}$) to inform the **2-Axis Passive Joint Module v1** ([joint_v1.py](../joints/joint_v1.py)) and the **CaTARo-C** symptom-switching care-training robot.

---

## 1. Categories & Paper Index

### A. Normative Age-Related Shoulder & Upper-Limb ROM Decline
| Study | Cohort / Scope | Key Quantitative Numbers | Summary |
| :--- | :--- | :--- | :--- |
| **Gill et al. (2020)** | $n=2,404$ adults (20–85+ yrs), *BMC Musculoskelet Disord* | Active flexion drops ~43° (M) / ~40.6° (F) across lifespan; ages 80–84: **142.4° / 140.0°** flexion, **132.0° / 124.5°** abduction | [gill_2020_shoulder_rom_normative.md](gill_2020_shoulder_rom_normative.md) |
| **Desrosiers et al. (1995)** | $n=360$ elderly (60–69, 70–79, 80+), *Phys Occup Ther Geriatr* | Linear decline in active flexion & abduction ($p < 0.0001$ vs. 180°); **130°–160°** flexion, **120°–145°** abduction; rotations preserved | [desrosiers_1995_elderly_shoulder_rom.md](desrosiers_1995_elderly_shoulder_rom.md) |
| **Barnes et al. (2001)** | Ages 4–70 yrs, *J Shoulder Elbow Surg* | Forward elevation, abduction, **extension**, and external rotation decline with age; internal rotation preserved; F > M ROM | [barnes_2001_shoulder_rom_age_sex.md](barnes_2001_shoulder_rom_age_sex.md) |
| **Soucie et al. (2011)** | $n=674$ (ages 2–69, CDC database), *Haemophilia* | **Passive** shoulder flexion in ages 45–69: **164.0°** (M) / **168.1°** (F), confirming passive ROM drops below 180° | [soucie_2011_cdc_rom_reference.md](soucie_2011_cdc_rom_reference.md) |

### B. Passive Joint Stiffness, Torque & Viscoelasticity in Aging
| Study | Cohort / Scope | Key Quantitative Numbers | Summary |
| :--- | :--- | :--- | :--- |
| **Gajdosik et al. (1999)** | Women 20–39, 40–59, 60–84 yrs, *PT / JOSPT* | Max passive ROM drops **25.8° → 15.4°**; max passive torque drops **21.7 Nm → 12.6 Nm** (left-shifted curve, lower stretch tolerance) | [gajdosik_1999_elderly_passive_torque.md](gajdosik_1999_elderly_passive_torque.md) |
| **Chesworth & Vandervoort (1989)** | Women 21–40, 41–60, 61–80 yrs, *Phys Ther* | Nonlinear stiffness rise ($\text{Nm/}^\circ$) toward end-range; mid-range compliance preserved while terminal ROM shrinks in >80 cohorts | [chesworth_1989_passive_ankle_stiffness.md](chesworth_1989_passive_ankle_stiffness.md) |
| **Such et al. (1975)** | Cyclic passive knee arthrograph, *Ann Rheum Dis* | **Viscous hysteresis / dissipative energy loss per cycle** increases significantly with age in both sexes | [such_1975_knee_stiffness_hysteresis.md](such_1975_knee_stiffness_hysteresis.md) |
| **Ochala et al. (2004)** | Young vs. elderly plantar flexors, *Exp Gerontol* | Musculotendinous stiffness index ($SI_{MT}$) **~55% higher** in elderly vs. young; resting $K_p$ less changed | [ochala_2004_aging_musculotendinous_stiffness.md](ochala_2004_aging_musculotendinous_stiffness.md) |
| **Eby et al. (2015)** | $n=133$ (21–94 yrs) SWE biceps brachii, *Clin Biomech* | Passive shear modulus (**kPa**) rises significantly **>60 yrs** at full extension (stretch-dependent stiffening) | [eby_2015_swe_biceps_stiffness.md](eby_2015_swe_biceps_stiffness.md) |
| **Johns & Wright (1962)** | Periarticular tissue partitioning, *J Appl Physiol* | Passive stiffness breakdown: **capsule/ligaments ~47%**, **muscle/fascia ~41%**, **tendons ~10%**, **skin ~2%** | [johns_1962_tissue_contributions_stiffness.md](johns_1962_tissue_contributions_stiffness.md) |

### C. Pathological Stiffness, Contractures & Spasticity (Elderly & Care Settings)
| Study | Cohort / Scope | Key Quantitative Numbers | Summary |
| :--- | :--- | :--- | :--- |
| **Offenbächer et al. (2014)** | Systematic review (nursing homes), *Disabil Rehabil* | **~55%** overall contracture prevalence; **shoulder 50%–54%**, knee ≤73%, hip/hand ~61%, elbow ~36%, ankle ~36–40% | [offenbacher_2014_elderly_contractures.md](offenbacher_2014_elderly_contractures.md) |
| **Alibiglou et al. (2008)** | Stroke vs. healthy elbow/ankle, *J Neuroeng Rehabil* | Healthy elbow intrinsic $K$: **2–25 Nm/rad**; normal shoulder: **10–35 Nm/rad**; post-stroke/contracture: **40–80+ Nm/rad** | [alibiglou_2008_intrinsic_reflex_stiffness.md](alibiglou_2008_intrinsic_reflex_stiffness.md) |
| **Lee et al. (2025)** | Frozen shoulder robotic CPM, *Front Rehabil Sci* | Linear stiffness fit ($\text{Nm/}^\circ$) over **50%–100% terminal ROM**; external rotation often **<30°** | [lee_2025_frozen_shoulder_stiffness.md](lee_2025_frozen_shoulder_stiffness.md) |

### D. Care-Training Robot & Patient Joint Resistance Modeling
| Study | Cohort / Scope | Key Quantitative Numbers | Summary |
| :--- | :--- | :--- | :--- |
| **Lee, Yamazoe & Lee / Wu et al. (2018–2019)** | CaTARo care-training robot | Angle–torque ($\text{Nm}$) mapping; pain threshold outside **90°–120°** elbow care zone; **0.42–0.73 Nm** friction benchmark | [lee_wu_2018_cataro_joint_torque.md](lee_wu_2018_cataro_joint_torque.md) |

### E. 3D-Printed Surface Patterns for Reproducible Friction (`friction_texture/`)
- Dedicated 8-paper survey covering dimples, radial/waffle/spiral clutch grooves, FDM raster/infill tribology, and bio-inspired hexagonal textures—plus the **3 best-fit candidates** for `Joint Module v2`: [friction_texture/README.md](friction_texture/README.md).

---

## 2. ROM Comparison: `joint_v1.py` vs. Elderly Literature

| Metric | `joint_v1.py` (Current Design) | Healthy Elderly (75–84 yrs) | Elderly Contracture / Frozen Shoulder |
| :--- | :---: | :---: | :---: |
| **Axis 1 (`θ1` Flexion / Extension)** | **−50° to +180°** (230° span) | ~−35° to +140°–145° (Gill 2020; Barnes 2001) | ~−15° to +70°–100° (Offenbächer 2014; Lee 2025) |
| **Axis 2 (`θ2` Abduction / Adduction)** | **−10° to +60°** (70° span) | ~−10° to +125°–140° total shoulder* (Gill 2020) | ~0° to +25°–40° (capsular restriction) |
| **Workspace Solid Angle** | **4.174 sr** (33.2% of sphere) | ~2.7–3.1 sr (pure GH ~140° flex) | ~0.5–1.2 sr |

*\*Note: Human shoulder abduction reaches 125°–140°+ in the elderly via ~2:1 glenohumeral + scapulothoracic rhythm; `joint_v1` models the single 2-DOF joint with `θ2` capped at 60° (reduced from 70° in simulation to preserve outer cup structural integrity at `LINK_D = 16 mm`, `PIN_D = 8 mm`).*

---

## 3. Reproducible Pattern Candidates for `joint_v1` / CaTARo-C

1. **Healthy Elderly (Left-Shifted Nonlinear Stop):**
   - **Behavior:** Low mid-range resistance (`~2–10 Nm/rad` or light sliding friction), followed by an earlier, steeper torque ramp starting at `θ1 ≈ 120°–125°` and capping comfortable reach at `140°–145°` (Gill et al., 2020; Gajdosik et al., 1999; Chesworth & Vandervoort, 1989).
   - **How to Reproduce:** In passive hardware, tighten `T1` in `joint_v1.py` (e.g., `(-35, 145)`); in active/friction-controlled CaTARo-C, trigger the **50%–100% terminal linear ramp** (Lee et al., 2025) earlier and lower the pain-feedback torque ceiling (Gajdosik et al., 1999).
2. **Age-Related Viscoelastic Hysteresis (Damping + Coulomb Friction):**
   - **Behavior:** Elevated energy dissipation per cycle without a rigid mechanical lock (Such et al., 1975).
   - **How to Reproduce:** Adjust `HOLE_D` vs. `PIN_D` (`8.4 mm` vs. `8.0 mm`) or pair with the SG90 + patterned rubber friction sheet to generate `0.4–0.8 Nm` sliding hysteresis.
3. **Muscle Contracture / Frozen Shoulder (Hard Capsular Block):**
   - **Behavior:** Severely narrowed ROM (`θ1` ≤ 90°, `θ2` ≤ 30°), high intrinsic stiffness (`40–80+ Nm/rad` equivalent near end-range; Alibiglou et al., 2008), and hard stop (Offenbächer et al., 2014).
   - **How to Reproduce:** Generate a dedicated contracture outer cup (`P1`/`P2`) with narrowed `T1`/`T2` parameters, or command maximum normal force on the friction sheet at the target angle limit.
4. **Spastic / Guarding Response (Velocity-Dependent Spike):**
   - **Behavior:** Smooth when moved slowly by a caregiver, but spikes sharply (`+55%` to `40–80+ Nm/rad`) under fast/jerky stretches (Ochala et al., 2004; Alibiglou et al., 2008).
   - **How to Reproduce:** Combine the potentiometer angular velocity $\omega$ with `-K_ω · ω` resistance control on the actuator/friction-brake loop.

