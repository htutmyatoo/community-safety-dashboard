import pandas as pd
from data import generate, filter_data, metrics, network_data, sector_counts, trend_counts, shared_counts, START, END
from charts import donut, trend, hotspot
from association import graph_payload, graph_html


def test_full_dataset():
    d=generate();f=filter_data(d,START,END)
    assert metrics(f)==(431,150,93,67)
    assert sector_counts(f).sum()==431
    assert trend_counts(f,START,END).incidents.sum()==431
    assert d['links'].duplicated().sum()==0
    assert d['associations'].duplicated().sum()==0


def test_filters():
    f=filter_data(generate(),END-pd.Timedelta(days=27),END,'Washington','Op Gryphon',True)
    assert f['incidents'].sector.eq('Washington').all()
    assert f['incidents'].workstream.eq('Op Gryphon').all()
    assert f['people'].age_group.eq('Youth').all()
    assert set(f['incidents'].incident_id)==set(f['links'].incident_id)
    assert trend_counts(f,END-pd.Timedelta(days=27),END,'Weekly').incidents.sum()==metrics(f)[0]


def test_shared_deduplication():
    links=pd.DataFrame([('I1','A'),('I1','B'),('I1','B'),('I2','A'),('I2','B'),('I3','A')],columns=['incident_id','person_id'])
    assert shared_counts(links)=={('A','B'):2}


def test_graph_counts_and_automatic_overview():
    f=filter_data(generate(),START,END)
    n,e=network_data(f);n2,e2=network_data(f,'Shared incidents')
    assert n.equals(n2)
    assert e2.shared_incidents.gt(0).all()
    assert n.associates.sum()==2*len(e)
    for r in e.itertuples(index=False):
        assert r.shared_incidents==shared_counts(f['links']).get((r.person_a,r.person_b),0)
    payload=graph_payload(n,e)
    visible=payload['nodes']
    ids={r['id'] for r in visible}
    assert 0<len(visible)<=20
    expected=set(n[n.associates.gt(0)].sort_values(['associates','person_id'],ascending=[False,True]).head(20).person_id)
    assert expected==ids
    assert all(r['associates']==int(n.set_index('person_id').loc[r['id'],'associates']) for r in visible)
    assert {(r['a'],r['b'],r['shared']) for r in payload['edges']}==set(e[e.person_a.isin(ids)&e.person_b.isin(ids)].itertuples(index=False,name=None))
    assert payload==graph_payload(n,e)
    assert '__NETWORK_PAYLOAD__' not in graph_html(payload)


def test_empty_and_chart_serialisation():
    f=filter_data(generate(),START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))
    assert metrics(f)==(0,0,0,0)
    assert trend_counts(f,START,START).incidents.sum()==0
    n,e=network_data(f);assert n.empty and e.empty
    full=filter_data(generate(),START,END)
    for fig in [donut(full),trend(full,START,END,'Weekly'),hotspot(full),hotspot(f)]:
        fig.to_json()


def test_online_map_and_empty_network():
    full=filter_data(generate(),START,END)
    assert hotspot(full).layout.map.style=='carto-positron'
    n,e=network_data(full)
    for nn,ee in [(n.iloc[:0],e.iloc[:0]),(n,e.iloc[:0])]:
        assert graph_payload(nn,ee)=={'nodes':[],'edges':[]}


def test_hotspot_visible_counts_match_filtered_incidents():
    f=filter_data(generate(),START,END,'Washington')
    fig=hotspot(f)
    trace=fig.data[0]
    assert trace.mode=='markers+text'
    assert trace.textposition=='middle center'
    expected=f['incidents'].groupby('location').incident_id.nunique().to_dict()
    assert {row[0]:int(label) for row,label in zip(trace.customdata,trace.text)}==expected
    assert sum(map(int,trace.text))==metrics(f)[0]
    assert all(int(row[1])==int(label) for row,label in zip(trace.customdata,trace.text))


def test_dense_graph_always_labels_all_shared_incident_counts():
    from itertools import combinations
    ids=[f'P{i}' for i in range(8)]
    nodes=pd.DataFrame({'person_id':ids,'name':ids,'age_group':['Adult']*8,'incidents':[15]*8,'associates':[7]*8})
    edges=pd.DataFrame([(a,b,i%6) for i,(a,b) in enumerate(combinations(ids,2))],columns=['person_a','person_b','shared_incidents'])
    payload=graph_payload(nodes,edges)
    assert len(payload['nodes'])==8 and len(payload['edges'])==28
    assert [e['shared'] for e in payload['edges']]==list(edges.shared_incidents)
    assert any(e['shared']==0 for e in payload['edges'])


def test_default_network_matches_reported_view():
    f=filter_data(generate(),END-pd.Timedelta(days=83),END)
    n,e=network_data(f)
    p=graph_payload(n,e)
    assert len(n)==118 and len(p['nodes'])==20 and len(p['edges'])==23
    assert all(r['shared']>=0 for r in p['edges'])


def test_html_escapes_payload():
    payload={'nodes':[{'name':'</script><script>alert(1)</script>'}],'edges':[]}
    assert 'alert(1)</script>' not in graph_html(payload)


def test_top20_does_not_add_context_nodes():
    f=filter_data(generate(),START,END)
    n,e=network_data(f)
    p=graph_payload(n,e)
    expected=n[n.associates.gt(0)].sort_values(['associates','person_id'],ascending=[False,True]).head(20).person_id.tolist()
    assert [r['id'] for r in p['nodes']]==expected
    assert all(edge['a'] in expected and edge['b'] in expected for edge in p['edges'])


def test_association_kpi_deduplicates_reverse_pairs():
    from data import association_count
    f=filter_data(generate(),START,END)
    nodes,edges=network_data(f)
    assert association_count(f)==len(edges)==nodes.associates.sum()//2
    pairs=pd.DataFrame([('A','B'),('B','A'),('A','B'),('A','A'),('B','C')],columns=['person_a','person_b'])
    assert association_count({'associations':pairs})==2


def test_involvement_frequency_distinct_and_filtered():
    from data import involvement_counts
    for f in [filter_data(generate(),START,END),filter_data(generate(),END-pd.Timedelta(days=27),END,'Washington','Op Gryphon',True)]:
        counts=involvement_counts(f)
        assert counts.sum()==metrics(f)[1]
        assert involvement_counts({**f,'links':pd.concat([f['links'],f['links']])}).equals(counts)
    links=pd.DataFrame([(f'I{i}',pid) for pid,n in [('A',1),('B',3),('C',5),('D',10),('E',11)] for i in range(n)],columns=['incident_id','person_id'])
    assert involvement_counts({'links':links}).tolist()==[1]*5


def test_contextual_harm_snapshot_and_unique_youths():
    from data import harm_counts,HARM_CATEGORIES
    d=generate(); f=filter_data(d,START,END)
    assert d['harm'].equals(generate()['harm'])
    assert d['harm'].person_id.nunique()==50
    assert set(d['harm'].person_id)<=set(d['people'].loc[d['people'].age_group.eq('Youth'),'person_id'])
    for f in [f,filter_data(d,END-pd.Timedelta(days=27),END,'Washington','Op Gryphon',True)]:
        counts=harm_counts(f)
        assert list(counts.index)==HARM_CATEGORIES
        assert counts.max()<=metrics(f)[2]
        assert set(f['harm'].person_id)<=set(f['people'].person_id)
        assert harm_counts({**f,'harm':pd.concat([f['harm'],f['harm']])}).equals(counts)



def test_single_period_trend():
    d=generate(); start=END-pd.Timedelta(days=83)
    for f in [filter_data(d,start,END),filter_data(d,start,END,'Washington','Op Gryphon',True)]:
        for freq in ['Daily','Weekly','Monthly']:
            fig=trend(f,start,END,freq)
            assert len(fig.data)==1 and fig.data[0].name=='Incidents'
            assert sum(fig.data[0].y)==metrics(f)[0]
            assert not fig.layout.annotations and not fig.layout.showlegend
            assert 'Previous period' not in fig.to_json()


def test_supplementary_chart_serialisation():
    from data import involvement_counts,harm_counts
    from charts import involvement,contextual_harm
    d=generate(); start=END-pd.Timedelta(days=83)
    f=filter_data(d,start,END)
    assert sum(involvement(f).data[0].y)==metrics(f)[1]
    assert sum(contextual_harm(f).data[0].x)==harm_counts(f).sum()
    empty=filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))
    assert involvement_counts(empty).sum()==harm_counts(empty).sum()==0
    for x in [involvement(f),contextual_harm(f),involvement(empty),contextual_harm(empty)]:
        x.to_json()


def test_ranked_subjects_distinct_and_ties():
    from data import ranked_subjects
    d=generate(); f=filter_data(d,END-pd.Timedelta(days=83),END)
    ranks=ranked_subjects(f)
    assert ranks.incidents.is_monotonic_decreasing
    assert ranks.incidents.sum()==len(f['links'].drop_duplicates())
    assert ranks.equals(ranked_subjects({**f,'links':pd.concat([f['links'],f['links']])}))
    assert ranks['rank'].tolist()==[1+int((ranks.incidents>v).sum()) for v in ranks.incidents]
    for _,group in ranks.groupby('incidents'):
        assert group.person_id.is_monotonic_increasing


def test_sector_overview_counts_and_scope():
    from data import sector_overview, SECTORS, ranked_subjects, subject_sector_data
    d=generate(); start=END-pd.Timedelta(days=83)
    for sector,workstream,youth in [('All sectors','All workstreams',False),('Washington','Op Gryphon',True)]:
        f=filter_data(d,start,END,sector,workstream,youth)
        rows=sector_overview(f,sector)
        assert len(rows)==(6 if sector=='All sectors' else 1)
        assert sum(r['incidents'] for r in rows)==metrics(f)[0]
        assert [r['incidents'] for r in rows]==sorted([r['incidents'] for r in rows],reverse=True)
        assert abs(sum(r['share'] for r in rows)-1)<1e-9
        for row in rows:
            scoped=subject_sector_data(f,row['sector'])
            assert row['incidents']==scoped['incidents'].incident_id.nunique()
            assert row['subjects']==ranked_subjects(scoped).head(3).to_dict('records')
            if youth: assert all(p['age_group']=='Youth' for p in row['subjects'])
        assert sum(donut(f).data[0].values)==sum(r['incidents'] for r in rows)


def test_sector_overview_deduplication_ties_and_empty():
    from data import sector_overview
    d=generate(); f=filter_data(d,END-pd.Timedelta(days=83),END)
    assert sector_overview(f)==sector_overview({**f,'links':pd.concat([f['links'],f['links']])})
    for row in sector_overview(f):
        for p in row['subjects']:
            if p['incidents']==row['subjects'][0]['incidents']: assert p['rank']==1
    empty=filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))
    assert len(sector_overview(empty))==6
    assert all(r['incidents']==r['share']==0 and not r['subjects'] for r in sector_overview(empty))


def test_sector_selection_default_and_local_scope():
    from data import sector_selection, sector_subjects
    d=generate(); f=filter_data(d,END-pd.Timedelta(days=83),END)
    counts, selected = sector_selection(f)
    assert counts.is_monotonic_decreasing and selected == 'All sectors'
    assert counts.sum() == metrics(f)[0]
    assert sector_selection(f,requested='Washington')[1]=='Washington'
    assert sector_selection(f,requested='invalid')[1]==selected
    for sector in counts.index:
        assert sector_subjects(f,sector).incidents.is_monotonic_decreasing
    c, selected=sector_selection(f,'Washington')
    assert c.equals(counts) and selected=='Washington'
    c, selected=sector_selection(f,'Washington','Coalfields')
    assert c.equals(counts) and selected=='Coalfields'


def test_top_five_sector_chart_and_selected_donut():
    from charts import sector_subject_chart, AGE
    from data import sector_selection, sector_subjects
    f=filter_data(generate(),END-pd.Timedelta(days=83),END)
    counts, selected=sector_selection(f)
    for sector in counts.index:
        rows=sector_subjects(f,sector)
        trace=sector_subject_chart(f,sector).data[0]
        assert len(trace.x)==min(5,len(rows))
        assert list(trace.x)==rows.head(5).incidents.tolist()
        assert list(trace.y)==[f'{r.rank}. {r.name}' for r in rows.head(5).itertuples(index=False)]
        assert list(trace.marker.color)==[AGE[a] for a in rows.head(5).age_group]
        pie=donut(f,sector).data[0]
        assert sum(pie.values)==metrics(f)[0]
        assert list(pie.pull)==[.035 if name==sector and v>0 else 0 for name,v in zip(pie.labels,pie.values)]
        sector_subject_chart(f,sector).to_json()


def test_sector_details_full_rankings_and_incident_records():
    from data import sector_subjects, sector_incident_records
    d=generate()
    for f in [filter_data(d,START,END),filter_data(d,END-pd.Timedelta(days=83),END,'Washington','Op Gryphon',True)]:
        before=metrics(f)
        for sector in f['incidents'].sector.unique():
            rows=sector_subjects(f,sector)
            records=sector_incident_records(f,sector)
            assert records.incident_id.is_unique
            assert records.sector.eq(sector).all()
            assert set(records.incident_id)<=set(f['incidents'].incident_id)
            assert len(records)==f['incidents'].loc[f['incidents'].sector.eq(sector),'incident_id'].nunique()
            for r in rows.itertuples(index=False):
                details=sector_incident_records(f,sector,r.person_id)
                assert len(details)==r.incidents
                assert set(details.incident_id)<=set(f['links'].loc[f['links'].person_id.eq(r.person_id),'incident_id'])
            if f['people'].age_group.eq('Youth').all():
                assert rows.age_group.eq('Youth').all()
        assert metrics(f)==before
    full=sector_subjects(filter_data(d,START,END),'Washington')
    assert len(full)>5

def test_most_involved_chart_counts_and_sector_breakdown():
    from data import ranked_subjects, person_sector
    from charts import most_involved,AGE
    f=filter_data(generate(),END-pd.Timedelta(days=83),END)
    top=ranked_subjects(f).head(10)
    fig=most_involved(f); trace=fig.data[0]
    assert list(trace.x)==top.incidents.tolist()
    assert list(trace.y)==[f'{r.rank}. {r.name}' for r in top.itertuples(index=False)]
    assert list(trace.marker.color)==[AGE[a] for a in top.age_group]
    for pid,details in zip(top.person_id,trace.customdata):
        assert details[1]=='<br>'.join(f'{s}: {n}' for s,n in person_sector(f,pid).items())
    assert fig.layout.yaxis.autorange=='reversed'
    fig.to_json()


def test_new_charts_empty_and_association_ranks():
    from charts import most_involved,sector_subject_chart
    d=generate(); empty=filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))
    assert len(most_involved(empty).data[0].x)==0
    assert len(sector_subject_chart(empty,'Washington').data[0].x)==0
    for f in [filter_data(d,START,END),filter_data(d,END-pd.Timedelta(days=83),END)]:
        n,e=network_data(f); payload=graph_payload(n,e)
        assert all(r['rank']==1+int((n.associates>r['associates']).sum()) for r in payload['nodes'])
        assert "String(n.rank).padStart(2,'0')" not in graph_html(payload)
        assert 'Primary sector: ${n.sector}' not in graph_html(payload)


def test_all_client_harm_categories_and_chart():
    from data import HARM_CATEGORIES, harm_counts
    from charts import contextual_harm
    expected = {'Anti-social behaviour', 'Child criminal exploitation', 'Serious youth violence',
                'Child sexual exploitation', 'Racial abuse', 'Harmful sexual behaviour',
                'Modern slavery', 'Trafficking', 'Organised crime', 'Gang association',
                'Peer crime group association'}
    d = generate()
    assert len(HARM_CATEGORIES) == 11 and set(HARM_CATEGORIES) == expected
    assert set(d['harm'].indicator) == expected
    assert not d['harm'].duplicated().any()
    for f in [filter_data(d, START, END), filter_data(d, END-pd.Timedelta(days=83), END),
              filter_data(d, START-pd.Timedelta(days=1), START-pd.Timedelta(days=1))]:
        fig = contextual_harm(f)
        assert dict(zip(fig.data[0].y, fig.data[0].x)) == harm_counts(f).to_dict()
        assert len(fig.data[0].y) == 11


def test_compact_paired_chart_heights():
    from charts import most_involved, involvement, contextual_harm, sector_subject_chart
    f = filter_data(generate(), END-pd.Timedelta(days=83), END)
    assert most_involved(f).layout.height == 300
    assert trend(f, END-pd.Timedelta(days=83), END, 'Weekly').layout.height == 324
    assert involvement(f).layout.height == contextual_harm(f).layout.height == 350
    assert not sector_subject_chart(f, 'Washington').layout.showlegend


def test_sector_card_keeps_all_sectors_under_global_selection():
    from data import SECTORS, sector_selection, sector_subjects, sector_incident_records
    from charts import sector_subject_chart
    d=generate(); start=END-pd.Timedelta(days=83)
    for workstream,youth in [('All workstreams',False),('Op Gryphon',True)]:
        context=filter_data(d,start,END,'All sectors',workstream,youth)
        counts=sector_counts(context)
        for global_sector in SECTORS:
            filtered=filter_data(d,start,END,global_sector,workstream,youth)
            totals,selected=sector_selection(context,global_sector)
            assert selected==global_sector
            assert set(totals.index)==set(SECTORS)
            assert totals.sum()==metrics(context)[0]
            assert totals[global_sector]==metrics(filtered)[0]
            pie=donut(context,selected).data[0]
            assert dict(zip(pie.labels,pie.values))==counts.to_dict()
            assert list(pie.pull)==[.035 if name==selected and v>0 else 0 for name,v in zip(pie.labels,pie.values)]
            assert sector_subjects(context,selected).equals(sector_subjects(filtered,selected))
            other=next(s for s in SECTORS if s!=global_sector)
            _,selected=sector_selection(context,global_sector,other)
            assert selected==other
            expected=filter_data(d,start,END,other,workstream,youth)
            assert sector_subjects(context,selected).equals(sector_subjects(expected,selected))
            assert set(sector_incident_records(context,selected).incident_id)==set(expected['incidents'].incident_id)
            assert filtered['incidents'].sector.eq(global_sector).all()
            assert len(sector_subject_chart(context,selected).data[0].x)<=5


def test_sector_card_zero_incidents_in_selected_sector():
    from data import SECTORS, sector_selection, sector_subjects, sector_incident_records
    d=generate(); date=d['incidents'].date.min()
    context=filter_data(d,date,date)
    counts=sector_counts(context)
    assert counts.sum()>0
    empty_sector=next(s for s in SECTORS if counts[s]==0)
    totals,selected=sector_selection(context,empty_sector)
    assert selected==empty_sector and len(totals)==6
    assert totals[selected]==0 and totals.sum()>0
    assert sector_subjects(context,selected).empty
    assert sector_incident_records(context,selected).empty
    assert sum(donut(context,selected).data[0].values)==totals.sum()
    assert not any(donut(context,selected).data[0].pull)


def test_intervention_records_and_global_filters():
    from data import INTERVENTION_TYPES, intervention_counts, SECTORS, WORKSTREAMS
    d=generate(); actions=d['interventions']
    assert len(actions)==240 and actions.action_id.is_unique
    assert actions.equals(generate()['interventions'])
    assert set(actions.person_id)<=set(d['people'].person_id)
    assert set(actions.action_type)==set(INTERVENTION_TYPES)
    assert set(actions.sector)<=set(SECTORS) and set(actions.workstream)<=set(WORKSTREAMS)
    assert actions.date.between(START,END).all()
    start=END-pd.Timedelta(days=83)
    youth_ids=set(d['people'].loc[d['people'].age_group.eq('Youth'),'person_id'])
    for sector,workstream,youth in [('All sectors','All workstreams',False),('Washington','Op Gryphon',True),('Coalfields','Other',False),('All sectors','Op Capio',True)]:
        f=filter_data(d,start,END,sector,workstream,youth)
        expected=actions[actions.date.between(start,END)]
        if sector!='All sectors': expected=expected[expected.sector.eq(sector)]
        if workstream!='All workstreams': expected=expected[expected.workstream.eq(workstream)]
        if youth: expected=expected[expected.person_id.isin(youth_ids)]
        pd.testing.assert_frame_equal(f['interventions'],expected)
        assert intervention_counts(f).sum()==len(expected)
    # Actions can occur even when the linked person has no incident in that period.
    f=filter_data(d,start,END,'Washington')
    assert set(f['interventions'].person_id)-set(f['people'].person_id)


def test_intervention_counts_deduplication_and_chart():
    from data import INTERVENTION_TYPES, intervention_counts
    from charts import intervention_activity, contextual_harm
    d=generate(); start=END-pd.Timedelta(days=83)
    for f in [filter_data(d,START,END),filter_data(d,start,END),filter_data(d,start,END,'Washington','Op Gryphon',True),filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))]:
        counts=intervention_counts(f)
        assert list(counts.index)==INTERVENTION_TYPES
        assert counts.sum()==f['interventions'].action_id.nunique()
        duplicate={**f,'interventions':pd.concat([f['interventions'],f['interventions']])}
        assert intervention_counts(duplicate).equals(counts)
        fig=intervention_activity(f)
        assert dict(zip(fig.data[0].y,fig.data[0].x))==counts.to_dict()
        assert list(fig.data[0].x)==sorted(fig.data[0].x)
        assert fig.data[0].orientation=='h'
        assert fig.layout.height==contextual_harm(f).layout.height==350
        fig.to_json()


def test_case_records_and_filtering():
    from data import case_count, SECTORS, WORKSTREAMS
    d=generate(); cases=d['cases']
    assert len(cases)==90 and cases.case_id.is_unique
    pd.testing.assert_frame_equal(cases,generate()['cases'])
    assert set(cases.person_id)<=set(d['people'].person_id)
    assert set(cases.sector)<=set(SECTORS) and set(cases.workstream)<=set(WORKSTREAMS)
    assert cases.opened_date.between(START,END).all()
    start=END-pd.Timedelta(days=83)
    youth_ids=set(d['people'].loc[d['people'].age_group.eq('Youth'),'person_id'])
    for sector,workstream,youth in [('All sectors','All workstreams',False),('Washington','Op Gryphon',True),('Coalfields','Other',False),('All sectors','Op Capio',True)]:
        f=filter_data(d,start,END,sector,workstream,youth)
        expected=cases[cases.opened_date.between(start,END)]
        if sector!='All sectors': expected=expected[expected.sector.eq(sector)]
        if workstream!='All workstreams': expected=expected[expected.workstream.eq(workstream)]
        if youth: expected=expected[expected.person_id.isin(youth_ids)]
        pd.testing.assert_frame_equal(f['cases'],expected)
        assert case_count(f)==len(expected)


def test_case_count_distinct_and_empty():
    from data import case_count
    d=generate()
    f=filter_data(d,START,END)
    assert case_count(f)==90
    duplicate={**f,'cases':pd.concat([f['cases'],f['cases']])}
    assert case_count(duplicate)==90
    assert case_count(filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1)))==0


def test_age_pie_preserves_distinct_people_metrics():
    from data import age_counts
    from charts import incident_by_age, AGE
    d = generate()
    start = END-pd.Timedelta(days=83)
    for f in [filter_data(d,start,END),filter_data(d,start,END,'Washington','Op Gryphon',True),filter_data(d,START,END),filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))]:
        counts = age_counts(f)
        assert counts.sum() == metrics(f)[1]
        assert counts['Youth'] == metrics(f)[2]
        assert counts['Adult'] == metrics(f)[1]-metrics(f)[2]
        assert age_counts({**f,'people':pd.concat([f['people'],f['people']])}).equals(counts)
        pie=incident_by_age(f).data[0]
        assert dict(zip(pie.labels,pie.values))==counts.to_dict()
        assert list(pie.marker.colors)==[AGE[g] for g in pie.labels]
        incident_by_age(f).to_json()
    assert age_counts(filter_data(d,start,END)).to_dict()=={'Adult':43,'Youth':75}


def test_top_kpis_ties_and_empty():
    from data import top_categories, harm_counts
    d=generate(); start=END-pd.Timedelta(days=83)
    f=filter_data(d,start,END)
    assert top_categories(harm_counts(f)) == (('Anti-social behaviour','Serious youth violence'),16)
    assert top_categories(sector_counts(f)) == (('Sunderland East',),31)
    assert top_categories(pd.Series([0,0],index=['A','B'])) == ((),0)
    assert top_categories(pd.Series(dtype=int)) == ((),0)
    assert top_categories(pd.Series([2,3,3],index=['A','C','B'])) == (('B','C'),3)
    for sector in ['Washington','Sunderland West']:
        for youth in [False,True]:
            scoped=filter_data(d,start,END,sector,'Op Gryphon',youth)
            context=filter_data(d,start,END,'All sectors','Op Gryphon',youth)
            for counts in [harm_counts(scoped),sector_counts(context)]:
                leaders, n=top_categories(counts)
                assert n==counts.max()
                assert set(leaders)==(set(counts[counts.eq(n)].index) if n else set())


def test_new_synthetic_tables_are_deterministic_and_linked():
    from data import EDUCATION_STATUSES, SAFEGUARDING_TYPES, AGENCIES
    d=generate(); again=generate()
    youth=set(d['people'].loc[d['people'].age_group.eq('Youth'),'person_id'])
    assert set(d['education'].person_id)==youth
    assert d['education'].person_id.is_unique
    assert set(d['education'].status)<=set(EDUCATION_STATUSES)
    assert set(d['assessments'].person_id)<=youth
    assert set(d['assessments'].assessment_type)==set(SAFEGUARDING_TYPES)
    assert not d['assessments'].duplicated().any()
    notes=d['case_notes'].merge(d['cases'],on='case_id',validate='many_to_one')
    assert len(notes)==300 and notes.note_id.is_unique
    assert set(notes.agency)==set(AGENCIES)
    assert notes.date.ge(notes.opened_date).all() and notes.date.le(END).all()
    for key in ['education','assessments','case_notes']:
        pd.testing.assert_frame_equal(d[key],again[key])


def test_education_pie_counts_cohort_and_missing_status():
    from data import education_counts, EDUCATION_STATUSES
    from charts import education_status
    d=generate(); start=END-pd.Timedelta(days=83)
    for f in [filter_data(d,start,END),filter_data(d,start,END,'Washington','Op Gryphon',True),filter_data(d,START,END),filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))]:
        c=education_counts(f)
        assert list(c.index)==EDUCATION_STATUSES
        assert c.sum()==metrics(f)[2]
        assert education_counts({**f,'education':pd.concat([f['education'],f['education']])}).equals(c)
        fig=education_status(f)
        assert fig.data[0].type=='pie' and fig.data[0].hole==0
        assert dict(zip(fig.data[0].labels,fig.data[0].values))==c.to_dict()
        fig.to_json()
    f=filter_data(d,START,END)
    no_records={**f,'education':f['education'].iloc[:0]}
    assert education_counts(no_records)['Unknown']==93
    # Contradictory records must not count the youth twice.
    row=f['education'][f['education'].status.ne('Unknown')].iloc[0]
    conflict=pd.DataFrame([{'person_id':row.person_id,'status':'Unknown'}])
    c=education_counts({**f,'education':pd.concat([f['education'],conflict])})
    assert c.sum()==93 and c['Unknown']==education_counts(f)['Unknown']+1


def test_safeguarding_assessments_distinct_and_filtered():
    from data import safeguarding_counts, SAFEGUARDING_TYPES
    from charts import safeguarding_assessments
    d=generate(); start=END-pd.Timedelta(days=83)
    for f in [filter_data(d,start,END),filter_data(d,start,END,'Coalfields','Other',True),filter_data(d,START,END),filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))]:
        expected=d['assessments'][d['assessments'].person_id.isin(f['people'].person_id)]
        pd.testing.assert_frame_equal(f['assessments'],expected)
        counts=safeguarding_counts(f)
        assert list(counts.index)==SAFEGUARDING_TYPES
        assert counts.le(metrics(f)[2]).all()
        assert safeguarding_counts({**f,'assessments':pd.concat([expected,expected])}).equals(counts)
        fig=safeguarding_assessments(f)
        assert fig.data[0].orientation=='h'
        assert dict(zip(fig.data[0].y,fig.data[0].x))==counts.to_dict()
        assert list(fig.data[0].x)==sorted(counts.values)
        fig.to_json()


def test_case_notes_filter_by_note_date_and_case_scope():
    from data import agency_note_counts, AGENCIES
    from charts import case_notes_by_agency
    d=generate(); start=END-pd.Timedelta(days=83)
    notes=d['case_notes']; cases=d['cases']
    youth_ids=set(d['people'].loc[d['people'].age_group.eq('Youth'),'person_id'])
    for sector,workstream,youth in [('All sectors','All workstreams',False),('Washington','Op Gryphon',True),('Coalfields','Other',False),('All sectors','Op Capio',True)]:
        f=filter_data(d,start,END,sector,workstream,youth)
        eligible=cases
        if sector!='All sectors': eligible=eligible[eligible.sector.eq(sector)]
        if workstream!='All workstreams': eligible=eligible[eligible.workstream.eq(workstream)]
        if youth: eligible=eligible[eligible.person_id.isin(youth_ids)]
        expected=notes[notes.date.between(start,END)&notes.case_id.isin(eligible.case_id)]
        pd.testing.assert_frame_equal(f['case_notes'],expected)
        counts=agency_note_counts(f)
        assert counts.sum()==len(expected)
        assert set(counts.index)==set(AGENCIES)
        assert agency_note_counts({**f,'case_notes':pd.concat([expected,expected])}).equals(counts)
        fig=case_notes_by_agency(f)
        assert fig.data[0].orientation=='v'
        assert dict(zip(fig.data[0].x,fig.data[0].y))==counts.to_dict()
        assert list(fig.data[0].y)==sorted(counts.values,reverse=True)
        fig.to_json()
    f=filter_data(d,start,END)
    assert set(f['case_notes'].case_id)-set(f['cases'].case_id)
    empty=filter_data(d,START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))
    assert agency_note_counts(empty).sum()==0
    case_notes_by_agency(empty).to_json()
    extra=notes.iloc[[0]].assign(agency='Additional demo partner',note_id='EXTRA-1')
    updated={**f,'case_notes':pd.concat([f['case_notes'],extra])}
    assert agency_note_counts(updated)['Additional demo partner']==1
    case_notes_by_agency(updated).to_json()



def test_citywide_selection_ranking_and_supporting_records():
    from data import sector_selection, sector_subjects, sector_incident_records, ranked_subjects, person_sector
    from charts import sector_subject_chart
    raw=generate(); start=END-pd.Timedelta(days=83)
    for workstream,youth in [('All workstreams',False),('Op Gryphon',True)]:
        f=filter_data(raw,start,END,'All sectors',workstream,youth)
        counts,selected=sector_selection(f)
        assert selected=='All sectors'
        assert sector_selection(f,'Washington','All sectors')[1]=='All sectors'
        assert not any(donut(f,selected).data[0].pull)
        rows=sector_subjects(f,selected)
        assert rows.equals(ranked_subjects(f))
        assert set(sector_incident_records(f,selected).incident_id)==set(f['incidents'].incident_id)
        trace=sector_subject_chart(f,selected).data[0]
        assert list(trace.x)==rows.head(5).incidents.tolist()
        for i,r in enumerate(rows.head(5).itertuples(index=False)):
            assert len(sector_incident_records(f,selected,r.person_id))==r.incidents
            assert trace.customdata[i][1]=='<br>'.join(f'{s}: {n}' for s,n in person_sector(f,r.person_id).items())


def test_complete_associate_details_and_shared_records():
    raw=generate(); start=END-pd.Timedelta(days=83)
    outside=False; zero=False
    for sector,workstream,youth in [('All sectors','All workstreams',False),('Washington','Op Gryphon',True),('Coalfields','Other',False)]:
        f=filter_data(raw,start,END,sector,workstream,youth)
        nodes,edges=network_data(f); payload=graph_payload(nodes,edges,f)
        visible={n['id'] for n in payload['nodes']}
        person_ids=set(f['people'].person_id)
        incident_ids=set(f['incidents'].incident_id)
        for n in payload['nodes']:
            expected=edges.loc[edges.person_a.eq(n['id'])|edges.person_b.eq(n['id'])]
            expected_ids=set(expected.person_a)|set(expected.person_b); expected_ids.discard(n['id'])
            assert len(n['neighbours'])==n['associates']==len(expected_ids)
            assert {a['id'] for a in n['neighbours']}==expected_ids
            assert [a['shared'] for a in n['neighbours']]==sorted([a['shared'] for a in n['neighbours']],reverse=True)
            own=set(f['links'].loc[f['links'].person_id.eq(n['id']),'incident_id'])
            for a in n['neighbours']:
                other=set(f['links'].loc[f['links'].person_id.eq(a['id']),'incident_id'])
                ids={r['id'] for r in a['records']}
                assert ids==own&other&incident_ids
                assert len(a['records'])==len(ids)==a['shared']
                assert a['id'] in person_ids
                assert a['visible']==(a['id'] in visible)
                outside |= not a['visible']
                zero |= a['shared']==0
    assert outside and zero


def test_ranked_subject_cards_scope_and_escaping():
    from subject_list import subject_list_html
    from data import sector_subjects, subject_sector_data, person_sector
    f=filter_data(generate(), END-pd.Timedelta(days=83), END)
    for sector in ['All sectors','Coalfields']:
        markup=subject_list_html(f,sector)
        rows=sector_subjects(f,sector).head(5)
        assert markup.count('role="listitem"')==len(rows)
        scoped=subject_sector_data(f,sector)
        for row in rows.itertuples(index=False):
            assert 'subject-rank' not in markup
            assert f'>{row.name}</div>' in markup
            assert f'aria-label="{row.incidents} linked incidents"' in markup
            assert all(f'{s} ({n})' in markup for s,n in person_sector(scoped,row.person_id).items())
    f['people']=f['people'].assign(name='<script>unsafe</script>')
    markup=subject_list_html(f,'All sectors')
    assert '<script>' not in markup and '&lt;script&gt;unsafe&lt;/script&gt;' in markup


def test_permanent_association_panel_template():
    f=filter_data(generate(), END-pd.Timedelta(days=83), END)
    nodes,edges=network_data(f)
    markup=graph_html(graph_payload(nodes,edges,f))
    assert '<aside id="details" aria-label="Most associated">' in markup
    assert 'grid-template-columns:minmax(0,3fr) minmax(0,2fr)' in markup
    assert 'selectNode(' not in markup and 'resetFocus(' not in markup
    assert 'selectSubject(nodes[0].id)' not in markup and 'a.records' in markup
    assert 'records-dialog' in markup and 'node-limit' in markup


def test_demo_scenarios_and_selection_contract():
    d=generate(); f=filter_data(d,END-pd.Timedelta(days=83),END)
    assert len(f['incidents'])==113
    n,e=network_data(f); p=graph_payload(n,e,f)
    weights={r['shared'] for r in p['edges']}
    assert {0,1,2,3,4}.issubset(weights)
    assert {r['id'] for r in p['nodes']} >= {'P087','P111'}
    assert d['incidents'].incident_id.is_unique
    assert not d['links'].duplicated().any()
    assert not d['associations'].duplicated().any()
    assert set(d['links'].incident_id)==set(d['incidents'].incident_id)
    assert set(d['links'].person_id)<=set(d['people'].person_id)
    html=graph_html(p)
    assert 'if(click)selectSubject(n.id,true)' in html
    assert 'rankingScroll=detailBody.scrollTop' in html
    assert 'aria-pressed' in html
    assert 'renderPerson(n)' in html
    assert 'Ranked by distinct recorded associates' not in html


def test_involvement_types_and_local_role_rankings():
    from data import involvement_by_type_counts, role_scope, ranked_subjects, person_roles, sector_subjects, INVOLVEMENT_TYPES
    from charts import involvement_by_type
    from subject_list import subject_list_html
    f=filter_data(generate(),END-pd.Timedelta(days=83),END)
    original=f['links'].copy(deep=True)
    c=involvement_by_type_counts(f)
    assert list(c.index)==INVOLVEMENT_TYPES
    assert c.equals(involvement_by_type_counts({**f,'links':pd.concat([original,original])}))
    expected=original.merge(f['people'],on='person_id')
    for role in c.index:
        for age in c.columns:
            assert c.loc[role,age]==expected.loc[expected.involvement_type.eq(role)&expected.age_group.eq(age),'person_id'].nunique()
        selected=role_scope(f,role)
        assert selected['links'].involvement_type.eq(role).all()
        assert set(selected['incidents'].incident_id)==set(selected['links'].incident_id)
        ranks=ranked_subjects(selected)
        assert ranks.incidents.sum()==selected['links'][['incident_id','person_id']].drop_duplicates().shape[0]
        assert subject_list_html(f,'All sectors',role).count('role="listitem"')==min(5,len(ranks))
    assert original.equals(f['links'])
    fig=involvement_by_type(f); assert fig.layout.barmode=='group' and len(fig.data)==2
    assert list(fig.data[0].y)==list(c.Adult) and list(fig.data[1].y)==list(c.Youth)
    fig.to_json()
    empty=filter_data(generate(),START-pd.Timedelta(days=1),START-pd.Timedelta(days=1))
    assert involvement_by_type_counts(empty).sum().sum()==0
    involvement_by_type(empty).to_json()


def test_peer_payload_incident_scope_and_search_population():
    from association import peer_payload
    from data import relationship_types, recorded_pairs
    f=filter_data(generate(),END-pd.Timedelta(days=83),END)
    p=peer_payload(f)
    assert set(n['id'] for n in p['nodes'])==set(f['people'].person_id)
    assert len(p['initial'])==20
    assert all(len(n['neighbours'])==n['associates'] for n in p['nodes'])
    assert {(e['a'],e['b']) for e in p['edges']}==recorded_pairs(f)
    types=relationship_types(f)
    for e in p['edges']: assert e['types']==types[(e['a'],e['b'])]
    # Single-incident view must include every participant, even isolated ones.
    for iid in f['incidents'].incident_id.iloc[:15]:
        q=peer_payload(f,iid); links=f['links'][f['links'].incident_id.eq(iid)]
        ids=set(links.person_id)
        assert set(q['initial'])==ids=={n['id'] for n in q['nodes']}
        assert {(e['a'],e['b']) for e in q['edges']}=={(a,b) for a,b in recorded_pairs(f) if a in ids and b in ids}
        for n in q['nodes']:
            assert n['roles']==sorted(set(links.loc[links.person_id.eq(n['id']),'involvement_type']))
            assert len(n['neighbours'])==n['associates']
    # No association is manufactured by co-involvement.
    isolated={**f,'associations':f['associations'].iloc[:0]}
    q=peer_payload(isolated,f['incidents'].incident_id.iloc[0])
    assert q['nodes'] and not q['edges'] and all(n['associates']==0 for n in q['nodes'])


def test_multiple_relationship_types_deduplicate_pairs():
    from data import relationship_types, association_count, involvement_rows
    f=filter_data(generate(),END-pd.Timedelta(days=83),END)
    a=f['associations'].iloc[0]
    extra=pd.DataFrame([{'person_a':a.person_b,'person_b':a.person_a,'association_type':'Additional demo type'}])
    changed={**f,'associations':pd.concat([f['associations'],extra],ignore_index=True)}
    assert association_count(f)==association_count(changed)
    assert 'Additional demo type' in relationship_types(changed)[tuple(sorted((a.person_a,a.person_b)))]
    missing=involvement_rows(pd.DataFrame({'incident_id':['I1'],'person_id':['P1']}))
    assert missing.involvement_type.iloc[0]=='Unknown'


def test_final_hotspot_tooltip_counts_distinct_people():
    d=generate()
    for youth in [False,True]:
        f=filter_data(d,END-pd.Timedelta(days=83),END,youth_only=youth)
        trace=hotspot(f).data[0]
        for location,n,people,y,a in trace.customdata:
            ids=f['incidents'].loc[f['incidents'].location.eq(location),'incident_id']
            pids=f['links'].loc[f['links'].incident_id.isin(ids),'person_id']
            participants=f['people'][f['people'].person_id.isin(pids)]
            assert int(n)==ids.nunique()
            assert int(people)==participants.person_id.nunique()==int(y)+int(a)
            assert int(y)==participants.age_group.eq('Youth').sum()
            assert int(a)==participants.age_group.eq('Adult').sum()
        assert 'customdata[4]' in trace.hovertemplate
        duplicate={**f,'links':pd.concat([f['links'],f['links']])}
        assert hotspot(duplicate).data[0].customdata.tolist()==trace.customdata.tolist()


def test_curated_final_demo_and_dialog_filter():
    from pathlib import Path
    from data import person_roles, relationship_types, sector_subjects
    from association import peer_payload
    d=generate(); f=filter_data(d,END-pd.Timedelta(days=83),END)
    assert f['incidents'].groupby('site_id').incident_id.nunique().max()>=10
    assert {'Suspect','Witness','Victim'}<=set(person_roles(f,'P087').index)
    p=peer_payload(f,'DEMO-0163')
    assert len(p['nodes'])==4
    assert {role for n in p['nodes'] for role in n['roles']}=={'Suspect','Witness','Victim','Other'}
    assert relationship_types(f)[('P086','P087')]==['Friend']
    app=Path(__file__).resolve().parents[1].joinpath('app.py').read_text()
    assert app.count("st.selectbox('Involvement type'")==1
    assert app.index("st.selectbox('Involvement type'")<app.index("with st.container(border=True,key='sector_overview')")
    assert 'subject_list_html(sector_context, chosen_sector)' in app
    assert 'subject_role' not in app


def test_population_summary_counts_and_empty_state():
    from subject_list import people_summary_html
    from data import age_counts
    for f in (filter_data(generate(), END-pd.Timedelta(days=83), END),
              filter_data(generate(), END-pd.Timedelta(days=83), END, youth_only=True),
              filter_data(generate(), START-pd.Timedelta(days=1), START-pd.Timedelta(days=1))):
        counts=age_counts(f); total=int(counts.sum()); markup=people_summary_html(f)
        assert f'>{total:,}</div>' in markup
        for g in ['Adult','Youth']:
            assert f'>{counts[g]:,}</div>' in markup
            if total: assert f'{counts[g]/total:.1%}' in markup
        assert 'age-strip' not in markup


def test_associate_summaries_use_full_distinct_neighbours():
    from association import peer_payload
    from collections import Counter
    from data import relationship_types
    f=filter_data(generate(), END-pd.Timedelta(days=83), END)
    p=peer_payload(f)
    for n in p['nodes']:
        expected=Counter(t for a in n['neighbours'] for t in set(a['types']))
        assert {x['type']:x['count'] for x in n['type_summary']}==expected
        assert n['most_shared']==[{k:a[k] for k in ('id','name','shared')} for a in n['neighbours'] if a['shared']>0][:2]
        assert len(n['neighbours'])==n['associates']
    from pathlib import Path
    app=Path(__file__).resolve().parents[1].joinpath('app.py').read_text()
    assert "st.selectbox('Incident'," not in app
    assert "st.subheader('People by age'" not in app
    assert "people_summary_html(filtered)" in app
    assert app.index("st.subheader('Association map')")<app.index("st.subheader('People & involvement'")


def test_association_controls_in_diagram_footer():
    from pathlib import Path
    from html.parser import HTMLParser
    class Parents(HTMLParser):
        def __init__(self):
            super().__init__(); self.stack=[]; self.paths={}
        def handle_starttag(self, tag, attrs):
            attrs=dict(attrs); ident=attrs.get('id')
            if ident: self.paths[ident]=[i for _,i in self.stack if i]
            if tag not in {'meta','input','br','img','link','hr'}: self.stack.append((tag,ident))
        def handle_endtag(self,tag):
            for i in range(len(self.stack)-1,-1,-1):
                if self.stack[i][0]==tag: self.stack=self.stack[:i]; break
    template=Path(__file__).resolve().parents[1].joinpath('association.html').read_text()
    parser=Parents(); parser.feed(template)
    for ident in ['map-scope','node-limit','node-count','reset-map','overview-map','slider-min','slider-max']:
        assert 'graph-footer' in parser.paths[ident]
        assert 'graph-panel' in parser.paths[ident]
    assert 'graph-panel' in parser.paths['network']
    assert 'graph-panel' not in parser.paths['details']
    assert template.index('<svg id="network"') < template.index('<div id="graph-footer"')


def test_demo_text_is_complete_and_unique():
    from association import peer_payload
    from data import generate, SITE_NAMES
    d=generate()
    assert d['people'].name.nunique()==150
    assert not d['people'].name.str.contains('Demo person',case=False).any()
    assert d['incidents'].location.nunique()==36
    assert not d['incidents'].location.str.contains('Demo site',case=False).any()
    for table,field in [('incidents','summary'),('incidents','incident_type'),('interventions','description'),('cases','summary'),('case_notes','note_text'),('markers','marker_type')]:
        assert d[table][field].str.strip().ne('').all()
        assert d[table][field].nunique()>1
    p=peer_payload(filter_data(d,END-pd.Timedelta(days=83),END))
    records=[r for n in p['nodes'] for a in n['neighbours'] for r in a['records']]
    assert records and all(r['summary'] and r['incident_type'] for r in records)


def test_sector_legend_uses_donut_palette_and_theme_config():
    from pathlib import Path
    import tomllib
    from data import COLORS
    from charts import donut, hotspot
    root=Path(__file__).resolve().parents[1]
    conf=tomllib.loads((root/'.streamlit/config.toml').read_text())
    assert 'theme' not in conf
    f=filter_data(generate(),END-pd.Timedelta(days=83),END)
    for sector in COLORS:
        p=donut(f,sector).data[0]
        assert dict(zip(p.labels,p.marker.colors))==COLORS
    assert hotspot(f).layout.map.style=='carto-positron'
    app=(root/'app.py').read_text()
    assert 'COLORS[name]' in app and 'var(--sector-color) !important' in app
    assert 'dashboard-footer {text-align:center' in app


def test_native_appearance_and_population_alignment():
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    app=(root/'app.py').read_text()
    network=(root/'association.html').read_text()
    assert not (root/'theme_bridge.js').exists()
    for source in (app, network):
        for obsolete in ('prefers-color-scheme', 'data-dashboard-theme', 'dashboard_effective_theme', 'syncTheme', 'themeObserver', 'matchMedia('):
            assert obsolete not in source
    assert 'var(--st-text-color,currentColor)' in app
    assert 'hotspot(filtered)' in app
    assert '.population-summary > div:nth-child(2) {text-align:center;}' in app
    assert '.population-summary > div:last-child {text-align:right;}' in app
    for key in ('filter_card','sector_overview','hotspots_card','trend_card','association_card','population_card','education_card','harm_card','safeguarding_card','intervention_card','agency_card'):
        assert f'.st-key-{key}' in app and f"key='{key}'" in app


def test_branded_header_and_native_toolbar():
    from pathlib import Path
    import ast
    import tomllib
    root = Path(__file__).resolve().parents[1]
    app = (root / 'app.py').read_text()
    ast.parse(app)
    config = tomllib.loads((root / '.streamlit/config.toml').read_text())
    assert config['client']['toolbarMode'] == 'auto'
    assert "'About':" in app and 'Not for operational use.' in app
    assert app.index('<h1>Community Safety Analytics</h1>') < app.index('>Multi-agency dashboard</div>') < app.index("with st.container(border=True,key='filter_card')")
    assert 'dashboard-fictional-status' not in app and '>Fictional data<' not in app
    assert 'Demonstration only · All people, events and sites are fictional' not in app
    assert 'stAppDeployButton' in app and "'Report a bug': 'https://github.com/streamlit/streamlit/issues/new/choose'" in app
    assert '<footer class="dashboard-footer">Northumbria Police Dashboard Prototype © Htut Myat Oo 2026.</footer>' in app
    assert 'dashboard-footer {text-align:center' in app


def test_brand_mounts_in_native_toolbar_not_page_body():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    app = (root / 'app.py').read_text()
    assert '_TOOLBAR_BRAND' in app and "'toolbar_brand': _TOOLBAR_BRAND" in app
    assert 'header.appendChild(brand)' in app
    assert '[data-testid="stHeader"]' in app
    assert 'header.replaceChildren' not in app and 'header.innerHTML' not in app
    assert 'pointer-events:none' in app and 'return () => brand.remove()' in app
    assert 'dashboard-brand-icon' in app and 'viewBox="0 0 24 24"' in app


def test_native_menu_and_toolbar_spacing():
    from pathlib import Path
    app = (Path(__file__).resolve().parents[1] / 'app.py').read_text()
    assert 'height:72px;min-height:72px' in app and 'padding:80px' in app
    assert 'height:80px;min-height:80px' in app and 'padding:88px' in app
    for obsolete in ('DASHBOARD_GITHUB_URL', 'dashboard-github-menu-item', 'github.com/htutmyatoo', 'window.open('):
        assert obsolete not in app
    assert 'youth peer-group mapping' in app and 'Not for operational use.' in app


def test_no_theme_callbacks_or_toolbar_observers():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    app = (root / 'app.py').read_text()
    network = (root / 'association.html').read_text()
    for obsolete in ('MutationObserver', 'ResizeObserver', 'setTimeout(', 'setInterval(', 'setStateValue', 'on_mode_change', 'st.context.theme', 'dashboard_theme_sync'):
        assert obsolete not in app
    assert 'window.parent.document' not in network and 'MutationObserver' not in network
    assert 'ResizeObserver' in network  # existing graph layout responsiveness
    assert 'max_entries=12' in app and 'cached_peer_html(filtered)' in app
