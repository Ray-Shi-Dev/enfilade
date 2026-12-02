# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Where to make a fix in the tool the model was built with.

Findings name EnergyPlus objects and fields. Most modelers do not edit the IDF by hand, so each rule
also says where the same input lives in OpenStudio, DesignBuilder and Honeybee. The entries are
pointers to the right screen or component, not click-by-click instructions: menus move between
versions. Corrections are welcome (see CONTRIBUTING.md).
"""

from __future__ import annotations

from typing import Dict, List

TOOLS = ("EnergyPlus IDF", "OpenStudio", "DesignBuilder", "Honeybee")

_G: Dict[str, Dict[str, str]] = {
    "HEALTH-YEAR": {
        "EnergyPlus IDF": "RunPeriod: begin 1/1, end 12/31; SimulationControl: run for weather file run periods = Yes.",
        "OpenStudio": "Simulation Settings tab: Run Period start and end dates.",
        "DesignBuilder": "Simulation tab, calculation options: simulation period 1 Jan to 31 Dec (annual).",
        "Honeybee": "HB Simulation Parameter with an HB Run Period covering the whole year.",
    },
    "UMLH-300": {
        "EnergyPlus IDF": "The object and field named in the diagnosis (coil capacity, Sizing:Zone, availability "
                          "schedule, SizingPeriod:DesignDay, Sizing:Parameters).",
        "OpenStudio": "HVAC Systems tab: select the coil or terminal the diagnosis names and edit it in the "
                      "inspector (autosize or enter the design value). Thermal Zones tab: sizing parameters and "
                      "thermostat schedules. Site tab: design days.",
        "DesignBuilder": "HVAC tab (Detailed HVAC): the component the diagnosis names. Sizing margins: Heating "
                         "design and Cooling design calculation options. Operation: HVAC schedules in the "
                         "Activity and HVAC templates.",
        "Honeybee": "HVAC is created from templates, so capacity is autosized: check the sizing factors in HB "
                    "Sizing Parameter, the design days (DDY) used, and the setpoint and availability schedules "
                    "of the program and HVAC.",
    },
    "SIZE-DD": {
        "EnergyPlus IDF": "SizingPeriod:DesignDay objects (from the weather location's .ddy file).",
        "OpenStudio": "Site tab: import design days from the .ddy file that belongs to the weather file.",
        "DesignBuilder": "Site level, Location tab: winter and summer design weather data for the same location "
                         "as the hourly weather.",
        "Honeybee": "HB Sizing Parameter: connect the .ddy of the same location (99.6% heating, 1% cooling).",
    },
    "CONS-PEOPLE": {
        "EnergyPlus IDF": "People objects: number or density, and the Number of People schedule.",
        "OpenStudio": "Space Types tab: People definitions and schedules (Loads tab for the definitions).",
        "DesignBuilder": "Activity tab: occupancy density and occupancy schedule.",
        "Honeybee": "The program type's People load (HB People) and occupancy schedule; use the same program "
                    "in both models.",
    },
    "CONS-PLUG": {
        "EnergyPlus IDF": "ElectricEquipment objects: design level and schedule.",
        "OpenStudio": "Space Types tab: Electric Equipment definitions and schedules.",
        "DesignBuilder": "Activity tab: office equipment and miscellaneous gains with their schedules.",
        "Honeybee": "The program type's HB Equipment load and schedule.",
    },
    "CONS-TSTAT": {
        "EnergyPlus IDF": "ThermostatSetpoint:DualSetpoint and the heating and cooling setpoint schedules.",
        "OpenStudio": "Thermal Zones tab: heating and cooling thermostat schedules.",
        "DesignBuilder": "Activity tab: heating and cooling setpoint and setback temperatures; HVAC tab: operation "
                         "schedules.",
        "Honeybee": "The program type's HB Setpoint (heating and cooling setpoint schedules).",
    },
    "CONS-HVAC-SCHED": {
        "EnergyPlus IDF": "The Availability Schedule of each AirLoopHVAC or ZoneHVAC unit, and "
                          "AvailabilityManager:NightCycle.",
        "OpenStudio": "HVAC Systems tab: air loop control view, HVAC Operation Schedule and night cycle setting.",
        "DesignBuilder": "HVAC tab: operation schedule of the air handling unit or zone unit.",
        "Honeybee": "The HVAC template's availability follows the program's occupancy; keep the same program "
                    "and HVAC template inputs in both models.",
    },
    "CONS-INFIL": {
        "EnergyPlus IDF": "ZoneInfiltration:DesignFlowRate: flow and schedule.",
        "OpenStudio": "Space Types tab: Space Infiltration Design Flow Rate.",
        "DesignBuilder": "Construction tab, Airtightness: infiltration rate and schedule.",
        "Honeybee": "The program type's HB Infiltration load.",
    },
    "CONS-LSCHED": {
        "EnergyPlus IDF": "Lights objects: Schedule Name.",
        "OpenStudio": "Space Types tab: Lights schedule.",
        "DesignBuilder": "Lighting tab: lighting schedule (and lighting control settings).",
        "Honeybee": "The program type's HB Lighting schedule.",
    },
    "CONS-OA": {
        "EnergyPlus IDF": "DesignSpecification:OutdoorAir and Controller:OutdoorAir minimum outdoor air flow.",
        "OpenStudio": "Space Types tab: Design Specification Outdoor Air; HVAC Systems tab: the outdoor air "
                      "system's controller.",
        "DesignBuilder": "Activity tab: minimum fresh air per person and per area; HVAC tab: outdoor air settings "
                         "of the air handling unit.",
        "Honeybee": "The program type's HB Ventilation load.",
    },
    "CONS-SITE": {
        "EnergyPlus IDF": "Run every model with the same EPW file, EnergyPlus version, RunPeriod and Timestep.",
        "OpenStudio": "Site tab: weather file. Simulation Settings tab: run period and timesteps.",
        "DesignBuilder": "Site level, Location tab: hourly weather data; simulation options: timesteps per hour.",
        "Honeybee": "Connect the same EPW and HB Simulation Parameter to both simulations.",
    },
    "BASE-ROTATION": {
        "EnergyPlus IDF": "Building: North Axis +90, +180, +270 for three more baseline runs.",
        "OpenStudio": "Apply the measure “Rotate Building” (or set the building's North Axis in the Facility tab) "
                      "for each of the four baseline runs.",
        "DesignBuilder": "Site level: site orientation; DesignBuilder's ASHRAE 90.1 baseline option generates the "
                         "four rotations.",
        "Honeybee": "Rotate the baseline model with HB Rotate (or use the Appendix G baseline workflow of "
                    "honeybee-energy) and simulate the four orientations.",
    },
    "BASE-WWR": {
        "EnergyPlus IDF": "FenestrationSurface:Detailed vertices (scale every window about its centroid).",
        "OpenStudio": "Apply the measure “Set Window to Wall Ratio by Facade”, with the same factor on every "
                      "facade.",
        "DesignBuilder": "Openings tab: glazing layout and window-to-wall percentage.",
        "Honeybee": "HB Apertures by Ratio on the baseline model, with the proposed share by orientation.",
    },
    "BASE-SKYLIGHT": {
        "EnergyPlus IDF": "Roof FenestrationSurface:Detailed objects (skylights): scale or remove.",
        "OpenStudio": "Apply the measure “Add or Change Skylights” or edit the skylight sub-surfaces in the "
                      "geometry editor.",
        "DesignBuilder": "Openings tab: roof glazing.",
        "Honeybee": "HB Skylights by Ratio on the baseline roofs.",
    },
    "BASE-SYSTEM": {
        "EnergyPlus IDF": "Replace the baseline HVAC with the required system type (HVACTemplate objects are the "
                          "shortest route).",
        "OpenStudio": "Apply the measure “Create Baseline Building” (openstudio-standards, Appendix G) or build "
                      "the system from the HVAC library; check the project facts it asks for.",
        "DesignBuilder": "Load the ASHRAE 90.1 Appendix G baseline HVAC template for the required system number.",
        "Honeybee": "Use the baseline workflow of honeybee-energy-standards, or assign the matching HVAC "
                    "template (for example PSZ-AC, PSZ-HP, PVAV, VAV with reheat).",
    },
    "BASE-FAN": {
        "EnergyPlus IDF": "Fan:* objects: Pressure Rise (and Fan Total Efficiency, Motor Efficiency). "
                          "Power = flow × pressure rise ÷ total efficiency.",
        "OpenStudio": "HVAC Systems tab: select the supply (and return) fan; set Pressure Rise and efficiencies "
                      "in the inspector.",
        "DesignBuilder": "HVAC tab (Detailed HVAC): the air handling unit's supply and extract fans, pressure rise "
                         "and total efficiency.",
        "Honeybee": "HVAC templates do not expose fan pressure rise; apply it after translation (an OpenStudio "
                    "measure, or `prereview fix` on the baseline IDF).",
    },
    "BASE-PUMP": {
        "EnergyPlus IDF": "Pump:* objects: Design Pump Head and Motor Efficiency (or Design Power Consumption).",
        "OpenStudio": "HVAC Systems tab: select the pump on the plant loop; set Rated Pump Head and Motor "
                      "Efficiency.",
        "DesignBuilder": "HVAC tab (Detailed HVAC): the loop's pump, rated head and efficiency.",
        "Honeybee": "HVAC templates do not expose pump head; apply it after translation (an OpenStudio measure "
                    "or an IDF edit).",
    },
    "BASE-ENVELOPE": {
        "EnergyPlus IDF": "Construction and Material objects of the exterior roofs and walls (a Material:NoMass "
                          "layer with the right resistance is enough for a baseline assembly).",
        "OpenStudio": "Constructions tab: baseline construction set with the roof and exterior wall "
                      "constructions; assign it in the Facility tab.",
        "DesignBuilder": "Construction tab: external walls and flat roof construction templates.",
        "Honeybee": "HB Construction Set built from HB Opaque Construction (or the climate-zone construction "
                    "sets of honeybee-energy-standards), assigned to the baseline rooms.",
    },
    "BASE-LPD": {
        "EnergyPlus IDF": "Lights objects: Watts per Zone Floor Area.",
        "OpenStudio": "Space Types tab: Lights definition (W/ft² or W/m²).",
        "DesignBuilder": "Lighting tab: normalised power density or lighting template.",
        "Honeybee": "HB Lighting (watts per area) in the baseline program type.",
    },
}

_ALIASES = {"CONS-TSTAT-HTG": "CONS-TSTAT", "CONS-TSTAT-CLG": "CONS-TSTAT", "CONS-GAS-EQUIP": "CONS-PLUG",
            "CONS-OTHER-EQUIP": "CONS-PLUG", "CONS-EQUIP-TOTAL": "CONS-PLUG", "BASE-WWR-2016": "BASE-WWR",
            "HEALTH-RUN": None, "UMLH-TOL": None}


def where(rule_id: str) -> Dict[str, str]:
    """Tool name -> where the input behind a rule lives. Empty when the rule has no single input."""
    key = _ALIASES.get(rule_id, rule_id)
    return dict(_G.get(key or "", {}))


def attach(findings: List) -> None:
    """Add the tool pointers to every finding that asks for action (FAIL or REVIEW)."""
    for f in findings:
        if f.status in ("FAIL", "REVIEW") and "where" not in f.data:
            w = where(f.rule_id)
            if w:
                f.data["where"] = w
