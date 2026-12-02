"""Run: streamlit run app.py"""
from html import escape
import pandas as pd
import streamlit as st
from data import involvement_options, role_scope, involvement_rows, subject_sector_data, age_counts, top_categories, harm_counts, sector_counts, END, START, SECTORS, WORKSTREAMS, generate, filter_data, metrics, network_data, person_sector, association_count, case_count, COLORS, sector_selection, sector_subjects, sector_incident_records
from charts import involvement_by_type, donut, trend, hotspot, intervention_activity, contextual_harm, education_status, safeguarding_assessments, case_notes_by_agency
from association import peer_payload, graph_html
from subject_list import subject_list_html, people_summary_html
import streamlit.components.v1 as components

ABOUT_TEXT = (
    '**Community Safety Analytics** is a student dashboard prototype developed for the '
    'University of Sunderland’s Northumbria Police Business Challenge. It demonstrates '
    'multi-agency youth peer-group mapping, incident and hotspot analysis, and safeguarding '
    'insights to support diversion and identification of vulnerability and exploitation risk. '
    'All data are fictional. Not for operational use.'
)

st.set_page_config(
    page_title='Community Safety | Analytics', page_icon='📊', layout='wide',
    initial_sidebar_state='collapsed',
    menu_items={'Get help': 'https://docs.streamlit.io/',
                'Report a bug': 'https://github.com/streamlit/streamlit/issues/new/choose',
                'About': ABOUT_TEXT},
)
st.markdown('''<style>
/* Inherit Streamlit's native appearance; no theme detection or overrides. */
:root {--dash-card:var(--st-secondary-background-color,color-mix(in srgb,currentColor 3%,transparent));--dash-border:var(--st-border-color,color-mix(in srgb,currentColor 17%,transparent));--dash-divider:color-mix(in srgb,currentColor 12%,transparent);--dash-text:var(--st-text-color,currentColor);--dash-muted:color-mix(in srgb,currentColor 76%,transparent);--dash-adult:var(--dash-text);--dash-youth:color-mix(in srgb,#B65A16 72%,currentColor);--dash-teal:color-mix(in srgb,#0F766E 65%,currentColor);--dash-red:color-mix(in srgb,#B91C1C 72%,currentColor);--dash-shadow:0 2px 5px rgba(0,0,0,.08);}
[data-testid="stHeader"] {height:72px;min-height:72px;align-items:center;box-sizing:border-box;border-bottom:1px solid var(--dash-border);}
[data-testid="stHeader"] [data-testid="stToolbar"] {align-self:center;}
.block-container {max-width:1500px;padding:80px 1.5rem 1.5rem;}
/* Static branding inside the native header; its controls stay native. */
.dashboard-brand {position:absolute;left:24px;right:160px;top:50%;transform:translateY(-50%);display:flex;align-items:center;gap:11px;color:var(--dash-text);pointer-events:none;box-sizing:border-box;}
.dashboard-brand-icon {width:36px;height:36px;flex:0 0 36px;border-radius:8px;background:#183B63;color:#fff;display:grid;place-items:center;}
.dashboard-brand-icon svg {width:23px;height:23px;display:block;}
.dashboard-brand-copy {min-width:0;}
.dashboard-brand h1 {margin:0;padding:0;font-size:1.13rem;line-height:1.23;font-weight:650;letter-spacing:-.02em;color:var(--dash-text);overflow-wrap:anywhere;}
.dashboard-subtitle {margin-top:2px;font-size:.76rem;color:var(--dash-muted);line-height:1.3;}
[data-testid="stHeader"] :is([data-testid="stAppDeployButton"],.stDeployButton) {display:none!important;}


/* Compact dashboard spacing, scoped to the main page (not the details dialog). */
.block-container [data-testid="stVerticalBlock"] {gap:.5rem;}
.block-container h3 {font-size:1.35rem;line-height:1.25;padding:.2rem 0;}
.block-container [data-testid="stHorizontalBlock"] {gap:.5rem;}
/* Explicit card keys also support Streamlit versions without the old wrapper. */
:is(.st-key-filter_card,.st-key-sector_overview,.st-key-hotspots_card,.st-key-trend_card,.st-key-association_card,.st-key-population_card,.st-key-education_card,.st-key-harm_card,.st-key-safeguarding_card,.st-key-intervention_card,.st-key-agency_card) {background:var(--dash-card);border:1px solid var(--dash-border);border-radius:16px;}
.st-key-dashboard_brand_mount {height:0!important;min-height:0!important;overflow:hidden;}

/* All five KPIs share the same label baseline, value slot, inset and height. */
.dashboard-kpi {position:relative;box-sizing:border-box;height:124px;background:var(--dash-card);border:1px solid var(--dash-border);border-radius:14px;padding:15px 14px 12px 24px;box-shadow:var(--dash-shadow);display:grid;grid-template-rows:34px 1fr;gap:5px;min-width:0;}
.dashboard-kpi::before {content:"";position:absolute;left:0;top:18%;bottom:18%;width:5px;background:var(--kpi-accent);}
.kpi-label {display:flex;align-items:flex-start;gap:6px;color:var(--dash-muted);font-size:.79rem;font-weight:700;text-transform:uppercase;line-height:1.2;}
.kpi-help {display:inline-flex;align-items:center;justify-content:center;flex:0 0 15px;width:15px;height:15px;border:1px solid currentColor;border-radius:50%;font-size:10px;cursor:help;}
.kpi-body {display:flex;flex-direction:column;gap:4px;min-width:0;}
.kpi-value {font-weight:650;font-size:clamp(1.82rem,3vw,2.65rem);line-height:1.12;color:var(--kpi-accent);overflow-wrap:anywhere;}
.kpi-value.is-text {font-size:clamp(1.02rem,1.55vw,1.42rem);line-height:1.2;}
.kpi-tie {font-size:.75rem;color:var(--dash-muted);line-height:1.15;}
.st-key-kpi_0,.st-key-kpi_1 {--kpi-accent:var(--dash-adult);}
.st-key-kpi_2,.st-key-kpi_3 {--kpi-accent:var(--dash-teal);}
.st-key-kpi_4 {--kpi-accent:var(--dash-red);}
.st-key-sector_details_cta button:not(:disabled) {background:#183B63;border-color:#183B63;color:white;}
.st-key-sector_details_cta button:not(:disabled):hover {background:#244D78;border-color:#244D78;color:white;}
.st-key-sector_details_cta button:not(:disabled) p {color:white;}
h1,h2,h3 {letter-spacing:-.035em;color:var(--dash-text);}
.dot {height:9px;width:9px;border-radius:50%;display:inline-block;flex-shrink:0;}
/* Native Streamlit buttons serve as a selectable sector legend. */
.st-key-sector_legend button {justify-content:flex-start;text-align:left;min-height:34px;color:var(--dash-text);background:var(--dash-card);border-color:var(--dash-border);}
.st-key-sector_legend button[kind="primary"],.st-key-sector_legend button[data-testid="stBaseButton-primary"] {background:color-mix(in srgb,var(--sector-color) 20%,var(--dash-card));border:2px solid var(--sector-color);color:var(--dash-text);}
.st-key-sector_legend button:hover {border-color:var(--sector-color);color:var(--dash-text);background:color-mix(in srgb,var(--sector-color) 12%,var(--dash-card));}
.st-key-sector_legend button:focus-visible {outline:2px solid var(--sector-color);outline-offset:2px;}
.st-key-sector_legend button::before {content:"";height:9px;width:9px;border-radius:50%;flex:0 0 9px;background:var(--sector-color,#2457A6);}
.st-key-sector_choice_all button {--sector-color:var(--dash-text);}
.st-key-sector_legend button p {font-size:.82rem;text-align:left;}
/* Compact subject preview, with visible age and sector-level incident counts. */
.subject-list {display:flex;flex-direction:column;gap:0;width:100%;font-family:inherit;box-sizing:border-box;padding:2px 0 10px;min-width:0;}
.subject-list-head {display:flex;justify-content:space-between;gap:8px;color:var(--dash-muted);font-size:.74rem;padding:0 7px 1px;}
.subject-row {display:flex;align-items:center;gap:9px;min-height:58px;padding:8px 5px;background:var(--dash-card);border:0;border-bottom:1px solid var(--dash-divider);box-sizing:border-box;}
.subject-row:last-child {border-bottom:0;}
.subject-accent {width:3px;align-self:stretch;min-height:29px;flex:0 0 3px;background:var(--subject-accent);border-radius:2px;}
.subject-main {min-width:0;flex:1;}
.subject-name {font-size:.91rem;font-weight:600;color:var(--subject-text,var(--subject-accent));line-height:1.25;overflow-wrap:anywhere;}
.subject-meta {font-size:.75rem;line-height:1.4;color:var(--dash-muted);overflow-wrap:anywhere;}
.subject-count {flex:0 0 auto;font-size:1.32rem;font-weight:650;color:var(--subject-text,var(--subject-accent));min-width:25px;text-align:right;font-variant-numeric:tabular-nums;}
.population-summary {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;padding:14px 4px 10px;width:100%;box-sizing:border-box;}
.population-summary > div {min-width:0;}
.population-summary > div:nth-child(2) {text-align:center;}
.population-summary > div:last-child {text-align:right;}
.population-summary .label {color:var(--dash-muted);font-size:.78rem;line-height:1.2;}
.population-summary .value {font-size:1.65rem;font-weight:650;line-height:1.2;}
.population-summary .share {font-size:.76rem;color:var(--dash-muted);}
/* Keep custom HTML in normal document flow; the native CTA follows it. */
.st-key-sector_subjects [data-testid="stVerticalBlock"] {gap:.6rem;}
.st-key-sector_subjects [data-testid="stHtml"] {min-width:0;}
.st-key-sector_details_cta {margin-top:2px;}
.st-key-association_card [data-testid="stVerticalBlock"] {gap:.7rem;}
.st-key-association_card h3 {padding-bottom:.3rem;}
@media(max-width:1000px){
  .st-key-sector_overview [data-testid="stHorizontalBlock"] {flex-wrap:wrap;}
  .st-key-sector_overview [data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"],[data-testid="column"]) {flex:1 1 45% !important;width:auto !important;min-width:0 !important;}
  .st-key-sector_overview [data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"],[data-testid="column"]):last-child {flex:1 1 100% !important;}
}
@media(max-width:650px){
  .st-key-sector_overview [data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"],[data-testid="column"]) {flex:1 1 100% !important;}
}
[data-testid="stHeadingWithActionElements"] {padding:4px 2px 2px 2px;}
.stButton button {border-radius:9px;} [data-testid="stDataFrame"] {border-radius:8px;}
@media(max-width:1050px){
  .st-key-people_row [data-testid="stHorizontalBlock"]{flex-wrap:wrap;}
  .st-key-people_row [data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"],[data-testid="column"]){flex:1 1 45% !important;width:auto !important;min-width:0 !important;}
}
@media(max-width:650px){
  .st-key-people_row [data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"],[data-testid="column"]){flex:1 1 100% !important;}
}
@media(max-width:1100px){.dashboard-kpi{height:138px;padding-left:17px;padding-right:10px;}.kpi-value.is-text{font-size:1.04rem;}}
@media(max-width:650px){.block-container{padding:88px .8rem 1.5rem;} [data-testid="stHeader"]{height:80px;min-height:80px;} .dashboard-brand{left:12px;right:120px;gap:8px;} .dashboard-brand-icon{width:30px;height:30px;flex-basis:30px;} .dashboard-brand-icon svg{width:19px;height:19px;} .dashboard-brand h1{font-size:.98rem;} .dashboard-kpi{height:132px;}}
@media(max-width:400px){.dashboard-brand-icon{display:none;} .dashboard-brand{gap:6px;} .dashboard-brand h1{font-size:.88rem;}}
.dashboard-footer {text-align:center;color:var(--dash-muted);font-size:.78rem;line-height:1.5;border-top:1px solid var(--dash-border);padding:16px 8px 7px;margin-top:10px;}

</style>''',unsafe_allow_html=True)

st.markdown('<style>' + ''.join(f'.st-key-sector_choice_{i} button {{ --sector-color:{COLORS[name]}; }}' for i,name in enumerate(SECTORS)) + '</style>', unsafe_allow_html=True)

# Trusted static markup, mounted once by a branding-only component.
_TOOLBAR_BRAND = '''<div class="dashboard-brand" id="dashboard-toolbar-brand">
    <div class="dashboard-brand-icon" aria-hidden="true">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 22c5-2.5 8-5.5 8-11V5l-8-3-8 3v6c0 5.5 3 8.5 8 11Z"/>
        <path d="m8.5 12 2.5 2.5 4.5-5"/>
      </svg>
    </div>
    <div class="dashboard-brand-copy">
      <h1>Community Safety Analytics</h1>
      <div class="dashboard-subtitle">Multi-agency dashboard</div>
    </div>
</div>'''

# Streamlit has no public native-header branding slot. This component only
# mounts the static brand; it never reads or writes theme or session state.
_brand_component = st.components.v2.component(
    "dashboard_header_brand",
    html='<span aria-hidden="true"></span>',
    js="""export default function ({data}) {
      const header = document.querySelector('[data-testid="stHeader"]');
      if (!header || !data?.toolbar_brand) return;
      const template = document.createElement('template');
      template.innerHTML = data.toolbar_brand.trim();
      const brand = template.content.firstElementChild;
      if (!brand) return;
      header.querySelector('#dashboard-toolbar-brand')?.remove();
      header.appendChild(brand);
      return () => brand.remove();
    }""",
)
with st.container(key='dashboard_brand_mount'):
    _brand_component(key='header_brand', data={'toolbar_brand': _TOOLBAR_BRAND}, height=1)

@st.cache_data(show_spinner=False)
def load_mock():
    return generate()

# Bounded caches avoid rebuilding the same filtered data/network during reruns.
@st.cache_data(show_spinner=False, max_entries=12)
def cached_filter(raw, start, end, sector, workstream, youth):
    return filter_data(raw, start, end, sector, workstream, youth)

@st.cache_data(show_spinner=False, max_entries=12)
def cached_peer_html(filtered):
    return graph_html(peer_payload(filtered))

raw=load_mock()
PRESETS={'28 days':28,'8 weeks':56,'12 weeks':84,'6 months':None,'12 months':None,'All time':None,'Custom':None}

def default_range(preset):
    if preset=='6 months': return max(START, END-pd.DateOffset(months=6)+pd.Timedelta(days=1)),END
    if preset=='12 months': return max(START,END-pd.DateOffset(months=12)+pd.Timedelta(days=1)),END
    if preset=='All time': return START,END
    return END-pd.Timedelta(days=PRESETS.get(preset,84)-1),END


def set_preset():
    if st.session_state.preset!='Custom':
        a,b=default_range(st.session_state.preset)
        st.session_state.date_range=(a.date(),b.date())


def reset_filters():
    st.session_state.preset='12 weeks'
    st.session_state.sector='All sectors'
    st.session_state.workstream='All workstreams'
    st.session_state.youth=False
    st.session_state.local_sector=None
    st.session_state.detail_role='All types'
    set_preset()

if 'preset' not in st.session_state: reset_filters()
with st.container(border=True,key='filter_card'):
    cols=st.columns([1.1,1.75,1.4,1.35,1,1.05],gap='small',vertical_alignment='bottom')
    with cols[0]: st.selectbox('Reporting period',list(PRESETS),key='preset',on_change=set_preset)
    with cols[1]:
        dates=st.date_input('Date range',key='date_range',min_value=START.date(),max_value=END.date(),disabled=st.session_state.preset!='Custom')
    with cols[2]: st.selectbox('Sector',['All sectors',*SECTORS],key='sector')
    with cols[3]: st.selectbox('Workstream',['All workstreams',*WORKSTREAMS],key='workstream')
    with cols[4]: st.toggle('Youths only',key='youth',help='Retains incidents involving at least one fictional youth; person and relationship metrics are restricted to youths.')
    with cols[5]: st.button('Reset filters',on_click=reset_filters,use_container_width=True)

if not isinstance(dates,(list,tuple)) or len(dates)!=2:
    st.info('Select both start and end dates.');st.stop()
start,end=map(pd.Timestamp,dates)
filtered=cached_filter(raw,start,end,st.session_state.sector,st.session_state.workstream,st.session_state.youth)
counts=metrics(filtered)
# Preserve the city-wide comparison in the sector card, while all other
# analytics continue to use the globally selected sector.
sector_context = filtered if st.session_state.sector == 'All sectors' else cached_filter(
    raw, start, end, 'All sectors', st.session_state.workstream, st.session_state.youth)
# The top sector mirrors the all-sector donut, even with a global sector selected.
harm_leaders, harm_max = top_categories(harm_counts(filtered))
sector_leaders, sector_max = top_categories(sector_counts(sector_context))


def dashboard_metric(label, value, explanation, *, textual=False, tie=''):
    """One shared layout for text and numerical values, with accessible help."""
    safe_help = escape(explanation, quote=True)
    cls = ' is-text' if textual else ''
    st.html(f'<div class="dashboard-kpi" aria-label="{escape(label, quote=True)}: {escape(str(value), quote=True)}">'
            f'<div class="kpi-label"><span>{escape(label)}</span><span class="kpi-help" tabindex="0" title="{safe_help}" aria-label="{safe_help}">?</span></div>'
            f'<div class="kpi-body"><div class="kpi-value{cls}">{escape(str(value))}</div>'
            f'<div class="kpi-tie">{escape(tie)}</div></div></div>')


def text_metric(label, leaders, count, unit, explanation):
    display = leaders[0] if leaders else 'No records'
    tie = f'Joint top · +{len(leaders)-1} tied' if len(leaders)>1 else ''
    detail = explanation + ' ' + (f'{"; ".join(leaders)} — {count} {unit} each.' if leaders else 'No matching records.')
    dashboard_metric(label, display, detail, textual=True, tie=tie)


kpi_cols = st.columns(5, gap='small')
with kpi_cols[0], st.container(key='kpi_0'):
    dashboard_metric('Total cases', f'{case_count(filtered):,}', 'Distinct fictional cases opened during the selected period, not active caseload.')
with kpi_cols[1], st.container(key='kpi_1'):
    text_metric('Top sector', sector_leaders, sector_max, 'incidents', 'Highest incident count across all sectors under the other global filters.')
with kpi_cols[2], st.container(key='kpi_2'):
    dashboard_metric('Associations', f'{association_count(filtered):,}', 'Unique recorded person-to-person pairs in the full filtered cohort, counted once.')
with kpi_cols[3], st.container(key='kpi_3'):
    text_metric('Top harm indicator', harm_leaders, harm_max, 'youths', 'Most frequently recorded indicator among filtered youths.')
with kpi_cols[4], st.container(key='kpi_4'):
    dashboard_metric('Active warning markers', f'{counts[3]:,}', 'Active fictional marker records for the filtered people; snapshot, not historical marker status.')

chart_config={'displaylogo':False,'responsive':True,'scrollZoom':False,'displayModeBar':'hover'}
@st.dialog('Subjects & incidents', width='large')
def show_sector_details(data, sector):
    """A bounded, scrollable detailed view; does not change global filters."""
    options = ['All types', *involvement_options(subject_sector_data(data, sector))]
    if st.session_state.get('detail_role') not in options:
        st.session_state.detail_role = 'All types'
    role = st.selectbox('Involvement type', options, key='detail_role',
                        help='Filter this list and its supporting incidents only.')
    data = role_scope(data, role)
    scoped = subject_sector_data(data, sector)
    rows = sector_subjects(data, sector)
    st.markdown(f'**{sector}** · {role} · {len(rows):,} subjects')
    if rows.empty:
        st.info('No linked subjects match the current filters.')
    else:
        with st.container(height=250, border=True):
            for r in rows.itertuples(index=False):
                label, value = st.columns([4,1], vertical_alignment='center')
                with label:
                    st.markdown(f'{r.rank}. **{r.name}** · {r.age_group}')
                with value:
                    st.markdown(f'**{r.incidents}**')
        names = dict(zip(rows.person_id, rows.name))
        if st.session_state.get('sector_detail_person') not in names:
            st.session_state.sector_detail_person = None
        person = st.selectbox('Supporting incidents', [None, *names],
                              format_func=lambda pid: 'All incidents in selection' if pid is None else names[pid],
                              key='sector_detail_person')
        records = sector_incident_records(data, sector, person)
        st.markdown(f'**{len(records):,} linked incidents**')
        with st.container(height=240, border=True):
            for r in records.itertuples(index=False):
                st.markdown(f'**{r.incident_id}** · {r.date:%d %b %Y} · {r.workstream}  \n{r.location}')
                if getattr(r, 'summary', ''): st.caption(r.summary)
                matching = involvement_rows(scoped['links'])
                matching = matching[matching.incident_id.eq(r.incident_id)]
                if person is not None: matching = matching[matching.person_id.eq(person)]
                if len(matching):
                    st.caption(' · '.join(f'{names.get(pid,pid)}: {", ".join(sorted(set(g.involvement_type)))}' for pid,g in matching.groupby('person_id')))
    if st.button('Close', key='close_sector_details'):
        st.rerun()


# A global filter change selects the global sector, including All sectors.
# Legend clicks remain local to this card.
filter_signature = (start, end, st.session_state.sector, st.session_state.workstream, st.session_state.youth)
if st.session_state.get('sector_filter_signature') != filter_signature:
    st.session_state.local_sector = None
    st.session_state.sector_filter_signature = filter_signature
sector_totals, chosen_sector = sector_selection(sector_context, st.session_state.sector, st.session_state.get('local_sector'))
sector_total = int(sector_totals.sum())
st.session_state.local_sector = chosen_sector
# Match the exact donut slice for the local selected sector, independent of widget version.
selected_key = 'all' if chosen_sector == 'All sectors' else str(list(SECTORS).index(chosen_sector))
st.html(f'<style>.st-key-sector_choice_{selected_key} button {{background:color-mix(in srgb,var(--sector-color) 20%,var(--dash-card)) !important;border:2px solid var(--sector-color) !important;color:var(--dash-text) !important;}} .st-key-sector_choice_{selected_key} button p {{color:var(--dash-text) !important;}}</style>')


with st.container(border=True,key='sector_overview'):
    st.subheader('Sectors & top subjects')
    if sector_total:
        a,b,c=st.columns([24,28,48],gap='small',vertical_alignment='center')
        with a:
            st.plotly_chart(donut(sector_context,chosen_sector),use_container_width=True,config={**chart_config,'displayModeBar':False})
        with b, st.container(key='sector_legend'):
            with st.container(key='sector_choice_all'):
                st.button(f'All sectors · {sector_total:,}', key='pick_sector_all',
                          type='primary' if chosen_sector == 'All sectors' else 'secondary',
                          use_container_width=True, on_click=lambda: st.session_state.update(local_sector='All sectors'))
            for name, n in sector_totals.items():
                # Container keys are stable across changes in the sort order.
                with st.container(key=f'sector_choice_{list(SECTORS).index(name)}'):
                    st.button(f'{name} · {n:,} ({n/sector_total:.0%})',
                              key=f'pick_sector_{name}',
                              type='primary' if name == chosen_sector else 'secondary',
                              use_container_width=True,
                              on_click=lambda value=name: st.session_state.update(local_sector=value))
        with c, st.container(key='sector_subjects'):
            st.markdown(f'**Top subjects — {"City-wide" if chosen_sector == "All sectors" else chosen_sector}**')
            matching_subjects = sector_subjects(sector_context, chosen_sector)
            if not matching_subjects.empty:
                st.html(subject_list_html(sector_context, chosen_sector))
            else:
                st.info('No linked subjects in this selection.')
            with st.container(key='sector_details_cta'):
                if st.button('View all subjects & incidents', key='view_sector_details',use_container_width=True,
                             disabled=matching_subjects.empty):
                    st.session_state.pop('sector_detail_person',None)
                    st.session_state.pop('detail_role',None)
                    show_sector_details(sector_context,chosen_sector)
    else: st.info('No incidents match the current filters.')

# Geography and trend overview side by side for quick spatial and temporal scanning.
left,right=st.columns(2,gap='small')
with left,st.container(border=True,height=420,key='hotspots_card'):
    st.subheader('Hotspots')
    if counts[0]: st.plotly_chart(hotspot(filtered),use_container_width=True,config={**chart_config,'scrollZoom':True})
    else: st.info('No locations match the current filters.')
with right,st.container(border=True,height=420,key='trend_card'):
    head,ctrl=st.columns([4,1],gap='small',vertical_alignment='center')
    with head: st.subheader('Incident trends')
    with ctrl: frequency=st.selectbox('Group by',['Daily','Weekly','Monthly'],index=1,key='freq',label_visibility='collapsed',help='Time granularity')
    st.plotly_chart(trend(filtered,start,end,frequency),use_container_width=True,config=chart_config)

# Peer mapping is a core dashboard requirement, before population context.
with st.container(border=True,key='association_card'):
    st.subheader('Association map')
    if not counts[1]:
        st.info('No people match the filters.')
    else:
        components.html(cached_peer_html(filtered),height=610,scrolling=False)

# Distinct population summary and role comparison; no redundant age pie.
with st.container(key="people_row"):
    left,right=st.columns(2,gap='small')
    with left,st.container(border=True,height=445,key='population_card'):
        st.subheader('People & involvement', help='Population totals count distinct people independently. Role bars count distinct people per recorded role; one person may appear in several roles.')
        st.html(people_summary_html(filtered))
        if counts[1]: st.plotly_chart(involvement_by_type(filtered, height=280),use_container_width=True,config=chart_config)
        else: st.info('No linked people match the current filters.')
    with right,st.container(border=True,height=445,key='education_card'):
        st.subheader('Education status', help='Primary recorded education status among distinct youths linked to filtered incidents; fictional snapshot, not status history. Unknown includes missing or conflicting status records.')
        if counts[2]:
            st.plotly_chart(education_status(filtered),use_container_width=True,config={**chart_config,'displayModeBar':False})
        else: st.info('No linked youths match the current filters.')

# Recorded concerns and assessments sit together, in equal-height cards.
left,right=st.columns(2,gap='small')
with left,st.container(border=True,height=420,key='harm_card'):
    st.subheader('Contextual harm',help='Synthetic snapshot of recorded youth indicators. Categories may overlap; not inferred from incidents or associations.')
    st.plotly_chart(contextual_harm(filtered),use_container_width=True,config=chart_config)
with right,st.container(border=True,height=420,key='safeguarding_card'):
    st.subheader('Safeguarding assessments', help='Synthetic snapshot among filtered youths. Counts are distinct youths per documented category; categories may overlap and do not measure assessment coverage or risk.')
    st.plotly_chart(safeguarding_assessments(filtered),use_container_width=True,config=chart_config)

# Recorded responses and agency contributions.
left,right=st.columns(2,gap='small')
with left,st.container(border=True,height=420,key='intervention_card'):
    st.subheader('Intervention activity', help='Distinct fictional action records by action date, sector, workstream and age filter. Counts describe activity, not outcomes or cases.')
    st.plotly_chart(intervention_activity(filtered),use_container_width=True,config=chart_config)
with right,st.container(border=True,height=420,key='agency_card'):
    st.subheader('Case notes by agency', help='Distinct fictional notes by author agency and creation date. Sector, workstream and age follow the linked case; case opening date is not the note date. Counts are recorded contributions, not agency performance.')
    st.plotly_chart(case_notes_by_agency(filtered),use_container_width=True,config=chart_config)


st.html('<footer class="dashboard-footer">Northumbria Police Dashboard Prototype © Htut Myat Oo 2026.</footer>')
