# Observation schedule replay

The explorer compares one synthetic severity trajectory under the selected policy and the sparse reference. Replay shows when each policy samples it. Choose the routine-dense preset to see how many more marks accumulate on the same hourly scale. The study results remain readable independently of the replay.

| Beat | Trigger | Still frame |
| --- | --- | --- |
| Context | Open the dashboard or change the policy | Full paired schedules with the same severity curve, onset marker, and time scale |
| Transformation | Activate Play, Step, or the Replay hour slider | Both tracks show measurements through the same chosen hour. The short cursor identifies that hour. |
| Resolution | Reach the last hour | All measurement marks are visible again. Full totals and exact measurement hours are available for reference. |

Each frame is a **simulated dataset** view. The trajectory comes from the example cohort embedded by `src/vitalshift/study.py`. The browser uses the existing seeded observation draw and the same random variates for both policies. Marks belong to whole simulated hours. The chart uses hard cuts at 120 ms per hour, or 5.64 s from hour 0 to hour 47 in the default study. This display timing is a design choice.

Play starts at hour 0 from the full view and resumes from the current hour after a pause. Step stops playback and advances one hour. Reset returns to hour 0. Scrubbing stops playback and shows the selected hour immediately. A new policy or draw restores the complete schedules. Scrolling the SVG out of view or hiding the tab pauses the clock. A redraw clears the old clock and observer.

The default and reduced-motion views start on the full schedules. Reduced motion disables automatic playback and leaves each manually selected frame still. Native controls support touch and keyboard. The slider reports the simulated hour and visible count for each track to assistive technology. The Measurement hours disclosure lists the complete draw by signal. There is no sound.

The replay reuses the inline SVG. One clock changes only the two cursors, the marks crossing the selected hour, and the control readout. It needs no animation library, continuous interpolation, or benchmark counter. Forecast and model-result animation were rejected because the study only supplies aggregate statistics for those views.
