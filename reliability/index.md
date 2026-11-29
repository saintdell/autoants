> Plain-text version of https://autoants.com/reliability/ (What broke this month · autoants), made from that page. If the two ever differ, the page is right.

# What broke in our AI this month: November 2026

We run dozens of automated jobs for autoants. AI tools are good, but they still misfire, stall, and sometimes report work they didn't do. Every morning at 9 a check asks each job for proof it did its work, not just that it ran. Here is everything that check caught this month, and what happened next.

**7 problems caught, 5 no longer flagged, 1 still open on 2026-11-29, 1 our own check got wrong.**

| What | What went wrong | First flagged | Last flagged | Days flagged | Status |
|---|---|---|---|---|---|
| the email reply sorter | hit an error and stopped | 2026-11-01 | 2026-11-10 | 2 | no flag since 2026-11-10 |
| the second-opinion relay between AI tools | failed to deliver one batch | 2026-11-04 | 2026-11-05 | 2 | no flag since 2026-11-05 |
| a public-records lead finder | found no new results for several runs in a row | 2026-11-05 | 2026-11-29 | 14 | open |
| a software-trend tracker | crashed on its nightly run | 2026-11-08 | 2026-11-18 | 6 | no flag since 2026-11-18 |
| the New Orleans permit data pull | went 9 days without fresh permits | 2026-11-08 | 2026-11-08 | 1 | no flag since 2026-11-08 |
| the overnight research digest | paused itself because its AI login expired | 2026-11-13 | 2026-11-17 | 5 | no flag since 2026-11-17 |
| the new-business licence feed | crashed on its nightly run | 2026-11-18 | 2026-11-29 | 12 | a real crash, fixed on 2026-11-24; the job ran fine on 11-27, but our check kept reading the old crash in its log through 11-29. We fixed the check that day so it reads only the latest run. |

## What we learned

- A job that runs without errors can still do nothing. The check looks for the work itself: a fresh file, a count that isn't zero, a line that says done.
- Logins expire. When an AI tool's login lapsed, the digest paused itself and held its work instead of guessing, and the 9 a.m. check told us the same morning.
- Nothing a customer sees goes out without a person approving it, so none of these reached a customer.

_Generated 2026-11-29 from our own monitoring log. Every row is one alert from the 9 a.m. check._
