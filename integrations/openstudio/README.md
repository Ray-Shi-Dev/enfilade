# OpenStudio reporting measure

`prereview_report` reviews a run when its simulation finishes and writes `prereview.html` (and the
submittal package, when the other runs of the set are named) into the measure's run folder.

1. Download `prereview_report.zip` from the latest release and unzip it into your measures folder
   (`My Measures`). The zip contains prereview itself; nothing else is needed.
2. Add it to the workflow as a reporting measure. It is a Python measure, so it needs an OpenStudio
   version that runs Python measures.
3. Arguments: whether this model is the proposed design or a baseline, the run folders of the other
   models of the set (optional), the 90.1 edition, and an optional `project.toml`.

One OpenStudio workflow simulates one model, so the full baseline-against-proposed review needs the
other runs to exist already: run the baselines first, then the proposed model with the baseline run
folders in the measure's argument.

Status: the measure's class has been exercised with the OpenStudio 3.11 Python bindings (arguments,
output requests, a full review of an existing run). It has not yet been run from inside the OpenStudio
Application; if it fails there, please open an issue with the message. `measure.xml` carries
placeholder checksums; OpenStudio refreshes them when it loads the measure
(`openstudio measure --update .`).

To build the measure from source: `python tools/build_dist.py` (output in `dist/`).
