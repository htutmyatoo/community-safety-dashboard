"""Deterministic fictional dataset and pure analytics. No external data sources."""
from itertools import combinations
import numpy as np
import pandas as pd

END = pd.Timestamp('2026-11-29')
START = END - pd.Timedelta(days=364)
SECTORS = {
    'Sunderland City Centre': (54.906, -1.383),
    'Sunderland East': (54.904, -1.349),
    'Sunderland West': (54.900, -1.438),
    'Sunderland North': (54.936, -1.396),
    'Washington': (54.901, -1.522),
    'Coalfields': (54.832, -1.470),
}
WORKSTREAMS = ['Op Gryphon', 'Op Capio', 'Other']
COLORS = dict(zip(SECTORS, ['#2457A6','#38A3A5','#E0A24A','#8476B7','#527B93','#CB7684']))
HARM_CATEGORIES = ['Anti-social behaviour', 'Child criminal exploitation', 'Serious youth violence',
                   'Child sexual exploitation', 'Racial abuse', 'Harmful sexual behaviour',
                   'Modern slavery', 'Trafficking', 'Organised crime', 'Gang association',
                   'Peer crime group association']
INTERVENTION_TYPES = ['Letters sent', 'Home visits', 'Diversion referrals', 'Follow-up meetings', 'Support referrals']
EDUCATION_STATUSES = ['Education or training', 'Currently excluded', 'NEET', 'Home educated', 'Unknown']
SAFEGUARDING_TYPES = ['Exploitation notifications', 'PREM assessments', 'Disruption plans', 'Current NRM submissions', 'Previous NRM submissions']
AGENCIES = ['Northumbria Police', 'Together for Children', 'Local Authority']
INVOLVEMENT_TYPES = ['Suspect', 'Witness', 'Victim', 'Other', 'Unknown']
ASSOCIATION_TYPES = ['Friend', 'Sibling', 'Partner', 'Relative', 'Other', 'Unknown']
INVOLVEMENT_BANDS = ['1', '2–3', '4–5', '6–10', '11+']


# Invented names and sites: not sourced from any person or incident record.
FIRST_NAMES = ['Ellis','Morgan','Jamie','Riley','Avery','Harper','Rowan','Casey','Robin','Taylor','Alex','Cameron','Jordan','Sasha','Reese']
SURNAMES = ['Ashcombe','Bellmere','Brookwell','Dunwick','Fernshaw','Greenmere','Hartwick','Larkwell','Oakmere','Wrenford']
SITE_NAMES = {
    'Sunderland City Centre': ['Foundry Square','Market Arcade','Station Walk','Willow Court','Civic Gardens','Millgate Bus Interchange'],
    'Sunderland East': ['Harbour View Park','Seabrook Recreation Ground','Dune Walk','Eastfield Community Centre','Mariner Square','Gullbridge Shopping Parade'],
    'Sunderland West': ['Bramble Green','Westbrook Retail Parade','Oakfield Play Area','Fernway Footpath','Meadowbank Community Hall','Larkhill Sports Ground'],
    'Sunderland North': ['Northmere Park','Ashdene Shopping Parade','Pinecroft Green','Riverside Footbridge','Hawthorn Youth Centre','Maplebank Playing Field'],
    'Washington': ['Coppergate Square','Birchmere Retail Park','Redwood Community Centre','Brookfield Play Area','Moorcroft Bus Stop','Willowbank Footpath'],
    'Coalfields': ['Heatherfield Green','Cinderwood Recreation Ground','Colliery Walk','Bracken Court','Meadowmere Community Hall','Foxglove Shopping Parade'],
}
INCIDENT_SCENARIOS = [
    ('Public disturbance', 'A report of a disturbance in a public area was logged for review.'),
    ('Neighbourhood concern', 'A resident reported recurring noise and disruption near a communal space.'),
    ('Welfare concern', 'A welfare concern was reported and recorded for appropriate follow-up.'),
    ('Disagreement in a public space', 'A disagreement was reported; accounts from involved people were recorded.'),
    ('Community safety report', 'A report about the use of a shared public space was recorded for review.'),
    ('Property-related report', 'A report of possible property damage was logged; circumstances remain unverified.'),
    ('Youth support concern', 'A youth support concern was received and recorded for agency review.'),
    ('Transport-area disturbance', 'A disturbance near a public transport area was reported for review.'),
]
ACTION_DESCRIPTIONS = {
    'Letters sent':'A written update was prepared for the appropriate contact.',
    'Home visits':'A contact visit was recorded for follow-up.',
    'Diversion referrals':'A referral to a diversion activity was recorded for consideration.',
    'Follow-up meetings':'A follow-up discussion was recorded to review support needs.',
    'Support referrals':'A referral for appropriate support was recorded.',
}
NOTE_TEXTS = [
    'Initial contact recorded; further information may be required.',
    'Multi-agency update recorded for review at the next discussion.',
    'Support options discussed; follow-up to be agreed with the relevant agency.',
    'Previous actions reviewed; no outcome determination recorded in this note.',
    'Further contact planned to clarify the reported circumstances.',
]


def generate(seed=42):
    rng = np.random.default_rng(seed)
    ids = [f'P{i:03d}' for i in range(1,151)]
    groups = np.array(['Youth']*93 + ['Adult']*57)
    rng.shuffle(groups)
    people = pd.DataFrame({'person_id': ids, 'name': [f'{FIRST_NAMES[(i//10+i%10)%15]} {SURNAMES[i%10]}' for i in range(150)], 'age_group': groups})
    sites = []
    for s, (lat, lon) in SECTORS.items():
        for j in range(1,7):
            sites.append({'site_id': f'L{len(sites)+1:02d}', 'location': f'{SITE_NAMES[s][j-1]} · {s}', 'sector': s,
                          'lat': lat + rng.uniform(-.008,.008), 'lon': lon + rng.uniform(-.012,.012)})
    sites = pd.DataFrame(sites)
    incident_rows, links = [], []
    # Fictional local clusters create readable example networks, without using real people or cases.
    weights = rng.uniform(.4, 2.0, len(ids))
    for i in range(405):
        sector = rng.choice(list(SECTORS), p=[.16,.17,.13,.11,.24,.19])
        site = sites[sites.sector.eq(sector)].iloc[int(rng.integers(6))]
        date = START + pd.Timedelta(days=int(rng.integers(365)))
        workstream = rng.choice(WORKSTREAMS, p=[.58,.25,.17])
        iid = f'DEMO-{i+1:04d}'
        incident_rows.append({'incident_id': iid, 'date': date, 'workstream': workstream, 'site_id': site.site_id,
                              'sector': sector, 'location': site.location, 'lat': site.lat, 'lon': site.lon})
        anchor = i if i < len(ids) else int(rng.choice(len(ids),p=weights/weights.sum()))
        pool = [j for j in range(len(ids)) if j != anchor and j//10 == anchor//10]
        k = int(rng.choice([0,1,2,3], p=[.18,.42,.32,.08]))
        others = list(rng.choice(pool, size=k, replace=False))
        if k and rng.random() < .13:
            alternatives = [j for j in range(len(ids)) if j//10 != anchor//10]
            others[-1] = int(rng.choice(alternatives))
        for j in [anchor,*others]:
            links.append((iid, ids[j]))
    incidents = pd.DataFrame(incident_rows)
    links = pd.DataFrame(links, columns=['incident_id','person_id']).drop_duplicates()
    # Independently generated recorded relationships (not inferred from shared incidents).
    pairs = set()
    for i in range(len(ids)):
        pool = [j for j in range(len(ids)) if j != i and j//10 == i//10]
        for j in rng.choice(pool, size=int(rng.integers(1,5)), replace=False):
            pairs.add(tuple(sorted((ids[i],ids[int(j)]))))
        if rng.random() < .22:
            j = int(rng.integers(len(ids)))
            if i != j: pairs.add(tuple(sorted((ids[i],ids[j]))))
    associations = pd.DataFrame(sorted(pairs), columns=['person_a','person_b'])
    markers = pd.DataFrame({'marker_id': [f'M{i:03d}' for i in range(1,68)], 'person_id': rng.choice(ids, 67, replace=False), 'active': True})
    # Independent RNG preserves every pre-existing synthetic table and avoids inferring harm from incident involvement.
    harm_rng = np.random.default_rng(seed + 1000)
    youth_ids = people.loc[people.age_group.eq('Youth'), 'person_id'].to_numpy()
    harm_rows = []
    for pid in harm_rng.choice(youth_ids, size=50, replace=False):
        for category in harm_rng.choice(HARM_CATEGORIES[:6], size=int(harm_rng.integers(1, 4)), replace=False,
                                        p=[.28,.22,.18,.13,.10,.09]):
            harm_rows.append((pid, category))
    # Extend the existing fictional snapshot without changing any original indicator assignments.
    # Counts are arbitrary demo values, not estimates of actual prevalence.
    extra_rng = np.random.default_rng(seed + 2000)
    snapshot_ids = sorted({pid for pid, _ in harm_rows})
    for category, count in zip(HARM_CATEGORIES[6:], [5, 4, 8, 10, 9]):
        harm_rows.extend((pid, category) for pid in extra_rng.choice(snapshot_ids, size=count, replace=False))
    harm = pd.DataFrame(harm_rows, columns=['person_id','indicator'])
    # Fictional action events, independent of incident counts and harm indicators.
    # Dates, operational sectors and workstreams are recorded on the actions themselves.
    action_rng = np.random.default_rng(seed + 3000)
    interventions = pd.DataFrame([
        (f'ACT-{i+1:04d}', action_rng.choice(ids), START + pd.Timedelta(days=int(action_rng.integers(365))),
         action_rng.choice(list(SECTORS)), action_rng.choice(WORKSTREAMS),
         action_rng.choice(INTERVENTION_TYPES, p=[.32,.25,.19,.14,.10]))
        for i in range(240)
    ], columns=['action_id','person_id','date','sector','workstream','action_type'])
    # Independent fictional case records; date means date opened, not incident date.
    case_rng = np.random.default_rng(seed + 4000)
    cases = pd.DataFrame([
        (f'CASE-{i+1:04d}', case_rng.choice(ids), START + pd.Timedelta(days=int(case_rng.integers(365))),
         case_rng.choice(list(SECTORS)), case_rng.choice(WORKSTREAMS))
        for i in range(90)
    ], columns=['case_id','person_id','opened_date','sector','workstream'])
    # Separate fictional snapshots, not inferred from involvement, harm or associations.
    education_rng = np.random.default_rng(seed + 5000)
    education = pd.DataFrame({'person_id': youth_ids,
                              'status': education_rng.choice(EDUCATION_STATUSES, len(youth_ids),
                                                             p=[.50,.16,.14,.08,.12])})
    assessment_rng = np.random.default_rng(seed + 6000)
    assessments = pd.DataFrame([(pid, category)
        for category, n in zip(SAFEGUARDING_TYPES, [23, 16, 12, 8, 6])
        for pid in assessment_rng.choice(youth_ids, n, replace=False)],
        columns=['person_id','assessment_type'])
    # Fictional notes linked to existing cases. A note may be added in a later
    # reporting period than case opening; no personal note text is generated.
    notes_rng = np.random.default_rng(seed + 7000)
    note_rows = []
    for i in range(300):
        case = cases.iloc[int(notes_rng.integers(len(cases)))]
        date = case.opened_date + pd.Timedelta(days=int(notes_rng.integers((END-case.opened_date).days+1)))
        note_rows.append((f'NOTE-{i+1:04d}', case.case_id, date,
                          notes_rng.choice(AGENCIES, p=[.43,.34,.23])))
    case_notes = pd.DataFrame(note_rows, columns=['note_id','case_id','date','agency'])
    # Deliberately authored fictional demonstration scenarios. These add repeat
    # co-involvement records across the reporting window, with independently
    # specified recorded relationships. No risk flags are derived from them.
    demo_rng = np.random.default_rng(seed + 8000)
    demo_pairs = [
        ('P087','P086',4,'Sunderland East'),
        ('P087','P090',3,'Sunderland East'),
        ('P083','P086',2,'Sunderland North'),
        ('P004','P009',2,'Washington'),
        ('P007','P009',3,'Washington'),
        ('P012','P018',2,'Coalfields'),
        ('P012','P019',2,'Coalfields'),
        ('P071','P076',2,'Sunderland West'),
        ('P075','P077',1,'Sunderland West'),
        ('P111','P113',2,'Sunderland City Centre'),
        ('P087','P111',2,'Sunderland City Centre'),
        ('P009','P012',1,'Washington'),
    ]
    demo_rows, demo_links = [], []
    for a,b,n,sector in demo_pairs:
        for j in range(n):
            # Concentrate fictional repeats at one site per sector for clearer hotspot comparisons.
            site = sites[sites.sector.eq(sector)].iloc[1]
            date = END - pd.Timedelta(days=int(demo_rng.integers(84)))
            iid = f'DEMO-{len(incidents)+len(demo_rows)+1:04d}'
            demo_rows.append({'incident_id':iid,'date':date,'workstream':demo_rng.choice(WORKSTREAMS,p=[.6,.25,.15]),
                              'site_id':site.site_id,'sector':sector,'location':site.location,'lat':site.lat,'lon':site.lon})
            demo_links.extend([(iid,a),(iid,b)])
    # Explicit recorded relationship scenario, separate from incident co-occurrence.
    demo_relationships = [('P087','P111'),('P009','P012')]
    associations = pd.concat([associations,pd.DataFrame(demo_relationships,columns=['person_a','person_b'])],ignore_index=True).drop_duplicates().sort_values(['person_a','person_b']).reset_index(drop=True)
    incidents = pd.concat([incidents,pd.DataFrame(demo_rows)],ignore_index=True)
    links = pd.concat([links,pd.DataFrame(demo_links,columns=['incident_id','person_id'])],ignore_index=True)
    # Independent fictional choice values, not inferred from age, harm or frequency.
    type_rng = np.random.default_rng(seed + 9000)
    links['involvement_type'] = type_rng.choice(INVOLVEMENT_TYPES, len(links), p=[.35,.30,.23,.09,.03])
    associations['association_type'] = type_rng.choice(ASSOCIATION_TYPES, len(associations), p=[.48,.14,.08,.16,.10,.04])
    # Curated fictional examples for role switching and relationship exploration.
    # Each assignment is explicit; neither age nor association counts imply a role.
    demo_roles = {
        ('DEMO-0163','P076'): 'Suspect', ('DEMO-0163','P074'): 'Witness',
        ('DEMO-0163','P071'): 'Victim', ('DEMO-0163','P077'): 'Other',
        ('DEMO-0406','P087'): 'Witness', ('DEMO-0406','P086'): 'Victim',
        ('DEMO-0407','P087'): 'Suspect', ('DEMO-0407','P086'): 'Witness',
        ('DEMO-0408','P087'): 'Victim', ('DEMO-0408','P086'): 'Witness',
        ('DEMO-0409','P087'): 'Witness', ('DEMO-0409','P086'): 'Suspect',
        ('DEMO-0410','P087'): 'Witness', ('DEMO-0410','P090'): 'Victim',
        ('DEMO-0429','P087'): 'Witness', ('DEMO-0429','P111'): 'Victim',
        ('DEMO-0430','P087'): 'Victim', ('DEMO-0430','P111'): 'Witness',
    }
    for (iid,pid), role in demo_roles.items():
        links.loc[links.incident_id.eq(iid) & links.person_id.eq(pid), 'involvement_type'] = role
    for (a,b), kind in {('P086','P087'):'Friend', ('P087','P090'):'Sibling',
                         ('P087','P111'):'Relative', ('P071','P076'):'Friend',
                         ('P074','P076'):'Sibling', ('P076','P077'):'Friend'}.items():
        associations.loc[associations.person_a.eq(a) & associations.person_b.eq(b),'association_type'] = kind
    # Enrich display text after generating all analytical records; no RNG draws
    # or changes to relationships, flags, dates, role values or counts.
    scenarios = [INCIDENT_SCENARIOS[(i*5+i//7)%len(INCIDENT_SCENARIOS)] for i in range(len(incidents))]
    incidents['incident_type'] = [kind for kind, _ in scenarios]
    incidents['summary'] = [text for _, text in scenarios]
    interventions['description'] = interventions.action_type.map(ACTION_DESCRIPTIONS)
    cases['summary'] = ['Multi-agency support review; recorded information to be considered.' if i%2 else 'Community safety follow-up; relevant contacts to be reviewed.' for i in range(len(cases))]
    case_notes['note_text'] = [NOTE_TEXTS[i%len(NOTE_TEXTS)] for i in range(len(case_notes))]
    markers['marker_type'] = ['Contact review required' if i%2 else 'Safeguarding information review' for i in range(len(markers))]
    return {'people':people,'incidents':incidents,'links':links,'associations':associations,'markers':markers,
            'harm':harm, 'interventions':interventions, 'cases':cases,
            'education':education, 'assessments':assessments, 'case_notes':case_notes}


def filter_data(data, start, end, sector='All sectors', workstream='All workstreams', youth_only=False):
    inc = data['incidents']
    mask = inc.date.between(pd.Timestamp(start), pd.Timestamp(end))
    if sector != 'All sectors': mask &= inc.sector.eq(sector)
    if workstream != 'All workstreams': mask &= inc.workstream.eq(workstream)
    inc = inc.loc[mask].copy()
    links = data['links'][data['links'].incident_id.isin(inc.incident_id)].copy()
    if youth_only:
        youth = data['people'].loc[data['people'].age_group.eq('Youth'),'person_id']
        links = links[links.person_id.isin(youth)]
        inc = inc[inc.incident_id.isin(links.incident_id)]
    people = data['people'][data['people'].person_id.isin(links.person_id)].copy()
    assoc = data['associations']
    assoc = assoc[assoc.person_a.isin(people.person_id) & assoc.person_b.isin(people.person_id)].copy()
    markers = data['markers'][data['markers'].person_id.isin(people.person_id) & data['markers'].active].copy()
    harm = data['harm'][data['harm'].person_id.isin(people.person_id)].copy()
    # Actions are filtered by their own date/sector/workstream, not by whether
    # a person also has an incident during the selected period.
    actions = data['interventions']
    action_mask = actions.date.between(pd.Timestamp(start), pd.Timestamp(end))
    if sector != 'All sectors': action_mask &= actions.sector.eq(sector)
    if workstream != 'All workstreams': action_mask &= actions.workstream.eq(workstream)
    if youth_only: action_mask &= actions.person_id.isin(youth)
    cases = data['cases']
    case_mask = cases.opened_date.between(pd.Timestamp(start), pd.Timestamp(end))
    if sector != 'All sectors': case_mask &= cases.sector.eq(sector)
    if workstream != 'All workstreams': case_mask &= cases.workstream.eq(workstream)
    if youth_only: case_mask &= cases.person_id.isin(youth)
    youth_cohort = people.loc[people.age_group.eq('Youth'), 'person_id']
    education = data['education'][data['education'].person_id.isin(youth_cohort)].copy()
    assessments = data['assessments'][data['assessments'].person_id.isin(youth_cohort)].copy()
    # Filter notes by creation date and the linked case's recorded scope,
    # not the case opening date or the current incident cohort.
    note_cases = cases
    if sector != 'All sectors': note_cases = note_cases[note_cases.sector.eq(sector)]
    if workstream != 'All workstreams': note_cases = note_cases[note_cases.workstream.eq(workstream)]
    if youth_only: note_cases = note_cases[note_cases.person_id.isin(youth)]
    notes = data['case_notes']
    notes = notes[notes.date.between(pd.Timestamp(start), pd.Timestamp(end)) &
                  notes.case_id.isin(note_cases.case_id)].copy()
    return dict(incidents=inc, links=links, people=people, associations=assoc, markers=markers, harm=harm,
                interventions=actions.loc[action_mask].copy(), cases=cases.loc[case_mask].copy(),
                education=education, assessments=assessments, case_notes=notes)


def metrics(data):
    return (data['incidents'].incident_id.nunique(), data['people'].person_id.nunique(),
            data['people'].loc[data['people'].age_group.eq('Youth'),'person_id'].nunique(), data['markers'].marker_id.nunique())


def age_counts(data):
    """Distinct involved people by age, not incident counts (groups may share incidents)."""
    return data['people'].groupby('age_group').person_id.nunique().reindex(['Adult','Youth'], fill_value=0).astype(int)


def top_categories(counts):
    """All positive joint leaders, sorted by name for deterministic display."""
    if counts.empty or counts.max() <= 0:
        return (), 0
    maximum = int(counts.max())
    return tuple(sorted(counts[counts.eq(maximum)].index)), maximum


def case_count(data):
    """Distinct cases opened in the selected period, not active caseload or incident count."""
    return data['cases'].case_id.nunique()


def recorded_pairs(data):
    return {tuple(sorted((a,b))) for a,b in data['associations'][['person_a','person_b']].itertuples(index=False,name=None) if a != b}


def association_count(data):
    return len(recorded_pairs(data))


def involvement_counts(data):
    counts = data['links'].groupby('person_id').incident_id.nunique()
    bands = pd.cut(counts, bins=[0,1,3,5,10,float('inf')], labels=INVOLVEMENT_BANDS)
    return bands.value_counts(sort=False).reindex(INVOLVEMENT_BANDS, fill_value=0).astype(int)


def intervention_counts(data):
    """Distinct recorded action events per type, not cases or unique people."""
    return data['interventions'].groupby('action_type').action_id.nunique().reindex(INTERVENTION_TYPES, fill_value=0).astype(int)


def harm_counts(data):
    # One youth counted once per category; multiple categories may overlap.
    youth = data['people'].loc[data['people'].age_group.eq('Youth'), 'person_id']
    rows = data['harm'][data['harm'].person_id.isin(youth)]
    return rows.groupby('indicator').person_id.nunique().reindex(HARM_CATEGORIES, fill_value=0).astype(int)


def education_counts(data):
    """One primary recorded status per distinct youth; missing/conflicting records are Unknown."""
    youth = data['people'].loc[data['people'].age_group.eq('Youth'), 'person_id'].drop_duplicates()
    rows = data['education'][data['education'].person_id.isin(youth)].copy()
    rows['status'] = rows.status.where(rows.status.isin(EDUCATION_STATUSES), 'Unknown')
    # No guessing which status wins if an input contains contradictory snapshot rows.
    grouped = rows.groupby('person_id').status.agg(lambda v: v.iloc[0] if v.nunique() == 1 else 'Unknown')
    return grouped.reindex(youth).fillna('Unknown').value_counts().reindex(EDUCATION_STATUSES, fill_value=0).astype(int)


def safeguarding_counts(data):
    """Distinct youths per recorded category; categories can overlap."""
    youth = data['people'].loc[data['people'].age_group.eq('Youth'), 'person_id']
    rows = data['assessments'][data['assessments'].person_id.isin(youth)]
    return rows.groupby('assessment_type').person_id.nunique().reindex(SAFEGUARDING_TYPES, fill_value=0).astype(int)


def agency_note_counts(data):
    """Distinct notes by author agency, retaining zero-count principal agencies."""
    notes = data['case_notes'].copy()
    notes['agency'] = notes.agency.fillna('Unknown').replace('', 'Unknown')
    counts = notes.groupby('agency').note_id.nunique()
    agencies = [*AGENCIES, *sorted(set(counts.index)-set(AGENCIES))]
    return counts.reindex(agencies, fill_value=0).astype(int).sort_values(ascending=False, kind='stable')


def shared_counts(links):
    counts = {}
    for _, group in links.groupby('incident_id'):
        for pair in combinations(sorted(set(group.person_id)), 2):
            counts[pair] = counts.get(pair,0)+1
    return counts


def network_data(data, relationship='Recorded associations'):
    shared = shared_counts(data['links'])
    if relationship == 'Recorded associations':
        pairs = sorted(recorded_pairs(data))
    else:
        pairs = sorted(shared)
    edges = pd.DataFrame([(a,b,shared.get((a,b),0)) for a,b in pairs], columns=['person_a','person_b','shared_incidents'])
    # Distinct recorded associates remain a separate metric from co-involvement.
    assoc = recorded_pairs(data)
    degree = {}
    for a,b in assoc:
        degree[a] = degree.get(a,0)+1; degree[b] = degree.get(b,0)+1
    nodes = data['people'].copy()
    nodes['incidents'] = nodes.person_id.map(data['links'].groupby('person_id').incident_id.nunique()).fillna(0).astype(int)
    nodes['associates'] = nodes.person_id.map(degree).fillna(0).astype(int)
    return nodes, edges


def sector_counts(data):
    return data['incidents'].groupby('sector').incident_id.nunique().reindex(SECTORS,fill_value=0)


def trend_counts(data, start, end, frequency='Monthly'):
    freq = {'Daily':'D','Weekly':'W-SUN','Monthly':'M'}[frequency]
    periods = pd.period_range(pd.Timestamp(start),pd.Timestamp(end),freq=freq)
    counts = data['incidents'].groupby(data['incidents'].date.dt.to_period(freq)).incident_id.nunique().reindex(periods,fill_value=0)
    return pd.DataFrame({'period':periods.start_time,'incidents':counts.to_numpy()})


def person_sector(data, person_id):
    ids = data['links'].loc[data['links'].person_id.eq(person_id),'incident_id']
    return data['incidents'][data['incidents'].incident_id.isin(ids)].groupby('sector').incident_id.nunique().sort_values(ascending=False)



def ranked_subjects(data):
    """Distinct person–incident links, with competition ranks for ties."""
    counts = data['links'].groupby('person_id').incident_id.nunique().rename('incidents')
    rows = data['people'].merge(counts.reset_index(), on='person_id')
    rows = rows.sort_values(['incidents','person_id'], ascending=[False,True]).reset_index(drop=True)
    rows['rank'] = rows.incidents.rank(method='min',ascending=False).astype(int)
    return rows


def subject_sector_data(data, sector):
    """Local sector scope is a subset of the already globally filtered dataset."""
    if sector == 'All sectors':
        return data
    incidents = data['incidents'].loc[data['incidents'].sector.eq(sector)]
    links = data['links'].loc[data['links'].incident_id.isin(incidents.incident_id)]
    return {**data, 'incidents':incidents, 'links':links}


def sector_overview(data, sector='All sectors', limit=3):
    """Rank sectors and their top subjects using distinct incident IDs.

    Input is already globally filtered. Show zero-count sectors when all
    sectors are selected; with a specific sector show just that sector.
    """
    counts = sector_counts(data).sort_values(ascending=False,kind='stable')
    if sector != 'All sectors':
        counts = counts.loc[[sector]]
    total = int(counts.sum())
    rows = []
    for name, count in counts.items():
        top = ranked_subjects(subject_sector_data(data,name)).head(limit)
        rows.append(dict(sector=name, incidents=int(count),
                         share=int(count)/total if total else 0.0,
                         subjects=top.to_dict('records')))
    return rows


def sector_selection(data, global_sector='All sectors', requested=None):
    """All-sector comparison and selected sector for the sector card.

    Pass data filtered by date, workstream and youth status, but not sector.
    The global sector supplies the default selection; a local legend choice
    can override it without changing the global dashboard scope.
    """
    counts = sector_counts(data).sort_values(ascending=False, kind='stable')
    if requested == 'All sectors' or requested in counts.index:
        chosen = requested
    elif global_sector in counts.index:
        chosen = global_sector
    else:
        chosen = 'All sectors'
    return counts, chosen


def sector_subjects(data, sector):
    """Full ranked list for one sector or all sectors, using the supplied records."""
    return ranked_subjects(subject_sector_data(data, sector))


def sector_incident_records(data, sector, person_id=None):
    """Distinct supporting incident records, optionally scoped to one subject."""
    scoped = subject_sector_data(data, sector)
    records = scoped['incidents']
    if person_id is not None:
        ids = scoped['links'].loc[scoped['links'].person_id.eq(person_id), 'incident_id']
        records = records.loc[records.incident_id.isin(ids)]
    return records.drop_duplicates('incident_id').sort_values(['date', 'incident_id'], ascending=[False, True])


def involvement_rows(links):
    """Normalize missing roles; retain additional recorded choice values."""
    rows = links.copy()
    if 'involvement_type' not in rows:
        rows['involvement_type'] = 'Unknown'
    rows['involvement_type'] = rows.involvement_type.fillna('Unknown').astype(str).str.strip().replace('', 'Unknown')
    return rows


def involvement_options(data):
    return [*INVOLVEMENT_TYPES, *sorted(set(involvement_rows(data['links']).involvement_type)-set(INVOLVEMENT_TYPES))]


def role_scope(data, role='All types'):
    if role == 'All types': return data
    links = involvement_rows(data['links'])
    links = links[links.involvement_type.eq(role)]
    return {**data, 'links':links, 'incidents':data['incidents'][data['incidents'].incident_id.isin(links.incident_id)]}


def person_roles(data, person_id):
    rows = involvement_rows(data['links'])
    return rows[rows.person_id.eq(person_id)].groupby('involvement_type').incident_id.nunique().sort_values(ascending=False)


def involvement_by_type_counts(data):
    rows = involvement_rows(data['links']).merge(data['people'][['person_id','age_group']].drop_duplicates(), on='person_id')
    counts = rows.groupby(['involvement_type','age_group']).person_id.nunique().unstack(fill_value=0)
    return counts.reindex(index=involvement_options(data), columns=['Adult','Youth'], fill_value=0).astype(int)


def relationship_types(data):
    pairs = {}
    rows = data['associations']
    for r in rows.itertuples(index=False):
        if r.person_a == r.person_b: continue
        value = getattr(r, 'association_type', None)
        value = str(value).strip() if pd.notna(value) else 'Unknown'
        pairs.setdefault(tuple(sorted((r.person_a,r.person_b))),set()).add(value or 'Unknown')
    return {k:sorted(v) for k,v in pairs.items()}
