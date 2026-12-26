The app already had a plan for each day, with its own planner. This plan added a second record for the same day, with its own page and its own model prompt. A person could confirm tomorrow's plan there and still find nothing on tomorrow's agenda.

The project's own words later: https://github.com/matthiasn/lotti/blob/12323aeb31f123368d2506ba6f40fd9e3ba69d26/docs/adr/0181-each-days-plan-is-a-chat-with-its-planner.md

> A plan confirmed there was not on the
>   day: nothing landed on the agenda.

Where it could be seen that day: The plan says "It must end in a confirmed plan for the next day" and "The plan is one synced register per planned day, and the session's state is in it". The file `knowledge/features/daily_os_next/evening-plan.md` in the same commit says it uses the same day key as the day plan.
