# Parametric Analysis of Wear Factors of a Wet Clutch Friction Material with Different Groove Patterns

- **Authors:** Meng Li, Michael M. Khonsari, David M. C. McCarthy, J. Lundin
- **Year:** 2017
- **Journal:** *Proceedings of the Institution of Mechanical Engineers, Part J: Journal of Engineering Tribology*, 231(8), 1056–1067
- **Category:** Rotary Clutch Groove Patterns (Radial, Waffle, Spiral)

## Study Overview
Parametric tribological study comparing how classic rotary clutch groove geometries—**radial**, **waffle (cross-hatch)**, and **spiral**—govern contact pressure distribution, thermal degradation, and wear rate in multi-plate disc clutches.

## Geometry & Parameters
- **Radial Grooves:** Straight channels radiating from inner to outer radius, dividing the friction annulus into sector pads.
- **Waffle Grooves:** Intersecting orthogonal or radial + circumferential grooves creating a grid of discrete square/trapezoidal islands.
- **Spiral Grooves:** Curved channels sweeping across the annulus to pump fluid/debris outward during rotation.

## Tribological Effect
- **Contact & Thermal Uniformity:** Groove geometry directly controls real contact area, local flash temperature, and wear-particle evacuation.
- **Waffle vs. Radial:** Waffle grooves provide more uniform cooling/debris pathways across wide annuli and break up large contiguous contact patches, whereas radial grooves are simpler and maximize structural pad stiffness on narrow annuli.
- **Spiral Caveat:** Spiral grooves are directional (pumping behavior reverses with rotation direction), making them less symmetric for bidirectional joint flexion/extension.

## Relevance to `Joint Module v2` (FDM Rotary Clutch)
- Explains why **radial grooves** (already in `friction_discs_v2.py`) and **waffle/cross-hatch grooves** are bidirectional and well-suited to a reciprocating shoulder joint (`θ1` flexion & extension), whereas spiral grooves introduce unwanted directional asymmetry.
