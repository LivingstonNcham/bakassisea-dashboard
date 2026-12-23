import datetime as dt
import os

import numpy as np
import pandas as pd
import streamlit as st

import bakassisea_core as core

HERE = os.path.dirname(os.path.abspath(__file__))
st.set_page_config(page_title='BakassiSea', page_icon='🌊', layout='wide')

DAYS_FR = ['lun', 'mar', 'mer', 'jeu', 'ven', 'sam', 'dim']
MONTHS_FR = ['janv', 'févr', 'mars', 'avr', 'mai', 'juin', 'juil', 'août', 'sept', 'oct', 'nov', 'déc']


def fmt(d, lang):
    if lang == 'fr':
        return '%s %d %s' % (DAYS_FR[d.weekday()], d.day, MONTHS_FR[d.month - 1])
    return d.strftime('%a %d %b')


T = {
    'en': {
        'title': 'BakassiSea: daily sea-state guide for the Bakassi coast',
        'sub': 'A free guide for small-scale fishers. Draft version.',
        'pages': {'today': 'Today', 'tide': 'Tide and currents', 'climate': 'Climate', 'about': 'About and limits'},
        'today': 'Today', 'next': 'Next 5 days',
        'tide': 'Tide today and tomorrow (Point A)', 'high': 'high water', 'low': 'low water',
        'how': 'How the colours are decided',
        'SAFE': 'SAFE', 'CAUTION': 'CAUTION', 'AVOID': 'AVOID', 'NO DATA': 'NO DATA',
        'do_SAFE': 'Normal conditions.', 'do_CAUTION': 'Stay close to shore.', 'do_AVOID': 'Do not go out.', 'do_NO DATA': 'No data. Check again later.',
        'waves': 'waves up to', 'wind': 'wind', 'gusts': 'gusts',
        'warn': 'Draft thresholds for small canoes. NOT an official safety standard. A forecast can be wrong. Always use your own judgement and local advice.',
        'rules': 'The worst of waves, wind and gusts decides the colour (daytime, 05:00 to 18:00). SAFE: waves under 0.75 m, wind under 20 km/h, gusts under 30 km/h. CAUTION: waves 0.75 to 1.25 m, wind 20 to 30 km/h, gusts 30 to 45 km/h. AVOID: waves 1.25 m or more, wind 30 km/h or more, gusts 45 km/h or more.',
        'src': 'Data: Open-Meteo.com (marine and weather forecasts). Draft project by Livingston Ncham, University of Dschang.',
        'err': 'The forecast could not be loaded. Check the internet connection and try again.',
        'refresh': 'Refresh the forecast', 'updated': 'Updated',
        'cur_title': 'How the tide moves the water',
        'cur_note': 'Colour is current SPEED, not danger. Arrows show the direction. This is a first-order model of tide and river only (no wind, no waves). It is not validated and probably underestimates speeds. It is a guide to patterns, not a safety tool.',
        'season': 'River condition', 'dry': 'Dry season (river 230 m3/s)', 'wet': 'Wet season (river 3,060 m3/s)',
        'hour': 'Time of day (local time) on a spring-tide day', 'speed': 'current speed (m/s)', 'sealevel': 'sea level (m)',
        'guide_h': 'Model guide for today at Point A (draft, not validated)',
        'guide_txt': 'In the model, the water is nearly still around high and low water, and the strongest currents come about 4 hours after each high water and each low water.',
        'g_still': 'nearly still around', 'g_strong': 'strongest current around',
        'clim_title': 'Climate of the Bakassi coast, month by month',
        'clim_txt': ['The wet season runs from May to October, with July the wettest month.',
                     'The Cross River flow peaks in September and October, two to three months after the rain peak.',
                     'Waves are highest in July and August and lowest in December and January; the offshore point is rougher all year.',
                     'Caution: the yearly rainfall totals of the reanalysis (ERA5) are uncertain, because that series has known breaks. The seasonal pattern is the reliable part.',
                     'Caution: in November 2026 the daily forecasts gave CAUTION much more often than this calendar at Points A and C, mainly because of wind near 20 km/h. Treat the percentages in the last panel as uncertain; the pattern between months is the reliable part.'],
        'about_title': 'About and limits',
        'about_txt': ['BakassiSea is a student project (University of Dschang) that gives small-scale fishers on the Bakassi coast a free daily sea-state guide.',
                      'The colours use DRAFT thresholds for small canoes. They are not an official safety standard and must be reviewed with fishers and local fisheries services before anyone relies on them.',
                      'Forecasts can be wrong, and they are for three points only (A, B, C). Local conditions can differ.',
                      'The currents page comes from a first-order 2D model (ANUGA) of tide and river, with no wind or waves. It is not validated.',
                      'Data and tools: Open-Meteo.com (forecasts), Copernicus Marine Service and ERA5/Copernicus Climate Change Service (climate), GloFAS (river flow), GEBCO 2026 (depth), ANUGA (model).'],
    },
    'fr': {
        'title': "BakassiSea : guide quotidien de l'état de la mer sur la côte de Bakassi",
        'sub': 'Un guide gratuit pour les pêcheurs artisanaux. Version provisoire.',
        'pages': {'today': "Aujourd'hui", 'tide': 'Marée et courants', 'climate': 'Climat', 'about': 'À propos et limites'},
        'today': "Aujourd'hui", 'next': '5 prochains jours',
        'tide': "Marée aujourd'hui et demain (point A)", 'high': 'pleine mer', 'low': 'basse mer',
        'how': 'Comment les couleurs sont décidées',
        'SAFE': 'SÛR', 'CAUTION': 'PRUDENCE', 'AVOID': 'À ÉVITER', 'NO DATA': 'PAS DE DONNÉES',
        'do_SAFE': 'Conditions normales.', 'do_CAUTION': 'Restez près du rivage.', 'do_AVOID': 'Ne sortez pas.', 'do_NO DATA': 'Pas de données. Revérifiez plus tard.',
        'waves': "vagues jusqu'à", 'wind': 'vent', 'gusts': 'rafales',
        'warn': "Seuils provisoires pour de petites pirogues. PAS une norme officielle de sécurité. Une prévision peut être fausse. Fiez-vous toujours à votre jugement et aux conseils locaux.",
        'rules': "Le pire des vagues, du vent et des rafales décide la couleur (de jour, de 05 h à 18 h). SÛR : vagues sous 0,75 m, vent sous 20 km/h, rafales sous 30 km/h. PRUDENCE : vagues de 0,75 à 1,25 m, vent de 20 à 30 km/h, rafales de 30 à 45 km/h. À ÉVITER : vagues de 1,25 m ou plus, vent de 30 km/h ou plus, rafales de 45 km/h ou plus.",
        'src': "Données : Open-Meteo.com (prévisions marines et météo). Projet provisoire de Livingston Ncham, Université de Dschang.",
        'err': "La prévision n'a pas pu être chargée. Vérifiez la connexion internet et réessayez.",
        'refresh': 'Actualiser la prévision', 'updated': 'Mis à jour',
        'cur_title': "Comment la marée déplace l'eau",
        'cur_note': "La couleur est la VITESSE du courant, pas le danger. Les flèches montrent la direction. C'est un modèle de premier ordre, marée et fleuve seulement (pas de vent, pas de vagues). Il n'est pas validé et sous-estime probablement les vitesses. C'est un guide des tendances, pas un outil de sécurité.",
        'season': 'État du fleuve', 'dry': 'Saison sèche (fleuve 230 m3/s)', 'wet': 'Saison des pluies (fleuve 3 060 m3/s)',
        'hour': "Heure de la journée (heure locale) un jour de vive-eau", 'speed': 'vitesse du courant (m/s)', 'sealevel': 'niveau de la mer (m)',
        'guide_h': "Guide du modèle pour aujourd'hui au point A (provisoire, non validé)",
        'guide_txt': "Dans le modèle, l'eau est presque immobile autour de la pleine mer et de la basse mer, et les courants les plus forts arrivent environ 4 heures après chaque pleine mer et chaque basse mer.",
        'g_still': 'presque immobile vers', 'g_strong': 'courant le plus fort vers',
        'clim_title': 'Climat de la côte de Bakassi, mois par mois',
        'clim_txt': ['La saison des pluies va de mai à octobre, juillet étant le mois le plus pluvieux.',
                     "Le débit de la Cross River culmine en septembre et octobre, deux à trois mois après le pic de pluie.",
                     "Les vagues sont les plus hautes en juillet et août, les plus basses en décembre et janvier ; le point du large est plus agité toute l'année.",
                     "Attention : les totaux annuels de pluie de la réanalyse (ERA5) sont incertains, car cette série a des ruptures connues. Le profil saisonnier est la partie fiable.",
                     "Attention : en novembre 2026, les prévisions quotidiennes ont donné PRUDENCE bien plus souvent que ce calendrier aux points A et C, surtout à cause du vent proche de 20 km/h. Les pourcentages du dernier panneau sont incertains ; le profil entre les mois est la partie fiable."],
        'about_title': 'À propos et limites',
        'about_txt': ["BakassiSea est un projet étudiant (Université de Dschang) qui donne aux pêcheurs artisanaux de la côte de Bakassi un guide quotidien gratuit de l'état de la mer.",
                      "Les couleurs utilisent des seuils PROVISOIRES pour de petites pirogues. Ce n'est pas une norme officielle de sécurité ; ils doivent être revus avec les pêcheurs et les services locaux de la pêche avant que quiconque s'y fie.",
                      "Les prévisions peuvent être fausses et ne valent que pour trois points (A, B, C). Les conditions locales peuvent différer.",
                      "La page des courants vient d'un modèle 2D de premier ordre (ANUGA), marée et fleuve, sans vent ni vagues. Il n'est pas validé.",
                      "Données et outils : Open-Meteo.com (prévisions), Copernicus Marine Service et ERA5/Copernicus Climate Change Service (climat), GloFAS (débit du fleuve), GEBCO 2026 (profondeurs), ANUGA (modèle)."],
    },
}
COLORS = {'SAFE': ('#2e7d32', 'white'), 'CAUTION': ('#f9a825', 'black'), 'AVOID': ('#c62828', 'white'), 'NO DATA': ('#9e9e9e', 'white')}

lang = st.sidebar.radio('Language / Langue', ['en', 'fr'], format_func=lambda k: 'English' if k == 'en' else 'Français', key='lang')
t = T[lang]
page = st.sidebar.radio('Page', list(t['pages'].keys()), format_func=lambda k: t['pages'][k], key='page')
if st.sidebar.button(t['refresh']):
    st.cache_data.clear()


def show_image(path):
    try:
        st.image(path, width='stretch')
    except TypeError:
        st.image(path, use_column_width=True)


@st.cache_data(ttl=3600, show_spinner='Loading the forecast...')
def load(key):
    p = core.POINTS[key]
    return core.fetch_point(p['lat'], p['lon'])


@st.cache_resource
def load_currents():
    import matplotlib.tri as mtri
    d = np.load(os.path.join(HERE, 'data', 'currents_spring.npz'))
    x, y, elev = d['x'] / 1000.0, d['y'] / 1000.0, d['elev']
    tri = mtri.Triangulation(x, y)
    wet = elev < 0
    mask = ~wet[tri.triangles].all(axis=1)
    mask |= ((x[tri.triangles].max(axis=1) - x[tri.triangles].min(axis=1)) > 3.5) | ((y[tri.triangles].max(axis=1) - y[tri.triangles].min(axis=1)) > 3.5)
    tri.set_mask(mask)
    bx = np.floor((x - x.min()) / 8.0).astype(int)
    by = np.floor((y - y.min()) / 8.0).astype(int)
    _, first = np.unique(bx * 1000 + by, return_index=True)
    arrow = np.array([i for i in first if wet[i] and elev[i] < -1.5])
    return {'x': x, 'y': y, 'elev': elev, 'wet': wet, 'tri': tri, 'arrow': arrow, 'level': d['level'],
            'u_low': d['u_low'], 'v_low': d['v_low'], 'u_high': d['u_high'], 'v_high': d['v_high']}


def page_today():
    st.warning(t['warn'])
    try:
        data = {k: load(k) for k in core.POINTS}
    except Exception:
        st.error(t['err'])
        st.stop()
    summ = {k: core.daily_summary(v) for k, v in data.items()}
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).date()
    st.subheader(t['today'])
    cols = st.columns(3)
    for col, (k, p) in zip(cols, core.POINTS.items()):
        s = summ[k]
        row = s[s['date'] == today]
        row = row.iloc[0] if len(row) else s.iloc[0]
        status = row['status']
        bg, fg = COLORS[status]
        col.markdown(
            '<div style="background:%s;color:%s;padding:18px;border-radius:12px;text-align:center">'
            '<div style="font-size:1.1rem">%s</div><div style="font-size:2.2rem;font-weight:700">%s</div>'
            '<div style="font-size:1rem">%s</div></div>' % (bg, fg, p['name'], t[status], t['do_' + status]), unsafe_allow_html=True)
        col.caption('%s %.1f m | %s %.0f km/h | %s %.0f km/h' % (t['waves'], row['wave'], t['wind'], row['wind'], t['gusts'], row['gust']))
    st.subheader(t['next'])
    days = sorted(set(summ['A']['date']))
    table = pd.DataFrame({fmt(d, lang): [t[summ[k][summ[k]['date'] == d]['status'].iloc[0]] if (summ[k]['date'] == d).any() else '-' for k in core.POINTS] for d in days},
                         index=[p['name'] for p in core.POINTS.values()])
    inv = {t[k]: k for k in ('SAFE', 'CAUTION', 'AVOID', 'NO DATA')}

    def paint(v):
        k = inv.get(v)
        if not k:
            return ''
        bg, fg = COLORS[k]
        return 'background-color: %s; color: %s; text-align: center' % (bg, fg)

    styler = table.style.map(paint) if hasattr(table.style, 'map') else table.style.applymap(paint)
    try:
        st.dataframe(styler, width='stretch')
    except TypeError:
        st.dataframe(styler, use_container_width=True)
    st.subheader(t['tide'])
    ext = core.tide_extremes(data['A'])
    ext = ext[ext['time'].dt.date.isin([today, today + dt.timedelta(days=1)])]
    for d, g in ext.groupby(ext['time'].dt.date):
        parts = ['%s %s (%+.1f m)' % (r.time.strftime('%H:%M'), t['high'] if r.kind == 'high' else t['low'], r.level) for r in g.itertuples()]
        st.write('**%s**: %s' % (fmt(d, lang), ' | '.join(parts)))
    with st.expander(t['how']):
        st.write(t['rules'])


def page_tide():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    st.subheader(t['cur_title'])
    st.info(t['cur_note'])
    season = st.radio(t['season'], ['dry', 'wet'], format_func=lambda k: t[k], horizontal=True)
    c = load_currents()
    base = dt.datetime(2026, 11, 16) + dt.timedelta(hours=124 + 1)          # model hour 124 in local time (UTC+1)
    labels = [(base + dt.timedelta(hours=i)).strftime('%H:%M') for i in range(25)]
    i = st.select_slider(t['hour'], options=list(range(25)), value=0, format_func=lambda k: labels[k])
    u = c['u_low' if season == 'dry' else 'u_high'][i].astype(float)
    v = c['v_low' if season == 'dry' else 'v_high'][i].astype(float)
    sp = np.where(c['wet'], np.hypot(u, v), 0.0)
    fig = plt.figure(figsize=(7.4, 7.8), dpi=80)
    ax = fig.add_axes([0.09, 0.28, 0.74, 0.68])
    pc = ax.tripcolor(c['tri'], sp, cmap='viridis', vmin=0, vmax=0.8, shading='gouraud')
    ax.set_facecolor('#d9d2c0')
    ax.tricontour(c['tri'], c['elev'], levels=[0], colors='black', linewidths=0.5)
    a = c['arrow']
    ax.quiver(c['x'][a], c['y'][a], u[a], v[a], color='white', scale=9, width=0.004, headwidth=3.5)
    for name, (px, py) in {'A': (436.766, 496.315), 'B': (442.285, 456.516), 'C': (470.044, 487.453)}.items():
        ax.plot(px, py, 'o', color='red', markersize=6)
        ax.text(px + 1.5, py + 1.5, 'Point ' + name, color='red', fontsize=9, fontweight='bold')
    ax.set_xlim(380, 523)
    ax.set_ylim(442, 560)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    cax = fig.add_axes([0.86, 0.34, 0.025, 0.52])
    fig.colorbar(pc, cax=cax).set_label(t['speed'], fontsize=9)
    ax2 = fig.add_axes([0.09, 0.06, 0.74, 0.14])
    ax2.plot(range(25), c['level'], color='#1f77b4')
    ax2.axvline(i, color='red')
    ax2.set_ylabel(t['sealevel'], fontsize=8)
    ax2.set_xticks(range(0, 25, 4))
    ax2.set_xticklabels([labels[k] for k in range(0, 25, 4)], fontsize=7)
    ax2.tick_params(axis='y', labelsize=7)
    ax2.grid(True, alpha=0.3)
    st.pyplot(fig)
    plt.close(fig)

    # timing guide from today's tide forecast (the model said: strongest about 4 h after high and low water)
    try:
        ext = core.tide_extremes(load('A'))
        today = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).date()
        ext = ext[ext['time'].dt.date == today]
        st.subheader(t['guide_h'])
        st.write(t['guide_txt'])
        for r in ext.itertuples():
            strong = r.time + dt.timedelta(hours=4)
            st.write('%s %s: %s %s | %s %s' % (r.time.strftime('%H:%M'), t['high'] if r.kind == 'high' else t['low'],
                                               t['g_still'], r.time.strftime('%H:%M'), t['g_strong'], strong.strftime('%H:%M')))
    except Exception:
        pass


def page_climate():
    st.subheader(t['clim_title'])
    path = os.path.join(HERE, 'data', 'climate_of_bakassi.png')
    if os.path.exists(path):
        show_image(path)
    for line in t['clim_txt']:
        st.write('- ' + line)
    strip = os.path.join(HERE, 'data', 'forecast_month_strip.png')
    if os.path.exists(strip):
        show_image(strip)


def page_about():
    st.subheader(t['about_title'])
    for line in t['about_txt']:
        st.write('- ' + line)
    with st.expander(t['how']):
        st.write(t['rules'])


st.title(t['title'])
st.caption(t['sub'])
{'today': page_today, 'tide': page_tide, 'climate': page_climate, 'about': page_about}[page]()
st.caption(t['src'])
st.caption('%s: %s (Cameroon)' % (t['updated'], dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).strftime('%Y-%m-%d %H:%M')))
