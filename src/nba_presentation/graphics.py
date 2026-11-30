"""Grafici 16:9 per la discussione, con scale dichiarate e colori coerenti."""
from __future__ import annotations

import textwrap
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
import numpy as np
from .data import FEATURES, LABELS, ROLES

BG = "#111824"
TEXT = "#F4F6FA"
MUTED = "#B5C2D3"
GRID = "#344154"
PAIR_COLORS = ["#FFAD55", "#62D3ED"]


def export_figures(bundle, cfg, dest):
    dest=Path(dest);(dest/"figures").mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":16, "figure.facecolor":BG,
                        "axes.facecolor":BG,"axes.edgecolor":GRID,"text.color":TEXT,
                        "axes.labelcolor":MUTED,"xtick.color":MUTED,"ytick.color":TEXT,
                        "grid.color":GRID,"svg.fonttype":"none","axes.spines.top":False,
                        "axes.spines.right":False,"savefig.facecolor":BG})
    profiles={p["cluster"]:p for p in cfg["profiles"]}
    players=bundle["players"]
    index=[]

    def base(title, subtitle, note):
        fig=plt.figure(figsize=(16,9))
        fig.text(.055,.948,title,fontsize=27,fontweight="bold",va="top")
        fig.text(.055,.888,subtitle,fontsize=14,color=MUTED,va="top")
        fig.text(.055,.055,textwrap.fill(note,155),fontsize=12,color=MUTED,va="bottom",linespacing=1.5)
        return fig

    def save(fig,name,title,message,category,kind="main"):
        # Mantiene il rapporto 16:9, senza tagliare o spostare oggetti ai bordi.
        fig.savefig(dest/"figures"/f"{name}.png",dpi=300)
        fig.savefig(dest/"figures"/f"{name}.svg")
        plt.close(fig)
        index.append({"name":name,"title":title,"message":message,"category":category,"kind":kind})

    def photo(fig,pid,rect):
        path=dest/"assets"/f"{pid}.png"
        if not path.is_file():raise ValueError(f"Foto locale mancante: {pid}")
        ax=fig.add_axes(rect);ax.imshow(plt.imread(path));ax.axis("off")

    def axis(ax):
        ax.grid(axis="x",alpha=.5);ax.set_axisbelow(True)
        for side in ["top","right","left"]:ax.spines[side].set_visible(False)

    main=bundle["two"]
    title="Due grandi gruppi emergono dalle statistiche"
    fig=base(title,"Risultato principale · rappresentazione A · K=2 · 377 giocatori",
             "Ogni barra è una media per 36 minuti. Due gruppi ampi, con confini sfumati: silhouette media 0,292.")
    main_names=["Più tiro da tre", "Più rimbalzi e stoppate"]
    main_colors=["#56B4E9","#009E73"]
    for j,(label,color) in enumerate(zip(main_names,main_colors)):
        n=int(main.cluster.eq(j).sum())
        fig.text(.16+j*.38,.81,f"{label}  ·  {n} giocatori",color=color,fontweight="bold",fontsize=17)
    for i,feature in enumerate(["PTS36","AST36","ORB36","DRB36","BLK36","3PA36"]):
        ax=fig.add_axes([.09+(i%3)*.30,.54-(i//3)*.28,.24,.18])
        values=main.groupby("cluster")[feature].mean().reindex([0,1])
        ax.barh([1,0],values,color=main_colors,height=.52)
        ax.set_yticks([]);ax.set_xlim(0,values.max()*1.28);ax.set_title(LABELS[feature],loc="left",fontsize=17,pad=10)
        for y,value in zip([1,0],values):ax.text(value+values.max()*.035,y,f"{value:.1f}",va="center",fontsize=17,fontweight="bold")
        axis(ax)
    save(fig,"01_due_gruppi",title,"La distinzione principale riguarda attività interna e frequenza del tiro da tre.","method")

    title="La scelta interna privilegia due gruppi"
    fig=base(title,"K viene scelto prima del confronto con i ruoli.",
             "La rosa K=2, 3 e 5 è stata verificata anche su dieci seed. K=5 rimane un approfondimento descrittivo.")
    ax=fig.add_axes([.12,.22,.78,.54]);axis(ax)
    metrics=bundle["k_metrics"]
    ax.plot(metrics.k,metrics.silhouette,"o-",color=MUTED,lw=2,ms=8)
    for k,color in [(2,PAIR_COLORS[0]),(5,PAIR_COLORS[1])]:
        value=float(metrics.set_index("k").loc[k,"silhouette"])
        ax.scatter(k,value,s=220,color=color,zorder=3)
        ax.annotate(f"K={k} · {value:.3f}",(k,value),xytext=(0,22),textcoords="offset points",ha="center",color=color,fontsize=20,fontweight="bold")
    ax.set(xlabel="Numero di gruppi",ylabel="Silhouette media",xticks=metrics.k,ylim=(.13,.34))
    save(fig,"02_scelta_k",title,"Due gruppi hanno la silhouette più alta nella griglia dichiarata.","method","appendix")

    title="Cinque profili per leggere i dettagli"
    fig=base(title,"Approfondimento A a K=5 · nomi ricavati dai centroidi · uguale peso per giocatore",
             "I nomi sintetizzano medie statistiche. Le categorie sono descrittive e non costituiscono una classifica di valore.")
    ax=fig.add_axes([.32,.23,.55,.55]);axis(ax)
    values=bundle["centers"].n.reindex(range(5))
    ax.barh(np.arange(5),values,color=[profiles[i]["color"] for i in range(5)],height=.58)
    ax.set_yticks(range(5),[profiles[i]["name"] for i in range(5)],fontsize=16)
    ax.invert_yaxis();ax.set_xlim(0,145);ax.set_xlabel("Numero di giocatori")
    for i,n in values.items():ax.text(n+2,i,f"{int(n)}  ({n/len(players):.1%})",va="center",fontsize=17,fontweight="bold")
    save(fig,"03_cinque_profili",title,"Il gruppo più numeroso è quello con maggiore frequenza del tiro da tre: 113 giocatori.","profiles")

    for cluster,profile in profiles.items():
        example=players.loc[profile["example_id"]]
        title=profile["name"]
        fig=base(title,f"Profilo A · K=5 · C{cluster} · {int(bundle['centers'].loc[cluster,'n'])} giocatori",
                 "100 = media del campione per ciascuna statistica. I numeri in fondo alle barre sono le medie del profilo per 36 minuti.")
        ax=fig.add_axes([.24,.255,.45,.52]);axis(ax)
        reference=players[FEATURES].mean()
        display_index=bundle["centers"].loc[cluster,FEATURES]/reference*100
        ax.barh(np.arange(8),display_index,color=profile["color"],height=.62,alpha=.95)
        ax.set_yticks(range(8),[LABELS[f] for f in FEATURES],fontsize=15)
        ax.invert_yaxis();ax.axvline(100,color=TEXT,lw=1.5,ls="--");ax.set_xlim(0,285);ax.set_xticks([0,50,100,150,200,250])
        ax.set_xlabel("Indice di frequenza · media del campione = 100",fontsize=13,labelpad=10)
        for i,feature in enumerate(FEATURES):
            value=float(bundle["centers"].loc[cluster,feature]);position=float(display_index[feature])
            ax.text(position+4,i,f"{value:.1f}",ha="left",va="center",fontsize=15,fontweight="bold")
        photo(fig,example.name,[.72,.47,.23,.25])
        fig.text(.83,.45,textwrap.fill(example.Player,19),ha="center",fontsize=18,fontweight="bold")
        fig.text(.83,.37,f"{example.Pos} nella fonte\nEsempio noto del profilo",ha="center",fontsize=13,color=MUTED,linespacing=1.6)
        closest=bundle["representatives"].loc[bundle["representatives"].cluster.eq(cluster),"Player"].iloc[0]
        fig.text(.055,.135,textwrap.fill(profile["message"],140),fontsize=16,fontweight="bold")
        # Rappresentante statistico ed esempio noto restano due selezioni distinte.
        fig.text(.72,.27,f"Più vicino al centroide:\n{textwrap.fill(closest,22)}",fontsize=12,color=MUTED,linespacing=1.6)
        save(fig,f"04_profilo_c{cluster}",title,profile["message"],"profiles")

    title="Lo stesso ruolo attraversa più profili"
    fig=base(title,"Ogni barra comprende tutti i giocatori di quel ruolo nel campione · A, K=5",
             "Ogni barra somma al 100%. I ruoli sono quelli del CSV Basketball-Reference; non entrano nel clustering.")
    ax=fig.add_axes([.10,.33,.80,.43]);ax.set_axisbelow(True);ax.grid(axis="y",alpha=.35)
    counts=bundle["counts"].reindex(columns=list(ROLES))
    shares=counts.div(counts.sum(axis=0),axis=1)*100
    bottom=np.zeros(5)
    for cluster,profile in profiles.items():
        vals=shares.loc[cluster].to_numpy()
        ax.bar(range(5),vals,bottom=bottom,color=profile["color"],width=.62,label=profile["short"])
        for i,value in enumerate(vals):
            if value>=8:ax.text(i,bottom[i]+value/2,f"{value:.0f}%",ha="center",va="center",color=BG,fontweight="bold",fontsize=17)
        bottom+=vals
    ax.set_xticks(range(5),[f"{role}\n{ROLES[role]}\nn={int(counts[role].sum())}" for role in ROLES],fontsize=14)
    ax.yaxis.set_major_formatter(PercentFormatter());ax.set_ylim(0,100)
    fig.legend(*ax.get_legend_handles_labels(),loc="lower center",bbox_to_anchor=(.5,.15),ncol=3,frameon=False,fontsize=14)
    save(fig,"05_ruoli_e_profili",title,"Guardie e ali si distribuiscono su più profili; anche i centri non coincidono con un solo gruppo.","roles")

    for role,pid in cfg["role_examples"].items():
        player=players.loc[pid];profile=profiles[int(player.cluster)]
        title=f"{ROLES[role]} · {player.Player}"
        fig=base(title,f"{role} nella fonte · profilo statistico: {profile['name']} · A, K=5",
                 "I percentili descrivono frequenze rispetto ai 377 eleggibili. I valori accanto alle barre sono tassi per 36 minuti, non voti.")
        photo(fig,pid,[.045,.37,.31,.34])
        fig.text(.20,.30,player.Player,ha="center",fontsize=22,fontweight="bold")
        fig.text(.20,.25,f"{int(player.G)} partite · {int(player.MP):,} minuti".replace(",","."),ha="center",fontsize=14,color=MUTED)
        ax=fig.add_axes([.52,.25,.35,.48]);axis(ax)
        features=cfg.get("role_features",cfg["radar_features"])
        vals=bundle["percentiles"].loc[pid,features]
        ax.barh(range(len(features)),vals,color=profile["color"],height=.57)
        ax.axvline(50,color=MUTED,lw=1,ls="--")
        ax.set_yticks(range(len(features)),[LABELS[f] for f in features],fontsize=15);ax.invert_yaxis()
        ax.set(xlim=(0,116),xticks=[0,25,50,75,100],xlabel="Percentile nel campione")
        for i,feature in enumerate(features):ax.text(float(vals[feature])+2,i,f"{player[feature]:.1f}",va="center",fontsize=16,fontweight="bold")
        save(fig,f"06_ruolo_{role.lower()}",title,f"Il ruolo {role} e il profilo {profile['name']} descrivono due aspetti diversi dello stesso giocatore.","roles")

    for comparison in cfg["comparisons"]:
        ids=[comparison["left"],comparison["right"]]
        pair=players.loc[ids]
        features=cfg["radar_features"]
        title=comparison["title"]
        fig=base(title,f"{pair.iloc[0].Player} e {pair.iloc[1].Player} · A, K=5 · stagione 2025/26",
                 "Confronto illustrativo con giocatori noti. Ogni pannello ha la propria scala e mostra tassi per 36 minuti.")
        for j,(pid,player) in enumerate(pair.iterrows()):
            x=.16+j*.67
            photo(fig,pid,[x-.115,.53,.23,.25])
            fig.text(x,.515,player.Player,ha="center",fontsize=19,fontweight="bold",color=PAIR_COLORS[j])
            fig.text(x,.465,f"{player.Pos} nella fonte",ha="center",fontsize=14,color=MUTED)
            fig.text(x,.407,textwrap.fill(player.profile_name,22),ha="center",fontsize=14,linespacing=1.4)
        for i,feature in enumerate(features):
            ax=fig.add_axes([.32,.75-i*.115,.36,.065]);axis(ax)
            values=pair[feature].to_numpy()
            ax.barh([1,0],values,color=PAIR_COLORS,height=.65)
            ax.set_yticks([]);ax.set_xticks([]);ax.set_xlim(0,max(values)*1.25)
            ax.set_title(LABELS[feature],fontsize=13,loc="left",pad=2)
            for y,value in zip([1,0],values):ax.text(value+max(values)*.025,y,f"{value:.1f}",va="center",fontsize=15,fontweight="bold")
        fig.text(.055,.135,textwrap.fill(comparison["message"],143),fontsize=16,fontweight="bold")
        save(fig,f"07_{comparison['key']}_barre",title,comparison["message"],"comparisons")

        # Il radar è una vista aggiuntiva. Non cambia né riduce lo spazio di clustering.
        fig=base(title,f"{pair.iloc[0].Player} e {pair.iloc[1].Player} · radar descrittivo su cinque indicatori",
                 "Scala 0-100: percentili con lo stesso riferimento di 377 giocatori. REB36 somma i due tipi di rimbalzo solo per questa visualizzazione.")
        ax=fig.add_axes([.30,.31,.40,.48],projection="polar")
        ax.set_theta_offset(np.pi/2);ax.set_theta_direction(-1)
        angles=np.linspace(0,2*np.pi,len(features),endpoint=False)
        for j,(pid,player) in enumerate(pair.iterrows()):
            values=bundle["percentiles"].loc[pid,features].to_numpy()
            ax.plot(np.r_[angles,angles[0]],np.r_[values,values[0]],color=PAIR_COLORS[j],lw=3,ls="-" if j==0 else "--")
            ax.fill(np.r_[angles,angles[0]],np.r_[values,values[0]],color=PAIR_COLORS[j],alpha=.10)
            x=.16+j*.68
            photo(fig,pid,[x-.115,.43,.23,.26])
            fig.text(x,.40,textwrap.fill(player.Player,19),ha="center",fontsize=18,fontweight="bold",color=PAIR_COLORS[j])
        ax.set_xticks(angles,[LABELS[f].replace("Rimbalzi totali","Rimbalzi\ntotali").replace("Tentativi da tre","Tentativi\nda tre") for f in features],fontsize=13)
        ax.set_ylim(0,100);ax.set_yticks([25,50,75,100]);ax.set_yticklabels(["25","50","75","100"],fontsize=10,color=MUTED)
        ax.spines["polar"].set_color(GRID);ax.grid(color=GRID,alpha=.8)
        labels=[LABELS[f] for f in features]
        table=fig.add_axes([.14,.135,.72,.125]);table.axis("off")
        cell_text=[[str(player.Player)]+[f"{player[f]:.1f}" for f in features] for _,player in pair.iterrows()]
        t=table.table(cellText=cell_text,colLabels=["Valori per 36 minuti"]+labels,cellLoc="center",loc="center",colWidths=[.25]+[.15]*5)
        t.auto_set_font_size(False);t.set_fontsize(12);t.scale(1,1.9)
        for (r,cc),cell in t.get_celld().items():
            cell.set_facecolor(BG);cell.set_edgecolor(GRID);cell.get_text().set_color(MUTED if r==0 else PAIR_COLORS[r-1])
        save(fig,f"07_{comparison['key']}_radar",title,comparison["message"],"comparisons","appendix")

    title="Una mappa per orientarsi fra i profili"
    fig=base(title,"PCA della rappresentazione A · cinque profili · stessi modelli originali",
             "La proiezione mostra il 61,3% della varianza. I gruppi sono stimati in otto dimensioni; le etichette evidenziano casi illustrativi.")
    ax=fig.add_axes([.10,.22,.63,.57]);axis(ax)
    pca=bundle["pca"]
    for cluster,profile in profiles.items():
        points=pca.loc[pca.cluster.eq(cluster)]
        ax.scatter(points.PC1,points.PC2,s=20,color=profile["color"],alpha=.45,label=profile["short"])
    # Poche etichette con spostamenti dichiarati, per non rendere il grafico illeggibile.
    annotation_offsets={"jokicni01":(12,13),"goberru01":(12,-22),"doncilu01":(10,8),"jamesle01":(-125,15),"curryst01":(10,13),"brunsja01":(-125,-23)}
    for pid,offset in annotation_offsets.items():
        point=pca.loc[pid]
        ax.scatter(point.PC1,point.PC2,s=75,color=profiles[int(point.cluster)]["color"],edgecolor=TEXT,lw=1.3,zorder=4)
        ax.annotate(players.loc[pid,"Player"],(point.PC1,point.PC2),xytext=offset,textcoords="offset points",fontsize=12,
                    arrowprops={"arrowstyle":"-","color":MUTED,"lw":.7},color=TEXT)
    ax.set(xlabel="Componente 1 · 36,6%",ylabel="Componente 2 · 24,7%")
    ax.legend(loc="center left",bbox_to_anchor=(1.03,.5),frameon=False,fontsize=13)
    save(fig,"08_mappa_profili",title,"I profili occupano regioni dello spazio statistico, con zone di sovrapposizione.","overview")

    title="Il dettaglio cambia più della divisione generale"
    fig=base(title,"Confronto fra produzione A e stile B sugli stessi 377 giocatori",
             "Conteggio dopo allineamento descrittivo delle etichette. Le assegnazioni originali e gli ARI restano invariati.")
    ax=fig.add_axes([.18,.32,.67,.40]);axis(ax)
    rows=bundle["summary"]["representation_comparison"]
    for i,row in enumerate(rows):
        changed=int(row["changed_after_alignment"]);unchanged=int(row["n"]-changed)
        ax.barh(1-i,unchanged/row["n"]*100,color="#526578",height=.48)
        ax.barh(1-i,changed/row["n"]*100,left=unchanged/row["n"]*100,color=PAIR_COLORS[0],height=.48)
        ax.text(unchanged/row["n"]*50,1-i,f"{unchanged} stesso gruppo",va="center",ha="center",fontsize=17)
        ax.text(101,1-i,f"{changed} cambiano\n({changed/row['n']:.1%})",va="center",fontsize=17,color=PAIR_COLORS[0])
    ax.set_yticks([1,0],["Due gruppi","Cinque profili"],fontsize=18)
    ax.set_xlim(0,118);ax.set_xticks([0,25,50,75,100]);ax.xaxis.set_major_formatter(PercentFormatter())
    save(fig,"09_sensibilita_ab",title,"Cambiano 14 giocatori a K=2 e 65 a K=5: i dettagli dipendono di più dalla rappresentazione.","method")

    title="Le associazioni fra statistiche contano"
    fig=base(title,"Riferimento diagnostico su A · 100 repliche · stessa ricerca su K=2,...,10",
             "Ogni replica conserva i valori di ciascuna caratteristica e rimescola le associazioni. Il confronto non dimostra categorie naturali.")
    ax=fig.add_axes([.12,.24,.76,.53]);axis(ax)
    ax.hist(bundle["permutation"].max_silhouette,bins=16,color=PAIR_COLORS[1],alpha=.9,label="Massimi rimescolati")
    actual=bundle["summary"]["permutation"]["T_real"]
    ax.axvline(actual,color=PAIR_COLORS[0],lw=3,label=f"Massimo reale: {actual:.3f}")
    ax.set(xlabel="Migliore silhouette nella griglia",ylabel="Numero di repliche")
    ax.legend(loc="upper right",frameon=False,fontsize=17)
    save(fig,"10_riferimento",title,"Nessuna delle 100 repliche rimescolate raggiunge il massimo reale osservato.","method","appendix")
    return index
