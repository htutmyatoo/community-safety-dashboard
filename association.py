"""Self-contained draggable SVG network for synthetic demonstration records."""
import json
from collections import Counter
from pathlib import Path


def graph_payload(nodes, edges, data=None, visible_ids=None):
    if nodes.empty or (edges.empty and visible_ids is None):
        return {'nodes': [], 'edges': []}
    ordered = nodes[nodes.associates.gt(0)].sort_values(['associates','person_id'],ascending=[False,True])
    ranks = ordered.set_index('person_id').associates.rank(method='min',ascending=False).astype(int)
    if visible_ids is None:
        visible = ordered.head(20).person_id.tolist()
    else:
        visible = list(dict.fromkeys(visible_ids))
        ranks = nodes.set_index('person_id').associates.rank(method='min',ascending=False).astype(int)
    sub = edges[edges.person_a.isin(visible) & edges.person_b.isin(visible)]
    n = nodes.set_index('person_id').loc[visible]
    payload = {
        'nodes': [{'id':str(v),'name':str(n.loc[v,'name']), 'age':str(n.loc[v,'age_group']),
                   'rank':int(ranks.loc[v]), 'associates':int(n.loc[v,'associates']), 'incidents':int(n.loc[v,'incidents']),
                   'sector':str(n.loc[v,'primary_sector']) if 'primary_sector' in n else '—'} for v in visible],
        'edges': [{'a':str(a),'b':str(b),'shared':int(c)} for a,b,c in sub[['person_a','person_b','shared_incidents']].itertuples(index=False,name=None)]
    }
    # Full recorded neighbours for each displayed person, not just visible edges.
    # Optional detail records come only from the same filtered dataset.
    all_nodes = nodes.drop_duplicates('person_id').set_index('person_id')
    visible_set = set(visible)
    neighbours = {v: [] for v in visible}
    person_incidents = {}
    incident_meta = {}
    if data is not None:
        person_incidents = {p: set(g.incident_id) for p, g in data['links'].groupby('person_id')}
        for r in data['incidents'].drop_duplicates('incident_id').itertuples(index=False):
            incident_meta[r.incident_id] = {'id': str(r.incident_id), 'date': r.date.strftime('%Y-%m-%d'),
                                           'location': str(r.location), 'sector': str(r.sector), 'workstream': str(r.workstream),
                                           'summary': str(getattr(r, 'summary', '')), 'incident_type': str(getattr(r, 'incident_type', ''))}
    for a, b, count in edges[['person_a','person_b','shared_incidents']].itertuples(index=False, name=None):
        if a not in visible_set and b not in visible_set:
            continue
        shared_ids = person_incidents.get(a, set()) & person_incidents.get(b, set())
        records = sorted((incident_meta[i] for i in shared_ids if i in incident_meta), key=lambda r: (r['date'], r['id']), reverse=True)
        for owner, other in ((a,b),(b,a)):
            if owner not in neighbours or other not in all_nodes.index:
                continue
            row = all_nodes.loc[other]
            neighbours[owner].append({'id': str(other), 'name': str(row['name']), 'age': str(row['age_group']),
                                       'shared': int(count), 'visible': other in visible_set,
                                       'records': records if data is not None else None})
    for node in payload['nodes']:
        node['neighbours'] = sorted(neighbours[node['id']], key=lambda r: (-r['shared'], r['name'], r['id']))
    return payload



def graph_html(payload):
    # Escape script-closing sequences even though the data is synthetic.
    encoded = json.dumps(payload, ensure_ascii=True).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    template = Path(__file__).with_name('association.html').read_text(encoding='utf-8')
    return template.replace('__NETWORK_PAYLOAD__', encoded)


def peer_payload(data, incident_id=None):
    """Incident mode includes isolates; overview searches the entire filtered cohort.
    Counts/records always use the global reporting cohort, never inferred links.
    """
    from data import network_data, person_sector, relationship_types, involvement_rows
    nodes, edges = network_data(data)
    nodes['primary_sector'] = nodes.person_id.map(lambda p: next(iter(person_sector(data,p).index), '—'))
    ordered = nodes.sort_values(['associates','person_id'],ascending=[False,True]).person_id.tolist()
    if incident_id is not None:
        participants = involvement_rows(data['links'])
        participants = participants[participants.incident_id.eq(incident_id)]
        roles = participants.groupby('person_id').involvement_type.agg(lambda s: sorted(set(s))).to_dict()
        ids = [p for p in ordered if p in roles]
    else:
        roles = {}; ids = ordered
    all_graph = graph_payload(nodes, edges, data, visible_ids=ids)
    types = relationship_types(data)
    role_rows = involvement_rows(data['links'])
    by_link = role_rows.groupby(['incident_id','person_id']).involvement_type.agg(lambda s: ', '.join(sorted(set(s)))).to_dict()
    for e in all_graph['edges']:
        e['types'] = types.get(tuple(sorted((e['a'],e['b']))), ['Unknown'])
    for n in all_graph['nodes']:
        n['roles'] = roles.get(n['id'], [])
        for a in n['neighbours']:
            a['types'] = types.get(tuple(sorted((n['id'],a['id']))), ['Unknown'])
            a['records'] = [{**r, 'roles': f"{n['name']}: {by_link.get((r['id'],n['id']), 'Unknown')} · {a['name']}: {by_link.get((r['id'],a['id']), 'Unknown')}"} for r in (a['records'] or [])]
    for n in all_graph['nodes']:
        counts = Counter(t for a in n['neighbours'] for t in set(a.get('types', ['Unknown'])))
        n['type_summary'] = [{'type':t,'count':v} for t,v in sorted(counts.items(),key=lambda x:(-x[1],x[0]))]
        n['most_shared'] = [{k:a[k] for k in ('id','name','shared')} for a in n['neighbours'] if a['shared']>0][:2]
    if incident_id is None:
        initial = [n['id'] for n in all_graph['nodes'] if n['associates']>0][:20]
        if not initial: initial = ids[:20]
    else:
        initial = ids
    return {**all_graph, 'initial':initial, 'mode':'incident' if incident_id is not None else 'overview'}
