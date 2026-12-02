"""Plotly charts for the reference dashboard."""
from textwrap import wrap
from html import escape
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from data import age_counts, COLORS, sector_counts, trend_counts, involvement_counts, intervention_counts, harm_counts, ranked_subjects, person_sector, sector_subjects, education_counts, safeguarding_counts, agency_note_counts, EDUCATION_STATUSES

NAVY='#183B63'; ORANGE='#B65A16'; BLUE='#2C70C9'; GRID='rgba(130,148,168,0.25)'
AGE={'Youth':ORANGE,'Adult':NAVY}


def base(fig, height=320, margin=None):
    fig.update_layout(height=height, margin=margin or dict(l=12,r=12,t=12,b=12),
        paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Arial, sans-serif',size=12),
        hoverlabel=dict(font_size=12),showlegend=False)
    return fig


def donut(data, selected=None):
    counts=sector_counts(data)
    fig=go.Figure(go.Pie(labels=counts.index, values=counts.values, hole=.72, sort=False,
        marker=dict(colors=[COLORS[s] for s in counts.index],line=dict(color='rgba(140,155,173,.45)',width=2)),
        pull=[.035 if s == selected and v > 0 else 0 for s,v in counts.items()],
        textinfo='none',hovertemplate='%{label}<br>%{value} incidents · %{percent}<extra></extra>'))
    fig.add_annotation(x=.5,y=.55,text=f'<b>{counts.sum():,}</b>',font=dict(size=32),showarrow=False)
    fig.add_annotation(x=.5,y=.40,text='incidents',font=dict(size=12),showarrow=False)
    return base(fig,300,dict(l=8,r=8,t=4,b=4))


def incident_by_age(data):
    """Pie of distinct involved people; a person is counted in only one age group."""
    counts = age_counts(data)
    fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, sort=False,
        marker=dict(colors=[AGE[group] for group in counts.index], line=dict(color='white', width=2)),
        textinfo='percent+value', textposition='inside', insidetextfont=dict(color='white', size=15),
        hovertemplate='%{label}<br>%{value} people · %{percent}<extra></extra>'))
    base(fig, 330, dict(l=12,r=12,t=10,b=40))
    fig.update_layout(showlegend=True, legend=dict(orientation='h', x=.5, xanchor='center', y=-.06, yanchor='top'))
    return fig


def trend(data,start,end,frequency):
    df=trend_counts(data,start,end,frequency)
    freq={'Daily':'D','Weekly':'W-SUN','Monthly':'M'}[frequency]
    bins=pd.period_range(pd.Timestamp(start),pd.Timestamp(end),freq=freq)
    ranges=[f'{max(pd.Timestamp(start), p.start_time):%d %b %Y} – {min(pd.Timestamp(end), p.end_time):%d %b %Y}' for p in bins]
    fig=go.Figure(go.Scatter(x=df.period,y=df.incidents,mode='lines+markers',name='Incidents',line=dict(color=BLUE,width=3),
        marker=dict(size=5,color=BLUE),fill='tozeroy',fillcolor='rgba(44,112,201,.09)',
        customdata=ranges,hovertemplate='%{customdata}<br>%{y} incidents<extra></extra>'))
    fig.update_xaxes(showgrid=False, tickformat='%d %b' if frequency!='Monthly' else '%b %y',nticks=8)
    fig.update_yaxes(gridcolor=GRID, rangemode='tozero',tickformat=',d',title=None,zeroline=False)
    return base(fig,324,dict(l=40,r=15,t=12,b=35))


def most_involved(data):
    return ranked_bars(ranked_subjects(data).head(10), data, height=300)


def sector_subject_chart(data, sector):
    return ranked_bars(sector_subjects(data, sector).head(5), data, height=270, sector=None if sector == 'All sectors' else sector)


def ranked_bars(rows, data, height=340, sector=None):
    labels=[f'{r.rank}. {r.name}' for r in rows.itertuples(index=False)]
    breakdown=[sector if sector is not None else '<br>'.join(f'{s}: {n}' for s,n in person_sector(data,pid).items()) for pid in rows.person_id]
    fig=go.Figure(go.Bar(x=rows.incidents,y=labels,orientation='h',
        marker_color=[AGE[a] for a in rows.age_group],text=rows.incidents,textposition='outside',cliponaxis=False,
        customdata=list(zip(rows.age_group,breakdown)),
        hovertemplate='%{y}<br>%{customdata[0]}<br>%{x} linked incidents<br>%{customdata[1]}<extra></extra>'))
    fig.update_xaxes(title='Linked incidents',gridcolor=GRID,rangemode='tozero',range=[0,max(1,int(rows.incidents.max()) if len(rows) else 0)*1.22],tickformat=',d',dtick=1 if len(rows) and rows.incidents.max()<=10 else None)
    fig.update_yaxes(type='category',categoryorder='array',categoryarray=labels,autorange='reversed',automargin=True,showgrid=False)
    return base(fig,height,dict(l=12,r=20,t=8,b=45))


def involvement(data):
    counts = involvement_counts(data)
    fig=go.Figure(go.Bar(x=counts.index,y=counts.values,marker_color=BLUE,text=counts.values,
        textposition='outside',cliponaxis=False,hovertemplate='%{x} linked incidents<br>%{y} people<extra></extra>'))
    fig.update_xaxes(title='Linked incidents per person',type='category',categoryorder='array',categoryarray=list(counts.index),showgrid=False)
    fig.update_yaxes(title='People',gridcolor=GRID,rangemode='tozero',range=[0,max(1,int(counts.max()))*1.24],tickformat=',d')
    return base(fig,350,dict(l=48,r=15,t=15,b=55))


def intervention_activity(data):
    counts = intervention_counts(data).sort_values(ascending=True, kind='stable')
    fig = go.Figure(go.Bar(x=counts.values, y=counts.index, orientation='h',
        marker_color=BLUE, text=counts.values, textposition='outside', cliponaxis=False,
        hovertemplate='%{y}<br>%{x} recorded actions<extra></extra>'))
    fig.update_xaxes(title='Recorded actions', gridcolor=GRID, rangemode='tozero',
        range=[0, max(1, int(counts.max()))*1.23], tickformat=',d',
        dtick=1 if counts.max() <= 10 else None)
    fig.update_yaxes(automargin=True, showgrid=False)
    return base(fig,350,dict(l=12,r=18,t=10,b=42))


def contextual_harm(data):
    counts = harm_counts(data).sort_values(ascending=True,kind='stable')
    fig=go.Figure(go.Bar(x=counts.values,y=counts.index,orientation='h',marker_color='#0F766E',text=counts.values,
        textposition='outside',cliponaxis=False,hovertemplate='%{y}<br>%{x} youths<extra></extra>'))
    fig.update_xaxes(title='Youths with recorded indicator',gridcolor=GRID,rangemode='tozero',range=[0,max(1,int(counts.max()))*1.23],tickformat=',d')
    fig.update_yaxes(automargin=True,showgrid=False,tickfont=dict(size=11))
    return base(fig,350,dict(l=12,r=18,t=10,b=42))


def hotspot(data):
    df=data['incidents'].groupby(['site_id','location','sector','lat','lon'],as_index=False).incident_id.nunique().rename(columns={'incident_id':'count'})
    if df.empty: return base(go.Figure(),324)
    # Distinct participants at each site, deduplicated across repeated incidents.
    participants = (data['links'][['incident_id','person_id']].drop_duplicates()
        .merge(data['incidents'][['incident_id','site_id']].drop_duplicates(), on='incident_id')
        .merge(data['people'][['person_id','age_group']].drop_duplicates(), on='person_id'))
    age_counts = participants.groupby(['site_id','age_group']).person_id.nunique().unstack(fill_value=0)
    for age in ['Youth','Adult']:
        df[age] = df.site_id.map(age_counts[age] if age in age_counts else pd.Series(dtype=int)).fillna(0).astype(int)
    df['people'] = df.site_id.map(participants.groupby('site_id').person_id.nunique()).fillna(0).astype(int)
    df=df.sort_values('count',ascending=False)
    size=24+24*np.sqrt(df['count']/df['count'].max())
    fig=go.Figure(go.Scattermap(lat=df.lat,lon=df.lon,mode='markers+text',
        marker=dict(size=size,color=BLUE,opacity=.85),
        text=df['count'].astype(str),textposition='middle center',
        textfont=dict(size=12,color='white'),
        customdata=df[['location','count','people','Youth','Adult']].to_numpy(),
        hovertemplate='<b>%{customdata[0]}</b><br>%{customdata[1]} incidents · %{customdata[2]} people<br>%{customdata[3]} youth · %{customdata[4]} adults<extra></extra>'))
    fig.update_layout(map=dict(style='carto-positron',center=dict(lat=54.89,lon=-1.44),zoom=10))
    return base(fig,324,dict(l=0,r=0,t=0,b=0))



EDUCATION_COLORS = dict(zip(EDUCATION_STATUSES, ['#183B63','#D99A38','#B65A16','#0F766E','#8292A6']))
AGENCY_COLORS = {'Northumbria Police': NAVY, 'Together for Children': '#0F766E', 'Local Authority': '#527B93'}


def education_status(data):
    counts = education_counts(data)
    fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, sort=False, hole=0,
        marker=dict(colors=[EDUCATION_COLORS[s] for s in counts.index], line=dict(color='rgba(140,155,173,.45)',width=2)),
        textinfo='value+percent', textposition='inside', insidetextfont=dict(color='white',size=12),
        hovertemplate='%{label}<br>%{value} youths · %{percent}<extra></extra>'))
    base(fig,330,dict(l=8,r=8,t=6,b=85))
    fig.update_layout(showlegend=True, legend=dict(orientation='h',x=.5,xanchor='center',y=-.04,yanchor='top',font=dict(size=11)),
                      uniformtext=dict(minsize=10,mode='hide'))
    return fig


def safeguarding_assessments(data):
    counts = safeguarding_counts(data).sort_values(ascending=True,kind='stable')
    fig = go.Figure(go.Bar(x=counts.values,y=counts.index,orientation='h',marker_color='#0F766E',
        text=counts.values,textposition='outside',cliponaxis=False,
        hovertemplate='%{y}<br>%{x} youths<extra></extra>'))
    fig.update_xaxes(title='Youths with recorded assessment or action',gridcolor=GRID,rangemode='tozero',
                     range=[0,max(1,int(counts.max()))*1.23],tickformat=',d',dtick=1 if counts.max()<=10 else None)
    fig.update_yaxes(automargin=True,showgrid=False,tickfont=dict(size=11))
    return base(fig,350,dict(l=12,r=18,t=10,b=42))


def case_notes_by_agency(data):
    counts = agency_note_counts(data)
    labels = ['<br>'.join(escape(part) for part in wrap(str(a),width=16)) for a in counts.index]
    fig = go.Figure(go.Bar(x=counts.index,y=counts.values,orientation='v',
        marker_color=[AGENCY_COLORS.get(a,'#8476B7') for a in counts.index],
        text=counts.values,textposition='outside',cliponaxis=False,
        hovertemplate='%{x}<br>%{y} case notes<extra></extra>'))
    fig.update_xaxes(type='category',categoryorder='array',categoryarray=list(counts.index),
                     tickmode='array',tickvals=list(counts.index),ticktext=labels,showgrid=False,automargin=True)
    fig.update_yaxes(title='Recorded case notes',gridcolor=GRID,rangemode='tozero',
                     range=[0,max(1,int(counts.max()))*1.23],tickformat=',d',dtick=1 if counts.max()<=10 else None)
    return base(fig,350,dict(l=48,r=12,t=15,b=62))


def involvement_by_type(data, height=330):
    from data import involvement_by_type_counts
    counts = involvement_by_type_counts(data)
    fig = go.Figure()
    for age in ['Adult','Youth']:
        fig.add_bar(name=age, x=counts.index, y=counts[age], marker_color=AGE[age], marker_line_color='rgba(145,173,207,.8)', marker_line_width=1,
                    text=[str(v) if v else '' for v in counts[age]], textposition='outside', cliponaxis=False,
                    hovertemplate='%{x}<br>'+age+': %{y} people<extra></extra>')
    base(fig,height,dict(l=38,r=12,t=20,b=55))
    fig.update_layout(barmode='group',showlegend=True,legend=dict(orientation='h',x=.5,xanchor='center',y=-.18,yanchor='top'))
    fig.update_yaxes(gridcolor=GRID,range=[0,max(1,int(counts.max().max()))*1.22],tickformat=',d')
    fig.update_xaxes(type='category',tickfont=dict(size=10))
    return fig
