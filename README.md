# 6 of 26 device trials naming the Yale tic scale also name quality of life

Prepared for Neupulse by Rounak Das, 16 December 2026

Across 54 device or behavioural trials, 17 specify a quality of life measure alongside the primary tic scale. The split is 6 of 26 device trials and 11 of 28 behavioural trials. The schedules below show where to check whether participants reported daily impact at the same visit as tic severity.

## Data and checks

Pulled on 16 December 2026.

- [ClinicalTrials.gov structured records](https://clinicaltrials.gov/api/v2/studies?query.term=AREA%5BStudyType%5DINTERVENTIONAL&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Tourette+Syndrome+OR+Tic+Disorder)

The search covers interventional Tourette and tic disorder records listing the Yale Global Tic Severity Scale (YGTSS) as a primary outcome. A device or behavioural intervention is required and any drug or biological arm excludes the study. A study with both types is counted under device. Primary and secondary outcome names were checked for quality of life, QoL, EQ-5D, EuroQol, PedsQL and KIDSCREEN.

Three points for an explicit quality of life measure, one for a device arm and one further point for a device study naming transcutaneous, transcranial, median nerve or non-invasive stimulation in its title, condition or intervention. Trial ID breaks ties.

A missing name can reflect how the study was registered. Scales, time origins, interventions and populations differ. The device group includes implanted devices. This checks evaluation design only and makes no comparison of benefit. The CSV includes the original scale names.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
