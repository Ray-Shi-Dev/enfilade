# What energy modellers get stuck on: a first reading of public forums

![One-page overview](forum-painpoints.png)

**Status: a pilot, not the full study.** It rests on one site, Unmet Hours: the use counts of its 300 most
used tags (which cover the whole site) and 397 question titles read on 6 December 2026. The full collection
could not be run from where this was written; the program for it exists and what is still to do is listed
at the end. Nothing here comes from any employer, client or private note.

## What was collected

| Source | Reached? | What was used |
|---|---|---|
| Unmet Hours | Yes; its robots.txt allows all pages | Site totals (13,303 questions, 3,623 with no answer); counts of the 300 most used tags; 293 questions from ten list pages spaced evenly from 2014 to 2023; 104 questions tagged `leed`, `appendix-g` or `ashrae-90.1` |
| bldg-sim mailing-list archive | No: the archive's robots.txt could not be read, so it was not fetched | Nothing |
| Reddit (r/LEED and others) | No: access blocked for the reader used | Nothing |
| GitHub issues of EnergyPlus, OpenStudio, openstudio-standards | No: the API was not available in the workspace | Nothing |
| LEEDuser, DesignBuilder and IES forums, USGBC interpretations, ASHRAE interpretations, Chinese-language forums | Not attempted in this pass | Nothing |

Only titles, tags, dates and counts were kept; no user names and no post bodies. The records are held
privately. This page quotes no title; where a question is mentioned it is in our words.

## Method

1. **Classes.** Each question gets a stage of work (twelve), a kind of trouble (nine, reported in four
   groups), the software, the standard edition and the building type where the title says. Compliance
   questions get one of twelve finer topics. The classifier is a list of ordered rules on tags and title
   words, so every decision can be read.
2. **Check.** Sixty questions were drawn at random and labelled by a separate process that saw only titles
   and tags, not the classifier. Agreement was 73% on stage and 67% on kind of trouble. The rules were
   corrected and a **fresh** sixty were labelled the same way: **78% on stage, 65% on the nine kinds of
   trouble, 77% when those are merged into four groups.** Titles alone do not carry more than that, so the
   findings below use the four groups and only differences much larger than this error.
3. **Counts.** Share of questions, share with no answer, median views, change over time, tags that occur
   together.

## Findings

**1. Compliance is a small part of what is asked.** About 5% of the sampled questions concern LEED,
Appendix G, 90.1 or another code, and the three compliance tags together appear on 523 of 13,303 questions
at most. Half of all questions (49%) are "how do I model or automate this", 23% are the tool failing or
getting in the way, 18% are about what results mean or where they are, and 8% are about what a rule or a
value should be.

**2. The largest single stage is the run that will not complete.** Errors and crashes are 15% of the
sample; the tag `error` alone has been used 663 times and `severe-error` 179. A third (34%) have no answer.

**3. Unmet hours, sizing and control are the least often answered:** 54% with no answer against a site
average of 27% (13 questions, so the figure is rough). The site's fourth most voted question of all time
asks how people bring unmet hours down.

**4. Inside compliance, people ask what the rule requires, and they get answers.** 72% of the compliance
questions ask what the rule or the value should be, and only 17% have no answer. The commonest topics:
baseline HVAC details such as fan power, pumps, supply air temperature, reheat and controls (19%); which
baseline system, how many, and how it maps to the building (13%); process and unregulated loads, schedules
and occupancy (9%); which edition or exception applies (8%); envelope, window ratio and shading (8%);
generating the baseline automatically, or the tool that does it failing (7%).

**5. The compliance questions most people come to read** are, in order of views: whether the baseline
needs demand-controlled ventilation, what HVAC operating schedule LEED expects, how the energy-recovery
ratio is worked out, how to reduce unmet hours, and whether a baseline can be generated from the proposed
model. These are looked up far more often than they are asked.

**6. Over time** the sample is too small to show a trend; no stage moves by more than the classifier's error.

**7. Software.** OpenStudio (50%) and EnergyPlus (44%) dominate because this is their forum. DesignBuilder,
eQUEST, IES VE, HAP and TRACE appear, but too rarely here to say anything about their users.

## Against our own list

[PAINPOINTS.md](../PAINPOINTS.md) lists 35 problems from one person's experience.

**Confirmed as common**

| Our item | Evidence here |
|---|---|
| 6 The real cause of a run error is several steps earlier | The largest stage; a third unanswered |
| 7 Unmet hours with no findable cause | Least answered group; among the most voted questions on the site |
| 5, 20 Outputs to the calculator; proving a number | "Reading results" is 12% of questions; `output-variable` used 485 times |
| 1 Clause cannot be mapped to an input | 72% of compliance questions ask what the rule or the value should be |
| 2 Baseline built by hand | Automatic baseline generation is among the most viewed; the existing baseline measure failing is a topic of its own |
| 30 No reference for "correct" | A question asking what sanity checks people run is among the most voted |

**Common here and missing from our list (the important part)**

| What | Evidence | What it means for the tool |
|---|---|---|
| **How to represent a particular HVAC system at all** | HVAC modelling is 12% of questions and 36% unanswered; `vrf` 255 uses, `doas` 148, `plant-loop` 217 | Our item 3 covers only sensors. Checks that recognise a wrongly represented system would meet a larger need than any single compliance rule |
| **Equipment efficiency and part-load curves** (rated efficiency against what the model needs, fan energy inside it, where curves come from) | A topic of its own inside compliance, 40% unanswered; `performance-curve` 138 uses; a database of chiller curves is among the most voted | Not on our list at all. A check and a sourced default for baseline efficiencies and curves |
| **Sources for inputs nobody is given**: plug loads, schedules, weather, typical values | Three of the ten most voted questions ask for sources; `weather-file` 260 uses | Our item 19 covers tariff and weather only. Every assumed input needs a named source |
| **Automation**: measures, scripts, EMS, parametric runs | 13% of questions; `openstudio-measure` 906 uses, `ems` 355, `python` 232 | Many users already script. A tool that cannot be driven from a script loses them |
| **Geometry and import** | 10% of questions with the highest median views; `sketchup` 535, `geometry` 409, `gbxml` 81 | Our item 16 is about reading drawings; building and importing geometry is a separate, larger trouble |
| **Version control of models** | Among the most voted questions on the site | Close to our item 17, but about model files, not drawings |
| **Process and unregulated loads in the baseline** (elevators, data rooms, schedules) | 9% of compliance questions | Partly in our checks; not named in the list |

**On our list and almost absent from the forum**

Drawing versions and hearsay (17), owner trade-offs (14), reviewers' comments (21, 22, 24), translation
(23), hours and handover (28, 29), company IT (32), owner and consultant positions (31). The absence says
little: these are not things people post in public.

## What this cannot show

- **A forum over-represents what is hard to look up** and under-represents what merely takes long. It shows
  nothing about where the hours go, how often a problem recurs on one project, or what anyone would pay for.
- **It over-represents beginners and one toolchain.** Unmet Hours is the EnergyPlus and OpenStudio forum;
  consultants using IES VE or eQUEST, and those who never post in English, are barely present.
- **Process problems are invisible**: drawings arriving late, design changes, reviewers, clients.
- **Titles only.** The classifier is right about three times in four. Small shares (below about 5%) and
  small groups are rough.
- **One site.** Until the mailing list, GitHub and LEEDuser are read, "common" means "common on Unmet Hours".

## To confirm by interviewing engineers

| Conclusion that needs confirming | Question to ask |
|---|---|
| Compliance is a small share of modelling trouble | Of the hours on your last LEED model, how many went to building the baseline and documenting, against making the model run? |
| Rule questions are answerable; the cost is finding the answer | When you are unsure what Appendix G requires, where do you look, and how long does it take? |
| Unmet hours and run errors are where people are most alone | Think of the last time a model would not run or would not meet load. How did you find the cause? Who helped? |
| Equipment efficiencies and curves are a hidden source of error | How do you set baseline efficiencies and part-load curves? Has a reviewer questioned them? |
| Missing input sources slow the start | Which inputs do you most often have to assume, and what do you cite? |
| Process problems outweigh technical ones (not visible here) | What made your last project late: the model, the drawings, the design changing, or the review? |
| Willingness to pay (not visible here) | What have you or your firm paid for to make this work faster? What would you pay to never do again? |

## To finish the study

1. Run the collector on a computer with ordinary internet access: all 444 list pages of Unmet Hours, the
   issue trackers of EnergyPlus, OpenStudio and openstudio-standards through the GitHub API, and the
   bldg-sim archive if its robots.txt permits.
2. Classify with the question bodies, not titles alone, and repeat the blind check until agreement passes 85%.
3. Add LEEDuser's public pages, USGBC's published interpretations, and one Chinese-language source.
4. Redo the comparison above with the full counts.
