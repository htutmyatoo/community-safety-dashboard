"""Compact, escaped HTML for the sector card's ranked subject preview."""
from html import escape
from data import sector_subjects, subject_sector_data, person_sector, person_roles, role_scope


def subject_list_html(data, sector, role="All types"):
    full_scope = subject_sector_data(data, sector)
    data = role_scope(data, role)
    scoped = subject_sector_data(data, sector)
    rows = sector_subjects(data, sector).head(5)
    parts = ['<div class="subject-list" role="list" aria-label="Top subjects by linked incidents">',
             '<div class="subject-list-head"><span>Subject</span><span>Incidents</span></div>']
    for row in rows.itertuples(index=False):
        breakdown = ' · '.join(f'{s} ({n})' for s, n in person_sector(scoped, row.person_id).items())
        roles = ' · '.join(f'{r}: {n}' for r,n in person_roles(full_scope,row.person_id).items())
        colour = '#B65A16' if row.age_group == 'Youth' else '#183B63'
        age_token = 'youth' if row.age_group == 'Youth' else 'adult'
        parts.append(f'<div class="subject-row" role="listitem" style="--subject-accent:{colour};--subject-text:var(--dash-{age_token})">'
                     '<span class="subject-accent" aria-hidden="true"></span>'
                     '<div class="subject-main">'
                     f'<div class="subject-name">{escape(str(row.name))}</div>'
                     f'<div class="subject-meta">{escape(str(row.age_group))} · {escape(breakdown)}</div>'
                     f'<div class="subject-meta">{escape(roles if role == "All types" else "All roles: " + roles)}</div></div>'
                     f'<span class="subject-count" aria-label="{int(row.incidents)} linked incidents">{int(row.incidents):,}</span></div>')
    parts.append('</div>')
    return ''.join(parts)


def people_summary_html(data):
    """Independent distinct age totals, never a sum of role counts."""
    from data import age_counts
    counts = age_counts(data)
    total = int(counts.sum())
    parts = ['<div class="population-summary" aria-label="Distinct people by age">']
    for label, value, colour in [('People involved', total, 'var(--dash-text)'),
                                 ('Adults', int(counts['Adult']), 'var(--dash-adult)'),
                                 ('Youths', int(counts['Youth']), 'var(--dash-youth)')]:
        parts.append(f'<div><div class="label">{label}</div><div class="value" style="color:{colour}">{value:,}</div>')
        if label != 'People involved':
            parts.append(f'<div class="share">{value/total:.1%}</div>' if total else '<div class="share">—</div>')
        parts.append('</div>')
    parts.append('</div>')
    return ''.join(parts)
