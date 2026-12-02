# Community Safety Analytics

**Proposed dashboard improvements · Northumbria Police · Power Apps**

Use my dashboard as a design and analytics reference for improving the existing application. The calculations, visuals and implementation ideas below are examples, not mandatory specifications. Adapt the UI and logic to the existing Dataverse fields, relationships and available data. Reuse existing components and screens; the prototype data are fictional.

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

Remove the redundant standalone cards after merging their information. Retain active warning markers and existing detail screens.

## 2. Global filters & KPIs

Suggested filters: 28 days, 8/12 weeks, 6/12 months, All, custom dates, sector and workstream. Default: 12 weeks. Youths only keeps incidents involving youths and restricts person and association counts to youths.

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
- Confirm definitions and missing fields against the existing data; show unknown separately from zero.
- Keep consistent sector and adult/youth colours. Adjust the layout and controls as needed.

---

Northumbria Police Dashboard Prototype © Htut Myat Oo 2026.