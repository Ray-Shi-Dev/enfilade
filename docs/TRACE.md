# Traceability map

One row per requirement prereview covers: where the requirement comes from, which EnergyPlus input
carries it, which output shows it, and where it lands in a submittal. Clause references name the
section only; the wording here is the project's own. Section numbers are those of 90.1-2010; where
2016 and later differ, the difference is noted.

"Calculator tab" refers to the tab names of USGBC's Minimum Energy Performance Calculator.

| Requirement (rule) | Section | EnergyPlus input: object › field | EnergyPlus output that shows it | Submittal figure (calculator tab) |
|---|---|---|---|---|
| Full-year simulation (HEALTH-YEAR, PRE-YEAR) | G2.2.1 | `RunPeriod` › begin/end dates; `SimulationControl` › run for weather file periods | `InputVerificationandResultsSummary` › General › Hours Simulated | General Information |
| Model set consistency (PRE-SET) | Input comparison before simulation | `Timestep`, `RunPeriod`, `OutputControl:ReportingTolerances`, `Site:Location`, `Zone` names | Read directly from the supplied IDFs | Review differences before generating results |
| Unmet load hours ≤ 300 (UMLH-300) | G3.1.2.3 | Capacity and flow fields of coils, terminals and plant equipment; `Sizing:Zone`, `Sizing:Parameters`; availability schedules; thermostat schedules | `SystemSummary` › Time Setpoint Not Met; `Facility … Setpoint Not Met While Occupied Time` (zone timestep) | Performance outputs: unmet hours |
| Sizing design days (SIZE-DD, PRE-DESIGNDAYS) | G3.1.2.2.1 | `SizingPeriod:DesignDay` | `ZoneSizes`, `SystemSizes` design day names; outdoor dry-bulb series | General Information (weather, design conditions) |
| Same occupancy, receptacle loads, thermostats in both models (CONS-PEOPLE, CONS-PLUG, CONS-TSTAT-*) | Table G3.1 #4, #12 | `People`, `ElectricEquipment`, `GasEquipment`, `ThermostatSetpoint:DualSetpoint` and their schedules | Hourly `Zone People Occupant Count`, `Zone Electric Equipment Electricity Rate`, `Zone Thermostat … Setpoint Temperature` | Schedules; Process Loads |
| Same HVAC operating hours (CONS-HVAC-SCHED) | Table G3.1 #4 | `AirLoopHVAC` › Availability Manager List; unit availability schedules | Hourly `Schedule Value` of the availability schedules | Schedules |
| Four baseline orientations (BASE-ROTATION) | Table G3.1 #5(a) | `Building` › North Axis | `InputVerificationandResultsSummary` › General › North Axis Angle, Rotation for Appendix G | Performance outputs: one column per orientation |
| Baseline window-to-wall ratio and distribution (BASE-WWR) | Table G3.1 #5(c); 2016+: also the building-type table | `FenestrationSurface:Detailed` › vertices | `InputVerificationandResultsSummary` › Window-Wall Ratio | Shading and Fenestration |
| Baseline skylight ratio (BASE-SKYLIGHT) | Table G3.1 #5(e) | Roof `FenestrationSurface:Detailed` | `InputVerificationandResultsSummary` › Skylight-Roof Ratio | Shading and Fenestration |
| Baseline roof and wall assemblies (BASE-ENVELOPE) | Table G3.1 #5(b); 2010: climate zone tables of Section 5; 2016+: Appendix G's own tables | `Construction`, `Material`, `Material:NoMass` of exterior `BuildingSurface:Detailed` | `EnvelopeSummary` › Opaque Exterior › U-Factor with Film | Opaque Assemblies |
| Baseline lighting power (BASE-LPD) | Table G3.1 #6; 2010: Section 9 tables; 2016+: Appendix G's own tables | `Lights` › Watts per Zone Floor Area (or level) | `LightingSummary` › Interior Lighting | Lighting |
| Baseline HVAC system type (BASE-SYSTEM) | G3.1.1 and its system tables (2010: by heating source; 2016+: by climate zone) | `AirLoopHVAC`, `ZoneHVAC:*`, coil and terminal types | `HVACTopology` reports | Air-Side HVAC |
| Baseline fan power (BASE-FAN) | 2010: G3.1.2.10; 2016+: G3.1.2.9 | `Fan:*` › Pressure Rise, Fan Total Efficiency, Motor Efficiency | `EquipmentSummary` › Fans › Rated Electricity Rate, Max Air Flow Rate | Air-Side HVAC |
| Baseline pump power (BASE-PUMP) | G3.1.3.5 (hot water), G3.1.3.10 (chilled water), G3.1.3.11 (condenser water) | `Pump:*` › Design Pump Head, Motor Efficiency | `EquipmentSummary` › Pumps; `ComponentSizes` › Maximum Loop Flow Rate | Water-Side HVAC |
| Energy by end use and energy type | G1.2, G2 | (result of everything above) | `AnnualBuildingUtilityPerformanceSummary` › End Uses | Performance outputs |
| Energy cost | G2.4 | `UtilityCost:Tariff` and its charges, or flat rates in `project.toml` | `Economics Results Summary Report` › Annual Cost | Performance outputs: energy sources and rates |

## Reading it backwards

A problem noticed on the right (a calculator warning, a reviewer comment about a figure) is traced by
reading its row from right to left: the output table that feeds the figure, then the input field that
drives the output. The review report does this for you where a rule exists; this table is the map for
the cases it does not yet cover.

## Not yet mapped

Fenestration U-factor and SHGC, baseline equipment efficiencies, economizers, energy recovery, service
water heating, exterior lighting, baseline boiler and chiller counts. Each is a good first rule to
contribute.
