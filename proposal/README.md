# Community Safety Analytics Prototype

**Developer handover · Proposed Dashboard Improvements for Northumbria Police Business Challenge · Power Apps / Dataverse**

This document records the proposed dashboard improvements developed by Htut Myat Oo in Streamlit and handed over to the system developer. It is a design and analytics reference for adapting the existing Power Apps dashboard, not a specification of the final integrated system.

The calculations, visuals and implementation ideas below are recommendations. Adapt them to the existing Dataverse fields, relationships, permissions and available data. Reuse existing components and screens; all Streamlit prototype data are fictional.

## Dashboard Preview

<div align="center">
  <a href="https://community-safety-analytics.streamlit.app/"><img src="https://img.shields.io/badge/Open%20in%20Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit App"></a>
</div>

| Original Power Apps dashboard | Proposed Streamlit dashboard |
| --- | --- |
| ![Original dashboard with date presets, four KPI cards and ranked bars](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/before/screenshot-1.png) | ![Proposed dashboard with global filters, five KPIs and sector donut with subject ranking](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/overview.png) |

*Screenshots use different reporting periods and demonstration data; compare the dashboard designs rather than the displayed values.*

## 1. Summary of changes

| Existing dashboard | Proposed change |
| --- | --- |
| Date filters and youth toggle | **Improve:** add sector, workstream and reset filters. |
| Four KPI cards | **Improve:** five KPIs with more useful insights. |
| Incidents by sector + Most-involved people | **Merge:** Sectors & top subjects. |
| Hotspot location bars | **Replace:** interactive geographic map. |
| Monthly and weekday charts | **Replace:** one adjustable incident trend chart. |
| Most-connected people + spider diagram | **Merge:** interactive Association map. |
| People and youths KPI cards | **Move:** demographic totals into People & involvement. |
| — | **Add:** education, contextual harm, safeguarding, interventions and case notes. |

Remove redundant standalone cards after consolidating their information. Retain active warning markers and existing detail screens; preserve the existing system developer’s useful components rather than rebuilding them.

## 2. Global filters & KPIs

![Proposed overview showing reporting period, custom dates, sector, workstream and youth filters, five revised KPIs, and sector overview](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/overview.png)

Suggested filters: 28 days, 8/12 weeks, 6/12 months, All time, custom dates, sector and workstream. Default: 12 weeks. Youths only keeps incidents involving youths and restricts person and association counts to youths.

| KPI | Suggested calculation |
| --- | --- |
| Total cases | Distinct cases opened within the period, not active caseload. |
| Top sector | Sector with the highest distinct incident count, across all sectors under the other filters. |
| Associations | Distinct recorded person-to-person pairs in the filtered population; count A–B and B–A once. |
| Top harm indicator | Indicator recorded against the highest number of distinct filtered youths. |
| Active warning markers | Distinct active marker records for the filtered people. |

Align KPI headings and indicate ties for leading categories. Incident totals appear in the donut; people totals appear in People & involvement.

## 3. Incident analytics

| Card | Proposed visual & insight | Calculation / implementation example |
| --- | --- | --- |
| **Sectors & top subjects** | Donut for sector proportions; selectable sector list and top-five subject gallery for precise counts. | Count distinct incidents per sector; percentage = sector count ÷ city-wide total. Use a pie chart with an overlaid circle matching the card background and a central total label. Match button colours to slices. |
| **Hotspots** | Map with larger markers for more incidents; easier to identify geographic concentrations. | Group by site ID. Show incident count, distinct people and adult/youth counts. Use map pins with count labels, or retain clickable location bars if a map is unavailable. |
| **Incident trends** | Line chart for changes over time. | Count distinct incidents by day, week or month (weekly default), including zero-count intervals. Buttons or a dropdown can select intervals; columns are also suitable. |

| Geographic hotspot map | Adjustable incident trend |
| --- | --- |
| ![Proposed geographic hotspot map with count-labelled markers](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/hotspots.png) | ![Proposed weekly incident line chart with adjustable granularity](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/incident-trends.png) |

For the **Top subjects** list, sort by distinct linked incidents. Show each person's name, age colour, all sector counts and involvement-role counts (distinct incidents per role). Keep the donut city-wide; local sector buttons change the ranking only. All sectors restores the city-wide ranking. Keep role filtering in the full detail view rather than the main card.

## 4. Association map

Combine the existing spider diagram and most-connected list. The diagram shows relationships; the list provides exact counts and context.

| Element | Suggested behaviour |
| --- | --- |
| Nodes | One per person. Size and number = total distinct recorded associates in the filtered population. Navy = adult; orange = youth. |
| Lines | Recorded associations only. Label with the number of distinct incidents involving both people; dashed when zero. |
| Top N | Default 20 nodes. Slider (5–50) or Top 5 / 10 / 20 / 30 / 50 buttons. Change visible nodes only, not counts or the ranking. |
| Ranking | All associated people in a scrollable gallery, sorted by distinct associates. Show relationship-type counts and the top two associates by positive shared-incident count. |
| Search | Reuse the existing Power Apps search logic; adapt for name or ID across the full list, including people outside the visible network. |
| Selection | Clicking a node or list row opens person/associate details. Synchronize selection and reveal the selected person's network when outside Top N. |

![Proposed association map with adjustable Top N, edge labels and searchable associate ranking](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/association-map.png)

Extend the existing Node.js-based spider component (TypeScript/JavaScript) for Top N, concise tooltips, dragging and synchronized selection. Pass existing filtered data and return selected person IDs. Use a gallery for search and details where convenient. Remove nested accordions, the incident dropdown and the separate View all button from this card.

Count distinct associates per relationship type; categories may overlap. Shared incidents alone do not establish a recorded association or relationship closeness.

## 5. People, safeguarding & activity

| Card | Visual & purpose | Suggested calculation |
| --- | --- | --- |
| **People & involvement** | Total, adult and youth metrics plus grouped columns to compare involvement roles by age. | Distinct linked people overall and by age; age percentage = age count ÷ total people. Count distinct people per role (suspect, witness, victim, other, unknown). Do not sum role bars to obtain total people. |
| **Education status** | Pie for education distribution among youths. | Count each youth once by primary recorded status; missing or conflicting status = Unknown. |
| **Contextual harm** | Horizontal bars for long indicator labels. | Distinct youths per recorded harm indicator. |
| **Safeguarding assessments** | Horizontal bars to compare recorded safeguarding measures. | Distinct youths per category, e.g. exploitation notifications, PREM, disruption plans, current/previous NRM. |
| **Intervention activity** | Horizontal bars to compare actions. | Distinct action IDs by type and action date. |
| **Case notes by agency** | Columns to compare recorded agency contributions. | Distinct note IDs by author agency and creation date, including notes on older cases. |

![Proposed people, education, contextual harm and safeguarding cards](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/people%26safeguarding-charts.png)

![Proposed intervention activity and case notes by agency](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/interventions%26activity-charts.png)

Reuse the existing bar galleries or native charts. Use actual Dataverse choice values. Harm, role and safeguarding categories may overlap. Action and note counts show activity, not outcomes or agency performance.

## 6. Reuse existing screens

| Dashboard interaction | Suggested destination |
| --- | --- |
| View all subjects & incidents | Existing subject/incident list with sector and role filtering. |
| Click hotspot marker | **Existing Incident List by Sector screen**, passing the marker's sector and site if supported. |
| Select person / associate | Existing person details or associates screen. |
| Select shared-incident count | Incident list filtered to incidents involving both people. |
| Select supporting record | Existing record details screen. |

Pass relevant IDs and filters; preserve selections on return. No need to recreate the prototype dialogs.

## 7. Calculation notes

- Use distinct IDs rather than counting duplicate relationship rows.
- Use each record's own date for incidents, cases, interventions and notes; notes follow their linked case's sector/workstream.
- Associations, education, harm, safeguarding and active markers describe recorded snapshots for the filtered people unless history is available.
- Confirm definitions and missing fields against the existing data; show unknown separately from zero. Respect agency access permissions when retrieving and displaying records.
- Keep consistent sector and adult/youth colours. Adjust the layout and controls as needed.

## 8. Suggested implementation checks

- Map suggested calculations and labels to the actual Dataverse tables and choice values.
- Verify filter scope, distinct counts, zero/unknown handling and drill-through destinations against test records.
- Confirm chart readability, permission-aware data visibility and navigation in Power Apps.

The running Streamlit reference and its local setup instructions are in the [main README](../README.md#installation--setup). The later Power Apps implementation may use different chart types or layouts where platform constraints make these more appropriate.
