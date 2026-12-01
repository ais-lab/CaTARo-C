# Shoulder Range of Movement in the General Population: Age and Gender Stratified Normative Data Using a Community-Based Cohort

- **Authors:** Tiffany K. Gill, Elizabeth M. Shanahan, Graeme R. Tucker, Rachel Buchbinder, Catherine L. Hill
- **Year:** 2020
- **Journal:** *BMC Musculoskeletal Disorders* (2020; 21:676)
- **Category:** Normative Age-Related Shoulder & Upper-Limb ROM Decline

## Study Overview
Large-scale community-based cross-sectional study ($n = 2,404$ Australian adults; 51.5% male, mean age 45.8 years) with no history of shoulder pain or stiffness. Active shoulder **flexion** and **abduction** were measured in standing using a Plurimeter V inclinometer (to the nearest 1°), and external rotation was assessed visually (to the nearest 5°).

## Key Quantitative Findings
Active shoulder ROM declines progressively from young adulthood into the 80s:

| Age Group | Active Flexion (Men) | Active Flexion (Women) | Active Abduction (Men) | Active Abduction (Women) |
| :--- | :---: | :---: | :---: | :---: |
| **60–64 yrs** | ~160.0° | ~150.0° | ~148.0° | ~142.0° |
| **65–69 yrs** | ~156.1° | ~152.0° | ~142.0° | ~144.0° |
| **70–74 yrs** | ~147.5° | ~150.8° | ~141.3° | ~141.8° |
| **75–79 yrs** | ~145.1° | ~145.0° | ~140.0° | ~140.0° |
| **80–84 yrs** | ~142.4° | ~140.0° | ~132.0° | ~124.5° |

- **Overall Cohort Mean (Right Shoulder):** Flexion ~161.5° (men) / ~158.5° (women); Abduction ~151.5° (men) / ~149.7° (women).
- **Lifespan Decline (20–24 yrs to 80+ yrs):** Active flexion drops by **~43°** in men and **~40.6°** in women; active abduction drops by **~39.5°** in men and **~36.9°** in women.
- **Clinical Takeaway:** Standard textbook 180° benchmarks overestimate normal elderly shoulder mobility; **140°–160° flexion** and **125°–148° abduction** represent normal physiological aging in asymptomatic older adults.

## Pattern Candidate for `joint_v1` / CaTARo-C
- **"Healthy Elderly" Mode (`θ1`, `θ2` ROM Cap):** Instead of the full `180°` flexion (`T1[1]`) designed into `joint_v1.py`, a healthy 75–84-year-old shoulder pattern should cap comfortable flexion around **140°–145°** (with a soft resistance ramp starting ~15°–20° earlier) and cap abduction (`θ2`) smoothly below the 60° hardware limit when modeling pure glenohumeral elevation without scapular upward rotation.

