"""Figure del notebook, con colori e scale della presentazione NBA."""

import numpy as np
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.figure import Figure
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FixedLocator, FuncFormatter, PercentFormatter


CHIARO = '#F1F4F8'
SCURO = '#101725'
PANNELLO = '#162238'
BLU_NOTTE = '#101B33'
INCHIOSTRO = '#141B2D'
TESTO_SCURO = '#B1BED2'
GRIGLIA_SCURO = '#2B3850'
GRIGLIA_CHIARO = '#DCE3EF'
RUOLI = ('PG', 'SG', 'SF', 'PF', 'C')
COLORI_RUOLI = ('#576EF7', '#63A5F3', '#60CABC', '#F3B362', '#EF6B83')
PROFILI_BREVI = ('Recuperi', 'Creazione offensiva', 'Rimbalzi e stoppate',
                 'Tiro da tre', 'Ali e lunghi polivalenti')
COLORI_PCA = ('#77A6FF', '#FF7182', '#63DBD4', '#BEA1FF', '#F8C670')
COLORI_PROFILI = (
    ('#235BC5', '#C5D7F7'),
    ('#BF3445', '#F3D0D6'),
    ('#087E82', '#C0E3E4'),
    ('#6C49A9', '#DED0F3'),
    ('#8B5D15', '#EFDFC1'),
)
ABBREVIAZIONI = ('PTS', 'AST', 'ORB', 'DRB', 'STL', 'BLK', 'TOV', '3PA')
NOMI_STATISTICHE = ('Punti', 'Assist', 'Rimbalzi\noffensivi', 'Rimbalzi\ndifensivi',
                    'Recuperi', 'Stoppate', 'Palle\nperse', 'Tiri da 3\ntentati')
GLOSSARIO = ('PTS punti · AST assist · ORB/DRB rimbalzi off./dif. · STL recuperi · '
             'BLK stoppate · TOV perse · 3PA tentativi da 3')


def decimale(valore, cifre=1):
    return f'{valore:.{cifre}f}'.replace('.', ',')


def assi(dimensioni=(8.6, 3.8), *, fondo=SCURO, scuro=True, griglia='y'):
    figura = Figure(figsize=dimensioni, facecolor=fondo, layout='constrained')
    ax = figura.subplots()
    ax.set_facecolor(fondo)
    testo = TESTO_SCURO if scuro else INCHIOSTRO
    colore_griglia = GRIGLIA_SCURO if scuro else GRIGLIA_CHIARO
    ax.tick_params(length=0, pad=6, labelsize=10, colors=testo)
    ax.xaxis.label.set_color(testo)
    ax.yaxis.label.set_color(testo)
    for lato in ax.spines.values():
        lato.set_visible(False)
    ax.set_axisbelow(True)
    if griglia:
        ax.grid(axis=griglia, color=colore_griglia, linewidth=0.8)
    return figura, ax


def legenda(ax, colonne, *, posizione='sopra', colore=TESTO_SCURO, elementi=None):
    sopra = posizione == 'sopra'
    ax.legend(handles=elementi, loc='lower center' if sopra else 'upper center',
              bbox_to_anchor=(0.5, 1.02 if sopra else -0.19), ncols=colonne,
              frameon=False, labelcolor=colore, fontsize=11, handlelength=1.2)


def etichette_barre(ax, barre, cifre=0, *, colore=INCHIOSTRO, peso='normal', pad=3):
    etichette = [decimale(b.get_height(), cifre) for b in barre]
    ax.bar_label(barre, etichette, padding=pad, color=colore, fontsize=12, weight=peso)


def distribuzione_ruoli(conteggi):
    figura, ax = assi((7.5, 4.1), fondo='#FFFFFF', scuro=False)
    colori = ['#88A7E7' if ruolo != conteggi.idxmax() else '#1747B6' for ruolo in conteggi.index]
    barre = ax.bar(conteggi.index, conteggi, width=0.52, color=colori)
    etichette_barre(ax, barre, peso='bold')
    ax.set(ylim=(0, 120), yticks=range(0, 121, 20), ylabel='Numero di giocatori', xlabel='Ruolo NBA')
    ax.text(0.5, -0.27, 'PG playmaker · SG guardia · SF ala piccola · PF ala grande · C centro',
            transform=ax.transAxes, ha='center', color=INCHIOSTRO, fontsize=10)
    return figura


def scelta_k(silhouette):
    figura, ax = assi((7.5, 3.4), fondo=PANNELLO)
    barre = ax.bar([f'K = {k}' for k in silhouette.index], silhouette, width=0.52,
                   color=['#3E75EC', '#889CBF'])
    etichette_barre(ax, barre, 3, colore='white', peso='bold')
    ax.set(ylim=(0, 0.35), yticks=[0, 0.1, 0.2, 0.3], ylabel='Silhouette media', xlabel='Numero di gruppi (K)')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda valore, _: decimale(valore)))
    return figura


def due_gruppi(indici, conteggi):
    figura, ax = assi((10, 4.1))
    colonne = ['ORB36', 'DRB36', 'BLK36', '3PA36']
    x = np.arange(len(colonne))
    for gruppo, spostamento, colore in zip(conteggi.index, (-0.19, 0.19), ('#5388FF', '#F65F75')):
        ax.bar(x + spostamento, indici.loc[gruppo, colonne], width=0.38, color=colore,
               label=f'Gruppo da {conteggi.loc[gruppo]} giocatori')
    ax.set(xticks=x, xticklabels=['Rimb. offensivi', 'Rimb. difensivi', 'Stoppate', 'Tentativi da 3'],
           ylim=(0, 240), yticks=range(0, 241, 50), ylabel='Indice (media = 100)', xlabel='Statistica per 36 minuti')
    legenda(ax, 2)
    ax.text(0.5, -0.28, '100 = media del campione · 200 = frequenza doppia',
            transform=ax.transAxes, ha='center', color=TESTO_SCURO, fontsize=10)
    return figura


def cinque_profili(nomi, conteggi):
    descrizioni = ('Più recuperi e meno punti della media', 'Più assist, punti e palle perse',
                   'Più rimbalzi e stoppate, pochi tentativi da tre', 'Più tiri da tre, sotto la media nel resto',
                   'Rimbalzi, stoppate, punti e tiri da tre sopra la media')
    figura, ax = assi((10.5, 3.6), fondo=CHIARO, scuro=False, griglia=None)
    ax.set(xlim=(0, 1), ylim=(6, 0))
    ax.set_axis_off()
    ax.add_patch(Rectangle((0, 0.05), 1, 0.78, color=BLU_NOTTE))
    ax.text(0.023, 0.44, 'Profilo', va='center', color='white', weight='bold', fontsize=11)
    ax.text(0.365, 0.44, 'Caratteristiche medie per 36 minuti', va='center', color='white', weight='bold', fontsize=11)
    ax.text(0.978, 0.44, 'Giocatori', va='center', ha='right', color='white', weight='bold', fontsize=11)
    for gruppo, descrizione in enumerate(descrizioni):
        y = gruppo + 1
        colore = COLORI_PROFILI[gruppo][0]
        ax.add_patch(Rectangle((0, y), 1, 0.92, color=('#FFFFFF' if gruppo % 2 == 0 else '#E7EDF7')))
        ax.add_patch(Rectangle((0, y), 0.005, 0.92, color=colore))
        ax.text(0.023, y + 0.46, nomi[gruppo], va='center', color=colore, weight='bold', fontsize=11)
        ax.text(0.365, y + 0.46, descrizione, va='center', color=INCHIOSTRO, fontsize=11)
        ax.text(0.978, y + 0.42, str(conteggi.loc[gruppo]), va='center', ha='right', color=colore, weight='bold', fontsize=15)
        ax.hlines(y + 0.77, 0.858, 0.978, color='#D5DDEA', linewidth=1)
        ax.hlines(y + 0.77, 0.858, 0.858 + 0.12 * conteggi.loc[gruppo] / conteggi.max(), color=colore, linewidth=1.5)
    return figura


def confronto_profili(indici, conteggi):
    figura, ax = assi((10, 4.1), griglia=None)
    valori = indici.to_numpy()
    mappa = LinearSegmentedColormap.from_list('indice', ['#9AB8F5', '#243247', '#FA869D'])
    scala = TwoSlopeNorm(vmin=min(0, valori.min()), vcenter=100, vmax=max(250, valori.max()))
    ax.pcolormesh(valori, cmap=mappa, norm=scala, edgecolors=SCURO, linewidth=2)
    ax.set(xticks=np.arange(8) + 0.5, xticklabels=ABBREVIAZIONI,
           yticks=np.arange(5) + 0.5, yticklabels=[f'{p}\nn = {n}' for p, n in zip(PROFILI_BREVI, conteggi)])
    ax.xaxis.tick_top()
    ax.invert_yaxis()
    for etichetta, colore in zip(ax.get_yticklabels(), COLORI_PCA):
        etichetta.set_color(colore)
    for (riga, colonna), valore in np.ndenumerate(valori):
        colore = INCHIOSTRO if valore < 34 or valore > 220 else 'white'
        ax.text(colonna + 0.5, riga + 0.5, decimale(valore, 0), ha='center', va='center',
                color=colore, weight='bold', fontsize=12)
    legenda(ax, 3, posizione='sotto', elementi=[Patch(facecolor=mappa(scala(valore)), label=label)
            for valore, label in [(25.0, 'Sotto la media'), (100.0, 'Media = 100'), (200.0, 'Sopra la media')]])
    ax.text(0.5, -0.35, GLOSSARIO, transform=ax.transAxes, ha='center', color=TESTO_SCURO, fontsize=9)
    return figura


def statistiche_profilo(indici, indici_giocatore, gruppo, giocatore, *, evidenzia=(), nota=''):
    figura, ax = assi((9, 4.25), fondo=CHIARO, scuro=False)
    scuro, chiaro = COLORI_PROFILI[gruppo]
    x = np.arange(len(ABBREVIAZIONI))
    ax.bar(x, indici, width=0.64, color=chiaro, label='Media del profilo')
    barre = ax.bar(x, indici_giocatore, width=0.384, color=scuro, edgecolor='white',
                   linewidth=0.8, label=giocatore)
    etichette_barre(ax, barre, colore='#184487', peso='bold')

    massimo = max(indici.max(), indici_giocatore.max())
    limite = 280 if massimo <= 260 else 40 * int(np.ceil((massimo + 35) / 40))
    quote = [0, 100, 200] if limite <= 280 else [0, 100, *range(200, limite, 200)]
    ax.set(ylim=(0, limite), yticks=quote, ylabel='Indice per 36 minuti\n(100 = media del campione)')
    ax.axhline(100, color='#566D87', linewidth=0.8, linestyle='--', zorder=1.5)
    ax.set_xticks(x, [f'{sigla}\n{nome}' for sigla, nome in zip(ABBREVIAZIONI, NOMI_STATISTICHE)])
    for sigla, etichetta in zip(ABBREVIAZIONI, ax.get_xticklabels()):
        if sigla in evidenzia:
            etichetta.set(color=scuro, fontweight='bold')

    ax.legend(loc='lower right', bbox_to_anchor=(1, 1.02), ncols=2, frameon=False,
              labelcolor=INCHIOSTRO, handlelength=1.2)
    if nota:
        ax.set_xlabel(nota, color=scuro, fontweight='bold', labelpad=12)
    return figura


def ruoli_e_profili(quote):
    figura, ax = assi((9.7, 4.3))
    base = np.zeros(len(quote))
    x = np.arange(len(quote))
    for ruolo, colore in zip(RUOLI, COLORI_RUOLI):
        valori = quote[ruolo].to_numpy()
        ax.bar(x, valori, width=0.58, bottom=base, color=colore, label=ruolo)
        base += valori
    ax.set(xticks=x, xticklabels=PROFILI_BREVI, ylim=(0, 1), ylabel='Quota di giocatori nel profilo', xlabel='Profilo statistico')
    ax.yaxis.set_major_locator(FixedLocator(np.linspace(0, 1, 5)))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    legenda(ax, 5)
    return figura


def mappa_giocatori(coordinate, gruppi, giocatori, esempi, varianza):
    figura, ax = assi((10.6, 4.8), fondo=PANNELLO, griglia='both')
    for gruppo, pid in esempi.items():
        colore = COLORI_PCA[gruppo]
        punti = coordinate.loc[gruppi.eq(gruppo)].drop(pid)
        ax.scatter(punti.PC1, punti.PC2, s=12, color=colore, linewidths=0, alpha=0.86)
        punto = coordinate.loc[pid]
        nome = giocatori.loc[pid, 'Player']
        ax.scatter(punto.PC1, punto.PC2, s=57, color=colore, marker='D', edgecolors='white',
                   linewidths=0.8, zorder=5, label=f'{nome} · {PROFILI_BREVI[gruppo]}')
    ax.set(xlim=(-5, 7), ylim=(-4, 7), xticks=range(-5, 8, 2), yticks=range(-4, 8, 2),
           xlabel=f'PC1 · {decimale(100 * varianza[0])}% della variabilità',
           ylabel=f'PC2 · {decimale(100 * varianza[1])}% della variabilità')
    legenda(ax, 2, posizione='sotto')
    return figura


def radar(percentili, giocatori, colori):
    figura, ax = assi((7.6, 5.2), griglia=None)
    ax.set(xlim=(-1.36, 1.36), ylim=(-1.03, 1.16), aspect='equal')
    ax.set_axis_off()
    angoli = np.pi / 2 - np.arange(5) * 2 * np.pi / 5
    raggi = np.column_stack((np.cos(angoli), np.sin(angoli)))
    chiusi = np.vstack((raggi, raggi[0]))
    for quota in (25, 50, 75, 100):
        ax.plot(*(chiusi * quota / 100).T, color=GRIGLIA_SCURO, linewidth=0.8)
    for x, y in raggi:
        ax.plot([0, x], [0, y], color=GRIGLIA_SCURO, linewidth=0.7)
    for quota in (0, 25, 50, 75, 100):
        ax.text(-0.035, quota / 100, str(quota), ha='right', va='center', color=TESTO_SCURO, fontsize=9)
    for (x, y), etichetta in zip(raggi, ('Punti', 'Assist', 'Rimbalzi', 'Stoppate', 'Tentativi da 3')):
        allineamento = 'center' if abs(x) < 0.1 else ('left' if x > 0 else 'right')
        ax.text(x * 1.04, y * 1.10, etichetta, ha=allineamento, va='center', color=TESTO_SCURO, fontsize=10)
    for (pid, valori), colore in zip(percentili.iterrows(), colori):
        raggi_giocatore = chiusi * np.r_[valori, valori.iloc[0]][:, None] / 100
        persona = giocatori.loc[pid]
        ax.plot(*raggi_giocatore.T, color=colore, linewidth=2, marker='o', markersize=3,
                label=f'{persona.Player}\n{persona.Pos} · {persona.Profilo}')
    ax.text(0.5, -0.01, 'Percentile nel campione (0–100)', transform=ax.transAxes,
            ha='center', color=TESTO_SCURO, fontsize=10)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.08), ncols=2, frameon=False,
              labelcolor=TESTO_SCURO, fontsize=10.4)
    return figura


def confronto_curry_thompson(frequenze, giocatori):
    figura, ax = assi((8.4, 4.2), fondo=PANNELLO)
    x = np.arange(3)
    for (pid, valori), spostamento, colore in zip(frequenze.iterrows(), (-0.17, 0.17), ('#FF7182', '#BEA1FF')):
        persona = giocatori.loc[pid]
        barre = ax.bar(x + spostamento, valori, width=0.34, color=colore,
                       label=f'{persona.Player}\n{persona.Pos} · {persona.Profilo}')
        etichette_barre(ax, barre, 1, colore='white', peso='bold')
    ax.set(xticks=x, xticklabels=['Tentativi da tre', 'Punti', 'Assist'],
           ylim=(0, 35), yticks=range(0, 35, 10), ylabel='Frequenza per 36 minuti', xlabel='Statistica')
    legenda(ax, 2, posizione='sotto')
    return figura


def riferimento_simulazioni(verifica):
    figura, ax = assi((8, 3.85), fondo=BLU_NOTTE)
    x = np.arange(len(verifica))
    for colonna, label, spostamento, colore in (
        ('Silhouette reale', 'Dati reali', -0.18, '#6D9CFF'),
        ('Massimo simulato', 'Massimo simulato', 0.18, '#9AAEC9'),
    ):
        barre = ax.bar(x + spostamento, verifica[colonna], 0.36, label=label, color=colore)
        etichette_barre(ax, barre, 3, colore='white', peso='bold')
    ax.set(xticks=x, xticklabels=[f'K = {k}' for k in verifica.index], ylim=(0, 0.35),
           yticks=[0, 0.1, 0.2, 0.3], ylabel='Punteggio di silhouette', xlabel='Numero di gruppi (K)')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda valore, _: decimale(valore)))
    legenda(ax, 2)
    return figura
