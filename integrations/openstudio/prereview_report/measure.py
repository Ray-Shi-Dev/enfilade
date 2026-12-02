# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""OpenStudio reporting measure: review this run with prereview when the simulation finishes.

Add it to a workflow as a reporting measure. On its own it reviews the run it is attached to
(simulation health and unmet-hours diagnosis). Give it the run folders of the other models of the
Appendix G set to get the full review and the submittal package.
"""

import json
import os
import sys

import openstudio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "resources"))  # the bundled copy of prereview (tools/build_dist.py)


class PrereviewReport(openstudio.measure.ReportingMeasure):
    def name(self):
        return "prereview: Appendix G pre-submission review"

    def description(self):
        return ("Reviews the finished EnergyPlus run the way an ASHRAE 90.1 Appendix G / LEED reviewer would: "
                "simulation health, unmet load hours with their causes, and, when the other runs of the set are "
                "named, baseline against proposed checks and the submittal package. Runs on this computer; "
                "nothing is uploaded.")

    def modeler_description(self):
        return ("Reads eplusout.sql, eplusout.err and in.idf of the run. Writes prereview.html (and the package "
                "folder) into the measure's run directory. Requests SQLite output and summary reports.")

    def arguments(self, model=None):
        args = openstudio.measure.OSArgumentVector()
        role = openstudio.measure.OSArgument.makeChoiceArgument("role", ["proposed", "baseline"], True)
        role.setDisplayName("This model is the")
        role.setDefaultValue("proposed")
        args.append(role)
        others = openstudio.measure.OSArgument.makeStringArgument("other_runs", False)
        others.setDisplayName("Run folders of the other models of the set")
        others.setDescription("Separated by semicolons. If this model is the proposed design: the baseline runs. "
                              "If it is a baseline: the proposed run first, then the other baselines. Leave empty "
                              "to review this run alone.")
        others.setDefaultValue("")
        args.append(others)
        edition = openstudio.measure.OSArgument.makeChoiceArgument("edition", ["2010", "2016", "2019"], True)
        edition.setDisplayName("ASHRAE 90.1 edition")
        edition.setDefaultValue("2010")
        args.append(edition)
        project = openstudio.measure.OSArgument.makeStringArgument("project_file", False)
        project.setDisplayName("project.toml with the project facts (optional)")
        project.setDefaultValue("")
        args.append(project)
        return args

    def energyPlusOutputRequests(self, runner, user_arguments):
        super().energyPlusOutputRequests(runner, user_arguments)
        result = openstudio.IdfObjectVector()
        for text in ("Output:SQLite,SimpleAndTabular;", "Output:Table:SummaryReports,AllSummary;"):
            obj = openstudio.IdfObject.load(text)
            if obj.is_initialized():
                result.append(obj.get())
        return result

    def run(self, runner, user_arguments):
        super().run(runner, user_arguments)
        model = runner.lastOpenStudioModel()
        arg_model = model.get() if model.is_initialized() else None
        if not runner.validateUserArguments(self.arguments(arg_model), user_arguments):
            return False
        role = runner.getStringArgumentValue("role", user_arguments)
        others = [p.strip() for p in runner.getStringArgumentValue("other_runs", user_arguments).split(";")
                  if p.strip()]
        edition = runner.getStringArgumentValue("edition", user_arguments)
        project_file = runner.getStringArgumentValue("project_file", user_arguments).strip()
        sql = runner.lastEnergyPlusSqlFile()
        if not sql.is_initialized():
            runner.registerError("No EnergyPlus SQL output found for this run.")
            return False
        this_run = str(sql.get().path())
        try:
            from prereview import api, cli, package
            from prereview.report.html import render
            from prereview.rules.base import ProjectInfo
        except ImportError:
            runner.registerError("The prereview package is not bundled with this measure. Build the measure with "
                                 "tools/build_dist.py, or install prereview into this Python.")
            return False
        project = cli.project_from(project_file or None, type("A", (), {"edition": edition})())
        if role == "proposed":
            proposed, baselines = this_run, others
        else:
            proposed, baselines = (others[0], [this_run] + others[1:]) if others else (this_run, [])
            if not others:
                runner.registerWarning("A baseline was reviewed alone: only simulation health and unmet hours "
                                       "were checked.")
        try:
            ctx, findings = api.review(proposed, baselines, project)
        except ValueError as exc:
            runner.registerError(str(exc))
            return False
        with open("prereview.html", "w", encoding="utf-8") as fh:
            fh.write(render(ctx, findings))
        with open("prereview.json", "w", encoding="utf-8") as fh:
            json.dump(api.to_json(ctx, findings), fh, indent=1, default=str)
        if baselines:
            cli.write_package(ctx, findings, "prereview-package")
        fails = [f for f in findings if f.status == "FAIL"]
        reviews = [f for f in findings if f.status == "REVIEW"]
        for f in fails + reviews:
            runner.registerWarning(f"{f.status} {f.rule_id} {f.title}: {f.message[:300]}")
        runner.registerValue("prereview_fail", len(fails))
        runner.registerValue("prereview_review", len(reviews))
        runner.registerFinalCondition(f"prereview: {len(fails)} FAIL, {len(reviews)} REVIEW. Report: "
                                      f"{os.path.abspath('prereview.html')}")
        sql.get().close()
        return True


PrereviewReport().registerWithApplication()
