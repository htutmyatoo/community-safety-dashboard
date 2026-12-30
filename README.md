# Community Safety Analytics

**Dashboard Analytics & Visualisation · Northumbria Police Business Challenge · University of Sunderland**

An interactive multi-agency analytics dashboard prototype built with Streamlit for youth peer-group mapping, incident analysis and safeguarding insights. Developed as an analytical and design reference for enhancing the existing Youth Disorder Mapping system in Power Apps.

> [!NOTE]
> The Streamlit prototype uses fictional data. Power Apps screenshots show the development/test system, not operational police intelligence. Reporting periods and values differ between screenshots.

## Project Context

The client needed a shared information system to support youth peer-group mapping, analysis of youth disorder and inter-agency safeguarding. The existing dashboard was functional, but several visualisations were repetitive, some metrics lacked analytical context, and geographical and temporal patterns were difficult to explore together.

My objective was to improve **how information is organised, calculated and communicated**, while retaining the useful work already developed by the team.

## My Role and Contribution

| Responsibility | My contribution |
| --- | --- |
| Requirements & analytical review | Evaluated the original dashboard against client requirements and likely user tasks; identified redundant metrics and chart readability issues. |
| Data modelling & analytics | Built a reproducible fictional relational dataset and aggregation logic for cases, incidents, people, roles, associations, safeguarding and agency activity. |
| Data visualisation & UX | Designed global filters, five KPIs, sector exploration, geographical hotspots, adjustable trends, a clearer peer-network view and additional analytical cards. |
| Prototype engineering | Developed and deployed the interactive Streamlit reference using Python, pandas, Plotly and an HTML/JavaScript association component. |
| Handover & collaboration | Shared and refined the prototype with the team and client representative; prepared technical handover for the system developer. |
| Implementation review | Reviewed the integrated Power Apps dashboard, including developer-added charts, and identified layout/readability improvements for future refinement. |

**Ownership:** I developed the Streamlit prototype and its analytical design, calculation examples and handover. The computing team built the original Power Apps system, including the system developer’s existing spider diagram. The system developer adapted my recommendations into the integrated dashboard; my role there was design handover and implementation review, not Power Apps development. 

**Related contribution:** [Youth Disorder Mapping — ETL Pipeline](https://github.com/htutmyatoo/ydm-etl-pipeline) — the data integration backend for the same multi-agency system.

## Dashboard Design and Implementation [![License](https://img.shields.io/badge/Open%20in%20Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://community-safety-analytics.streamlit.app/)

For the full proposal, calculation rules, chart specifications and integration recommendations, see the [Developer Handover](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/proposal/README.md).

### Overview and global filters

| Original dashboard (Power Apps) | Proposed prototype (Streamlit) | Integrated dashboard (Power Apps) |
| --- | --- | --- |
| ![Original overview with date filters, four KPIs and ranked bars](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/before/screenshot-1.png)<br>Four KPI cards and independent sector and subject rankings. | ![Proposed overview with global filters, five KPIs, sector donut and subject ranking](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/overview.png)<br>Five decision-oriented KPIs, global filters and linked sector/subject exploration. | ![Integrated Power Apps overview with five KPIs and sector donut](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/overview.png)<br>Five revised KPIs, global controls and a dedicated overview tab. |

### Hotspots and trends - **Geographical hotspots**

| Original dashboard (Power Apps) | Proposed prototype (Streamlit) | Integrated dashboard (Power Apps) |
| --- | --- | --- |
| ![Original overview with ranked hotspot location bars](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/before/screenshot-1.png)<br>Ranked location bars without a geographic view. | ![Proposed geographical bubble map](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/hotspots.png)<br>Geographical map with count-labelled markers. | ![Integrated expanded hotspot map](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/maximize/hotspots-map-card.png)<br>Interactive map with a complementary [ranked list](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/after/maximize/hotspots-list-card.png). See [Combined Hotspots & Trends tab.](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/after/hotspots%26trends_1.png) |

### Hotspots and trends - **Incident trends**

| Original dashboard (Power Apps) | Proposed prototype (Streamlit) | Integrated dashboard (Power Apps) |
| --- | --- | --- |
| ![Original dashboard containing monthly and weekday incident bars](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/before/screenshot-2.png)<br>Separate fixed monthly and weekday charts. | ![Proposed adjustable incident line chart](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/incident-trends.png)<br>One adjustable line chart for time-series exploration. | ![Integrated expanded weekly incident column chart](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/maximize/incident-trend-card.png)<br>Adjustable time aggregation implemented as columns. See [Combined Hotspots & Trends tab.](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/after/hotspots%26trends_1.png) |



### Network and associates

| Original dashboard (Power Apps) | Proposed prototype (Streamlit) | Integrated dashboard (Power Apps) |
| --- | --- | --- |
| ![Original association map with up to sixty people](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/before/screenshot-2.png)<br>Dense spider diagram and a separate most-connected ranking. | ![Proposed association graph and searchable ranking](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/association-map.png)<br>Adjustable Top N, labelled shared-incident edges and searchable ranking. | ![Integrated association map and most-associated ranking](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/network%26associates.png)<br>Top N control, adult/youth colours, edge weights and searchable ranking. |

### People and safeguarding

| Original dashboard (Power Apps) | Proposed prototype (Streamlit) | Integrated dashboard (Power Apps) |
| --- | --- | --- |
| ![Original overview showing People involved and Youths involved KPI cards](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/before/screenshot-1.png)<br>People and youths shown as KPI totals; no dedicated education, contextual harm or safeguarding cards shown. | ![Proposed people and involvement, education, contextual harm and safeguarding cards](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/people%26safeguarding-charts.png)<br>Population breakdown, grouped role comparisons, education distribution and safeguarding indicators. | ![Integrated people and involvement and education cards](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/people%26safeguarding_1.png)<br>![Integrated contextual harm and safeguarding assessments](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/people%26safeguarding_2.png)<br>All four proposed analytical cards adapted to available Dataverse choices. |

### Interventions and activity

| Original dashboard (Power Apps) | Proposed prototype (Streamlit) | Integrated dashboard (Power Apps) |
| --- | --- | --- |
| *Not present in the original dashboard yet.* | ![Proposed intervention activity and agency case notes](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/proposal/interventions%26activity-charts.png)<br>Action frequencies and case-note activity by agency. | ![Integrated intervention activity and case notes by agency](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/interventions%26activity_1.png)<br>Horizontal action bars and agency columns. |

## Analytical Design Decisions

| Area | Visualisation rationale |
| --- | --- |
| Overview | Donut chart shows sector proportions; a linked ranking provides precise subject counts. |
| Hotspots & trends | A geographic map adds spatial context; adjustable time-series charts expose changes across reporting periods. |
| Network & associates | The network graph reveals recorded relationships; Top N and a searchable ranking reduce visual density. |
| People & safeguarding | Grouped columns compare age groups by role; a pie chart shows education proportions; horizontal bars accommodate longer safeguarding labels. |
| Interventions & activity | Horizontal and vertical bar charts communicate action frequencies and agency case-note activity, not effectiveness or agency performance. |

## Additional Visualisations by the System Developer

These three visualisations were **not part of my Streamlit proposal**. The system developer introduced them in Power Apps; I reviewed and accepted their functionality and interactions during the final review.

| Added visual | Purpose | Integrated dashboard |
| --- | --- | --- |
| When incidents happen | Weekday × hour heatmap with selectable cells, supporting incident records and a period comparison. | ![Integrated weekday and hour heatmap](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/maximize/incident-heatmap-card.png)<br>[View in dashboard](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/after/hotspots%26trends_2.png) |
| Youths linked to adults | Two-sided association visual with marker filters, ranking controls and person details for safeguarding review. | ![Integrated youth-to-adult association visual](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/people%26safeguarding_3.png) |
| Escalating subjects | Slope chart comparing involvement counts in the selected period and the preceding period of equal length. | ![Integrated escalating subjects chart and incident detail panel](https://raw.githubusercontent.com/htutmyatoo/community-safety-dashboard/main/after/interventions%26activity_2.png) |

**Review outcome:** I recommended layout-only improvements, including larger labels and legends, reduced line overlap, clearer node/label spacing and fuller use of card width when no person is selected. With the deadline approaching, the chart types and interactions were retained; these readability refinements remained future work rather than delaying the delivery.

## Analytics Architecture

```mermaid
flowchart LR
    A["Fictional relational data<br/>data.py"] --> B["Date, sector, workstream<br/>and age filters"]
    B --> C["Distinct-ID aggregations<br/>and relationship calculations"]
    C --> D["Plotly charts + KPI cards"]
    C --> E["HTML / JavaScript<br/>association map"]
    D --> F["Streamlit dashboard"]
    E --> F
```

The standalone prototype generates and analyses synthetic data; it does not connect to Dataverse.

## Repository

| Component | Purpose | Source / Location |
| --- | --- | --- |
| Dashboard application | Streamlit interface, filters, KPIs and interactive views | [app.py](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/app.py) |
| Data and analytics | Synthetic relational dataset, filtering and aggregate calculations | [data.py](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/data.py) |
| Visualisation | Plotly chart implementations | [charts.py](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/charts.py) |
| Association network | Graph construction and interactive HTML/JavaScript rendering | [association.py](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/association.py), [association.html](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/association.html) |
| Subject and population summary | Ranked subjects and population metrics | [subject_list.py](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/subject_list.py) |
| Dependencies | Python package requirements | [requirements.txt](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/requirements.txt) |
| Developer handover | Detailed proposed analytics, calculations and Power Apps integration guidance | [proposal/README.md](https://github.com/htutmyatoo/community-safety-dashboard/blob/main/proposal/README.md) |

## Outcome

The core analytical design was adapted into the team's Power Apps dashboard. The system developer organised it into **Overview, Hotspots & Trends, Network & Associates, People & Safeguarding, and Interventions & Activity**, retaining Power Apps features and incorporating additional visualisations.

```mermaid
flowchart LR
    A["Original dashboard<br/>Computing team"] --> B["Analytical review<br/>Htut Myat Oo"]
    B --> C["Streamlit prototype<br/>Htut Myat Oo"]
    C --> D["Technical handover<br/>Htut Myat Oo"]
    D --> E["Power Apps integration<br/>System developer"]
    E --> F["Implementation review<br/>Htut Myat Oo"]
```

**Project outcome:** The broader multi-agency solution bridges data across **3 partner agencies**, enabling an estimated **30% shorter analysis time** compared with the previous workflow.

## Installation & Setup

**Technology stack:** `Python` · `Streamlit` · `pandas` · `NumPy` · `Plotly` · `NetworkX` · `HTML/CSS/JavaScript`

> [!NOTE]
> Python 3.11 is recommended. The application generates its own fictional dataset, so no database, API keys or private datasets are required. Internet access may be needed to load the map tiles.

**1. Clone the repository**

```bash
git clone https://github.com/htutmyatoo/community-safety-dashboard.git
cd community-safety-dashboard
```

**2. Create a virtual environment**

```bash
python -m venv .venv
```

**3. Activate the virtual environment**

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

**4. Install dependencies**

```bash
python -m pip install -r requirements.txt
```

**5. Run the application**

```bash
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal (typically `http://localhost:8501`).
