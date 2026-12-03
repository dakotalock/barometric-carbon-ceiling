# Can a tank's weather-driven breathing feed direct air capture?

**3 December 2026 | Reanalysis-driven falsification screen, not a hardware demonstration**

**Idea.** Use air a clean, already-vented industrial headspace draws in as barometric pressure rises, and capture CO₂ from that intake with a removable external contactor. It would exploit air movement that happens anyway, without powering a process-air fan. This isn't a proposal to build a tank for DAC, modify a working vent, or use a mine. Existing nonpotable systems with substantial routine liquid withdrawals present a different, higher-flow variant worth separating from the weather-only case.

**Result.** In 2024 pressure reanalysis, the ideal weather-only feed for an existing **1,000 m³** headspace is just **1.40–2.24 kg of CO₂ per year** across three example locations, before capture losses, regeneration, compression and storage. Denver would require roughly **447,000 m³** of participating headspace to put one tonne of CO₂ through the intake in one year, even with instantaneous equilibration and perfect collection. The weather-only concept is a poor scale candidate in these examples. Don't build a tank or contactor to chase this air.

| Example ERA5 grid point | Positive pressure variation, hPa in 2024 | CO₂ feed per 1,000 m³, kg | Same model with 3 h equilibration lag, kg |
| --- | ---: | ---: | ---: |
| Boston | 1,949.1 | 1.45 | 1.10 |
| Denver | 3,000.0 | 2.24 | 1.34 |
| Phoenix | 1,878.1 | 1.40 | 0.85 |

## Accounting: only count the fresh intake

In an isothermal single-port fixed-volume ideal gas headspace tracking dry outside pressure P, gas inventory is n=VP/(RT). For a continuous pressure path with alternating monotone legs, gross inflow is V/(RT) times its **positive variation**, the sum of all pressure rises, not its net pressure change or the number of rises plus falls. On hourly knots define positive variation as sum(max(Pᵢ−Pᵢ₋₁,0)); this equals continuous positive variation of their linear interpolation.

At a chosen 420 ppm feed and 298.15 K, pressure variation of 1,000 hPa corresponds to 0.746 g of contained CO₂ per cubic meter of headspace. The hourly pressure input is total pressure, used here as a dry-gas approximation. Treating all inflow as fresh outside air ignores short-circuit return of previously expelled air. Perfect capture of all fresh carbon is an optimistic ceiling *under this specified model*, not a universal atmospheric bound. An outlet pass cannot count the intake carbon a second time. No capture medium, life-cycle benefit or storage is demonstrated.

The lag scenario solves dz/dt=(P−z)/τ with z initially equal to outside pressure and P piecewise linear; it includes any interior turning point in z on each hourly leg. τ=3 h is a hypothetical hydraulic/pneumatic response, not a measured property. This intentionally excludes temperature, wind, leakage between ports, source gas and changing headspace volume. High-frequency forcing not resolved by the input is neither measured nor upper-bounded here. Daily subsampling also discards large amounts of positive variation. See [results.csv](results.csv) for all cases.

## Sharp pressure-band diagnostic

Pressure noise, interpolation and rounding can create false rises. A sensitivity calculation can bound the hourly *sampled* input without randomly guessing a pressure trajectory. Independently allow each true pressure knot in [Lᵢ,Uᵢ]. Using the Denver record and a synthetic ±0.25 hPa band gives **1.88–3.00 kg** of CO₂ per 1,000 m³. This band is an illustration, not validated ERA5 error bars, and says nothing about unresolved subhourly oscillations.

- **Minimum:** Start z₀=U₀ and clamp each zᵢ₋₁ to the next interval to obtain zᵢ. For any competing path y, let C_y(i), C_z(i) be accumulated positive variations. Inductively C_y(i)≥C_z(i)+(yᵢ−zᵢ)₊. If z increases, it reaches the lower bound so yᵢ≥zᵢ, and the triangle inequality for positive increments proves the updated inequality. If z decreases, it reaches the upper bound so the extra term is zero. If z stays fixed, use (a+b)₊≤a₊+b₊. Thus the clamp path attains the minimum.
- **Maximum:** Positive variation is a convex function on the knot box. A maximum is attained at some vertex. Keeping the best partial sum ending at Lᵢ and Uᵢ gives a two-state dynamic program, also exact. It need not produce a meteorologically realistic path; independent bands deliberately allow worst-case alternation.

## A separate mechanism with a stronger signal

In a compatible **already-operating, clean nonpotable** liquid tank, withdrawal expands the headspace. At constant pressure and temperature the air inhaled approximately equals the liquid withdrawal volume. It is a different mechanism and can dominate barometric breathing: at the example Denver mean pressure and temperature, 100 m³ of net withdrawals each day, with refills between them, would bring about **22.8 kg CO₂/year** in fresh air before losses, about ten times the weather-only figure for a 1,000 m³ headspace. This is synthetic usage, not a measured site. For both mechanisms together, use positive changes of P(t)V(t)/[R T(t)] rather than adding overlapping positive variations: rising pressure and a shrinking headspace can cancel. For safety and cost, do not change live tank operations or interfere with required relief by default. A useful next stage would start with retrospective level logs, not a retrofit. Only if the calculated feed supports the carbon and maintenance budget should anyone test an isolated tabletop analogue. No confined-space entry or alteration of mine, wastewater, potable-water or process-safety ventilation is proposed.

## Prior art and provenance

[Barometric pumping measured in an underground quarry](https://www.sciencedirect.com/science/article/abs/pii/S0048969716301255) is established physics, and the [EPA work on coal-mine barometric breathing](https://www.epa.gov/system/files/documents/2022-02/amm_final_report_v2.pdf) shows why mine gas is a different and hazardous stream. [Weather effects on conventional DAC siting](https://pmc.ncbi.nlm.nih.gov/articles/PMC11134380/) and [a passive atmospheric capture patent](https://patents.google.com/patent/US11738300B2/en) predate this note. [A DAC patent using a vessel with gas or liquid exchange](https://patents.google.com/patent/US20260145126A1/en) is related hardware prior art. A targeted search did not locate the same pressure-variation feed estimate for existing headspaces with explicit exact knot-band bounds; that is not a priority or freedom-to-operate finding.

Hourly surface-pressure fields for all 8,784 hours of 2024 UTC were obtained from ECMWF/Copernicus [ERA5 reanalysis](https://doi.org/10.24381/cds.adbb2d47) via the [Open-Meteo historical API](https://open-meteo.com/en/docs/historical-weather-api) with `models=era5`. These are modeled/reanalysis grid-point estimates, not readings from airport instruments. Location requests, timestamp validation, normalized input checksums, and all diagnostics are in the scripts. If underlying pressure series are revised, a changed checksum will identify the difference.

## Reproduce

Python 3.10+, standard library only; data retrieval requires internet access.

    python3 fetch_weather.py
    python3 ceiling.py weather/boston.json weather/denver.json weather/phoenix.json > results.csv
    python3 -m unittest -v

The tests enumerate bounded integer-pressure paths to check both optimizers and separately check the lag model. The empirical input is the historical pressure series. All tank sizes, temperatures, lag times, capacities and carbon amounts are model assumptions or outputs, not equipment observations.
