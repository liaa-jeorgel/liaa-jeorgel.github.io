"""Gera o projecto Hyperframes 0.9.100 do vídeo do estudo (PM2.5 em Luanda, 8 cenas).

Reutiliza os 8 WAVs Azure pt-BR-FranciscaNeural e os tempos exactos originais (145.369 s),
com gráficos derivados dos ficheiros reais em assets/data/ e coreografia GSAP multi-beat.
"""
from __future__ import annotations

import csv
import datetime as dt
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "assets" / "data"
P = ROOT / "video-hyperframes-estudo"
A = P / "assets"
C = P / "compositions"

TOTAL_DUR = 145.369

SCENES = [
    {
        "id": "pergunta",
        "step": "01 · Pergunta",
        "kicker": "LUANDA, ANGOLA · 8,84° S, 13,23° E",
        "title": "Podemos antecipar o <em>PM2.5</em>?",
        "narration": "O projeto investiga partículas finas no ar de Luanda. A pergunta é: usando dados do passado, podemos antecipar a concentração uma, três ou seis horas depois?",
        "start": 0,
        "duration": 12.16,
        "audio_duration": 11.360,
    },
    {
        "id": "fontes",
        "step": "02 · Fontes",
        "kicker": "INTEGRAÇÃO MULTIVARIADA · OPENWEATHER UTC",
        "title": "A mesma hora, <em>informações diferentes</em>",
        "narration": "Os arquivos atribuídos à OpenWeather reúnem concentrações de PM dois ponto cinco e dados meteorológicos, como temperatura, umidade, pressão e vento. A integração usa os mesmos horários em UTC. Coincidência no tempo não demonstra causalidade.",
        "start": 12.16,
        "duration": 17.961,
        "audio_duration": 17.161,
    },
    {
        "id": "serie",
        "step": "03 · Série",
        "kicker": "HISTÓRICO · DEZEMBRO DE 2020 A SETEMBRO DE 2026",
        "title": "O que os <em>dados</em> mostram?",
        "narration": "O histórico fornecido contém 49896 observações horárias. A cobertura é de noventa e oito vírgula zero dois por cento. A curva apresenta médias diárias dos valores disponíveis. Essas médias podem suavizar picos horários.",
        "start": 30.12,
        "duration": 18.193,
        "audio_duration": 17.393,
    },
    {
        "id": "lacunas",
        "step": "04 · Lacunas",
        "kicker": "QUALIDADE DOS DADOS · SÉRIE INTERROMPIDA",
        "title": "Uma lacuna <em>não é zero</em>",
        "narration": "Existem mil e oito horas ausentes, distribuídas em trinta episódios. A maior lacuna contém cento e vinte horas sem observação. As ausências interrompem a curva: não foram preenchidas nem transformadas em concentração zero.",
        "start": 48.313,
        "duration": 16.118,
        "audio_duration": 15.318,
    },
    {
        "id": "preparacao",
        "step": "05 · Pipeline",
        "kicker": "AUDITORIA · MESMA APLICAÇÃO",
        "title": "Uma aplicação, <em>operações rastreáveis</em>",
        "narration": "A aplicação confere horários, unidades e duplicações, alinha as fontes na grade horária e organiza os conjuntos supervisionados. Os valores de concentração são preservados. Este fluxo explica operações da mesma aplicação; não representa sistemas independentes nem uma gravação da tela.",
        "start": 64.432,
        "duration": 20.51,
        "audio_duration": 19.710,
    },
    {
        "id": "horizontes",
        "step": "06 · Horizontes",
        "kicker": "EXEMPLO REAL · 02/12/2020 ÀS 12:00 UTC",
        "title": "O passado entra. <em>O futuro é o alvo.</em>",
        "narration": "Na origem deste exemplo, as entradas usam somente horários anteriores. Os alvos são as concentrações observadas uma, três e seis horas depois. Os marcadores são dados históricos usados para aprender e avaliar no futuro. Não são previsões. A disponibilidade com uma hora de atraso é uma hipótese retrospectiva, não uma latência comprovada.",
        "start": 84.942,
        "duration": 23.947,
        "audio_duration": 23.147,
    },
    {
        "id": "avaliacao",
        "step": "07 · Modelos",
        "kicker": "PRÓXIMA ETAPA · MODELAGEM CRONOLÓGICA",
        "title": "Comparar antes <em>de concluir</em>",
        "narration": "O próximo passo é estabelecer a persistência como referência e treinar Random Forest e LSTM. A avaliação deve usar separação cronológica, os mesmos períodos de teste e métricas de erro por horizonte. Ainda não há resultados preditivos para apresentar.",
        "start": 108.889,
        "duration": 17.992,
        "audio_duration": 17.192,
    },
    {
        "id": "conclusao",
        "step": "08 · Síntese",
        "kicker": "ESTUDO ABERTO · PORTAL DE INVESTIGAÇÃO",
        "title": "Dados preparados. <em>Pesquisa em evolução.</em>",
        "narration": "A preparação torna os dados verificáveis e explicita suas limitações. O site reúne a série, as lacunas, o método e os materiais. Explore os dados e acompanhe a próxima etapa: verificar o quanto é possível antecipar o PM dois ponto cinco em Luanda.",
        "start": 126.88,
        "duration": 18.489,
        "audio_duration": 17.689,
    },
]

BASE_CSS = """*{box-sizing:border-box}
#root{position:absolute;inset:0;width:1920px;height:1080px;overflow:hidden;background:radial-gradient(1250px 800px at 78% 18%,#18241c 0%,#0f1612 52%,#0b110d 100%);color:#f4f3ed;font-family:Inter,ui-sans-serif,system-ui,-apple-system,sans-serif}
.clip{position:relative;width:1920px;height:1080px;overflow:hidden}
.dot-grid{position:absolute;inset:0;background-image:radial-gradient(rgba(244,243,237,.055) 1px,transparent 1px);background-size:28px 28px;pointer-events:none}
.orb{position:absolute;border-radius:50%;pointer-events:none}
.orb-amber{width:760px;height:760px;right:-140px;top:-160px;background:radial-gradient(circle,rgba(240,154,84,.16) 0%,rgba(240,154,84,0) 68%)}
.orb-sage{width:680px;height:680px;left:-150px;bottom:-180px;background:radial-gradient(circle,rgba(126,200,150,.13) 0%,rgba(126,200,150,0) 68%)}
.orb-teal{width:540px;height:540px;left:45%;top:12%;background:radial-gradient(circle,rgba(92,184,199,.09) 0%,rgba(92,184,199,0) 68%)}
.bokeh-layer{position:absolute;inset:0;pointer-events:none}
.pdot{position:absolute;border-radius:50%;background:radial-gradient(circle,rgba(255,190,133,.55) 0%,rgba(240,154,84,0) 72%)}
.pdot.sage{background:radial-gradient(circle,rgba(126,200,150,.48) 0%,rgba(126,200,150,0) 72%)}
.canvas{position:relative;width:1920px;height:1080px;padding:34px 76px 124px;display:flex;flex-direction:column;justify-content:flex-start}
.topbar{display:flex;align-items:center;justify-content:space-between;padding-bottom:16px;border-bottom:1px solid rgba(244,243,237,.10);position:relative;z-index:4}
.brand{display:flex;align-items:center;gap:12px;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:18px;letter-spacing:.10em;color:#f4f3ed;font-weight:700;white-space:nowrap}
.brand-mark{width:34px;height:34px;border-radius:9px;background:rgba(240,154,84,.14);border:1px solid rgba(240,154,84,.36);display:flex;align-items:center;justify-content:center;color:#f09a54;flex-shrink:0}
.brand small{color:#9eb3a6;font-weight:500;letter-spacing:.07em;font-size:16px;white-space:nowrap}
.rail{display:flex;align-items:center;gap:7px;flex-shrink:0}
.rail-pill{position:relative;overflow:hidden;padding:6px 12px;border-radius:999px;border:1px solid rgba(244,243,237,.12);background:rgba(18,27,21,.75);color:#90a498;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;letter-spacing:.03em;white-space:nowrap}
.rail-pill.is-done{border-color:rgba(126,200,150,.32);color:#9fd8b1;background:rgba(24,42,30,.7)}
.rail-pill.is-active{border-color:rgba(240,154,84,.65);color:#fff2e3;background:rgba(52,33,19,.85);font-weight:700}
.rail-fill{position:absolute;left:0;top:0;bottom:0;width:100%;background:rgba(240,154,84,.22);transform-origin:left center;transform:scaleX(0);pointer-events:none}
.kicker{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:17px;letter-spacing:.12em;color:#f09a54;text-transform:uppercase}
.title-wrap{padding-bottom:4px}
h1{font-family:"EB Garamond",Georgia,serif;font-weight:500;font-size:66px;line-height:1.1;color:#f4f3ed;letter-spacing:-.015em;margin:8px 0 0}
h1 em{font-style:italic;color:#f09a54}
.glass{background:rgba(17,26,20,.84);border:1px solid rgba(244,243,237,.12);border-radius:20px;box-shadow:0 24px 60px rgba(0,0,0,.38)}
.glass-amber{background:rgba(34,24,16,.86);border:1px solid rgba(240,154,84,.42);border-radius:18px}
.glass-sage{background:rgba(16,31,22,.86);border:1px solid rgba(126,200,150,.38);border-radius:18px}
.glass-teal{background:rgba(15,28,31,.86);border:1px solid rgba(92,184,199,.38);border-radius:18px}
.foot{position:absolute;left:76px;right:76px;bottom:22px;display:flex;justify-content:space-between;align-items:center;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;letter-spacing:.08em;color:#8ea396;z-index:4}
.time-progress{position:absolute;bottom:0;left:0;width:100%;height:5px;background:linear-gradient(90deg,#f09a54 0%,#7ec896 100%);transform-origin:left center;z-index:5}
.photo-bg{position:absolute;inset:0;overflow:hidden}
.photo-bg img{width:100%;height:100%;object-fit:cover;object-position:center 42%;display:block}
.photo-scrim{position:absolute;inset:0;background:linear-gradient(100deg,rgba(10,16,12,.95) 0%,rgba(10,16,12,.84) 46%,rgba(12,20,15,.52) 100%),linear-gradient(180deg,rgba(10,16,12,.68) 0%,rgba(10,16,12,.15) 35%,rgba(10,16,12,.88) 100%)}
.photo-credit{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;color:#b2c4b8;letter-spacing:.03em}
"""

EXTRA_CSS = """
.pill-badge{display:inline-flex;align-items:center;gap:10px;padding:9px 16px;border-radius:999px;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;letter-spacing:.05em;border:1px solid rgba(244,243,237,.16);background:rgba(17,26,20,.82);color:#d7e3db}
.pill-badge.amber{border-color:rgba(240,154,84,.48);background:rgba(46,30,17,.85);color:#ffd5ab}
.pill-badge.sage{border-color:rgba(126,200,150,.48);background:rgba(18,38,25,.85);color:#aee3be}
.pill-badge.teal{border-color:rgba(92,184,199,.48);background:rgba(16,35,40,.85);color:#a6e3ee}
.pill-badge.warn{border-color:rgba(232,122,100,.52);background:rgba(48,22,18,.88);color:#ffb8aa}
.h1-hero{font-size:84px;line-height:1.0;margin-top:16px}
.hero-sub{font-size:26px;line-height:1.42;color:#cedad2;margin:18px 0 0;max-width:740px}
.hero-grid{display:grid;grid-template-columns:1.08fr .92fr;gap:48px;align-items:center;margin-top:34px;flex:1}
.horizons-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:30px}
.h-card{padding:20px 22px;border-radius:16px;background:rgba(17,26,20,.88);border:1px solid rgba(240,154,84,.36)}
.h-card strong{display:block;font-family:"EB Garamond",Georgia,serif;font-size:48px;line-height:1;color:#f09a54;font-weight:500}
.h-card span{display:block;font-size:19px;color:#d6e2da;margin-top:8px}
.scale-card{padding:30px;display:flex;flex-direction:column;gap:14px;align-items:center}
.scale-title{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:17px;letter-spacing:.1em;color:#b8c7bd;text-transform:uppercase;align-self:flex-start}
.conv-grid{display:grid;grid-template-columns:480px 280px 1fr;gap:28px;align-items:center;margin-top:26px;flex:1}
.stack-col{display:flex;flex-direction:column;gap:20px}
.src-box{padding:24px 26px}
.src-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}
.src-head h2{font-family:"EB Garamond",Georgia,serif;font-size:36px;font-weight:500;margin:0;color:#f4f3ed}
.meteo-tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.m-tile{padding:14px 16px;border-radius:14px;background:rgba(13,22,25,.88);border:1px solid rgba(92,184,199,.24);display:flex;align-items:center;gap:12px}
.m-tile strong{display:block;font-size:19px;color:#f4f3ed}
.m-tile span{display:block;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;color:#8fd3df;margin-top:2px}
.sync-hub{display:flex;flex-direction:column;align-items:center;justify-content:center;position:relative;height:360px}
.sync-core{width:144px;height:144px;border-radius:50%;background:radial-gradient(circle,rgba(240,154,84,.22) 0%,rgba(17,26,20,.94) 72%);border:2px solid rgba(240,154,84,.65);display:flex;flex-direction:column;align-items:center;justify-content:center;z-index:2}
.sync-core strong{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:32px;color:#ffd5ab}
.sync-core span{font-size:16px;color:#c2d1c7;margin-top:2px}
.record-card{padding:26px 28px;display:flex;flex-direction:column;gap:18px}
.record-card h3{font-family:"EB Garamond",Georgia,serif;font-size:34px;font-weight:500;margin:0;color:#f4f3ed}
.rec-row{display:grid;grid-template-columns:150px 1fr;gap:12px;padding:12px 14px;border-radius:12px;background:rgba(12,18,14,.85);border:1px solid rgba(244,243,237,.08);font-size:19px}
.rec-row b{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;color:#f09a54}
.serie-top{display:flex;justify-content:space-between;align-items:flex-end;gap:32px;margin-top:16px}
.kpi-strip{display:flex;gap:18px}
.kpi-card{padding:18px 24px;display:flex;align-items:center;gap:18px;min-width:290px}
.kpi-num{font-family:"EB Garamond",Georgia,serif;font-size:52px;line-height:1;color:#f09a54;font-weight:500}
.kpi-meta strong{display:block;font-size:20px;color:#f4f3ed}
.kpi-meta span{display:block;font-size:17px;color:#9eb3a6;margin-top:4px}
.chart-panel{margin-top:20px;padding:24px 28px 20px;position:relative;flex:1;display:flex;flex-direction:column}
.chart-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.chart-stage{position:relative;flex:1;width:100%;min-height:0}
.scanline{position:absolute;top:10px;bottom:34px;left:64px;width:2px;background:linear-gradient(180deg,rgba(240,154,84,0) 0%,#f09a54 50%,rgba(240,154,84,0) 100%);pointer-events:none}
.pin-callout{position:absolute;padding:12px 16px;border-radius:14px;background:rgba(28,20,14,.94);border:1px solid rgba(240,154,84,.6);box-shadow:0 12px 30px rgba(0,0,0,.45)}
.pin-callout strong{display:block;font-size:21px;color:#ffd5ab}
.pin-callout span{display:block;font-size:16px;color:#d6c9ba;margin-top:2px}
.lac-head{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-top:16px}
.lac-pills{display:flex;gap:14px}
.lac-pill{padding:14px 20px;min-width:190px}
.lac-pill strong{display:block;font-family:"EB Garamond",Georgia,serif;font-size:44px;line-height:1;color:#f09a54;font-weight:500}
.lac-pill span{display:block;font-size:17px;color:#cbd8cf;margin-top:4px}
.lac-grid{display:grid;grid-template-columns:1.45fr .85fr;gap:26px;margin-top:22px;flex:1}
.lac-left,.lac-right{display:flex;flex-direction:column;gap:18px}
.strip-card{padding:20px 24px}
.zoom-card{padding:22px 24px;flex:1;display:flex;flex-direction:column;justify-content:space-between}
.cmp-card{padding:24px 26px;flex:1;display:flex;flex-direction:column;justify-content:space-between}
.cmp-card h3{font-family:"EB Garamond",Georgia,serif;font-size:32px;font-weight:500;margin:0}
.cmp-card p{font-size:19px;line-height:1.4;color:#cbd8cf;margin:8px 0 0}
.pipe-frame{margin-top:22px;padding:28px 30px;display:flex;flex-direction:column;gap:24px;flex:1}
.pipe-nodes{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:26px;position:relative;margin-top:6px}
.pipe-node{padding:24px 22px;display:flex;flex-direction:column;gap:12px;position:relative;z-index:2}
.pipe-num{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;color:#f09a54;letter-spacing:.08em}
.pipe-node h3{font-family:"EB Garamond",Georgia,serif;font-size:34px;font-weight:500;margin:0;color:#f4f3ed}
.pipe-node p{font-size:19px;line-height:1.42;color:#c2d0c7;margin:0}
.retention-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.ret-card{padding:16px 20px;border-radius:14px;background:rgba(13,20,16,.86);border:1px solid rgba(126,200,150,.28)}
.ret-top{display:flex;justify-content:space-between;font-size:19px;color:#eef3eb;margin-bottom:10px}
.ret-bar-bg{height:10px;border-radius:999px;background:rgba(244,243,237,.10);overflow:hidden}
.ret-bar-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#f09a54,#7ec896);transform-origin:left center}
.hor-head{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-top:16px}
.hor-panel{margin-top:20px;padding:24px 28px;flex:1;display:flex;flex-direction:column;position:relative}
.hor-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:16px}
.hor-val-card{padding:16px 20px;display:flex;justify-content:space-between;align-items:center}
.hor-val-card b{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:22px;color:#f09a54}
.hor-val-card strong{font-family:"EB Garamond",Georgia,serif;font-size:38px;color:#f4f3ed;font-weight:500}
.mod-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin-top:24px}
.mod-card{padding:26px 28px;display:flex;flex-direction:column;gap:14px}
.mod-card h3{font-family:"EB Garamond",Georgia,serif;font-size:38px;font-weight:500;margin:0;color:#f4f3ed}
.mod-card p{font-size:19px;line-height:1.42;color:#c2d0c7;margin:0}
.split-panel{margin-top:22px;padding:24px 28px;display:flex;flex-direction:column;gap:18px}
.split-bar{display:grid;grid-template-columns:54fr 17.5fr 28.5fr;gap:8px;height:52px}
.split-seg{border-radius:12px;display:flex;align-items:center;justify-content:space-between;padding:0 18px;font-size:18px;font-weight:600;transform-origin:left center}
.bento-4{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.portal-tile{padding:24px 26px;display:flex;flex-direction:column;gap:10px}
.portal-tile span{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;color:#f09a54}
.portal-tile h3{font-family:"EB Garamond",Georgia,serif;font-size:34px;font-weight:500;margin:0;color:#f4f3ed}
.portal-tile p{font-size:19px;line-height:1.4;color:#cbd8cf;margin:0}
"""

PARTICLE_COORDS = [
    (9, 18, 12, ""),
    (16, 62, 18, "sage"),
    (24, 34, 9, ""),
    (31, 78, 14, "sage"),
    (41, 22, 16, ""),
    (48, 68, 11, "sage"),
    (56, 15, 20, ""),
    (63, 74, 13, "sage"),
    (71, 28, 10, ""),
    (78, 56, 18, "sage"),
    (84, 19, 12, ""),
    (89, 71, 15, ""),
    (93, 40, 11, "sage"),
    (12, 84, 10, ""),
]


def load_real_data() -> dict:
    audit = json.loads((DATA / "audit.json").read_text(encoding="utf-8"))
    lacunas = json.loads((DATA / "lacunas.json").read_text(encoding="utf-8"))

    with (DATA / "serie-diaria.csv").open(encoding="utf-8") as fh:
        daily_rows = list(csv.DictReader(fh))
    with (DATA / "exemplo-horario.csv").open(encoding="utf-8") as fh:
        hourly_rows = list(csv.DictReader(fh))

    temps = [float(r["temperature_mean_degC"]) for r in daily_rows if r["temperature_mean_degC"]]
    hums = [float(r["humidity_mean_pct"]) for r in daily_rows if r["humidity_mean_pct"]]
    winds = [float(r["wind_speed_mean_m_s"]) for r in daily_rows if r["wind_speed_mean_m_s"]]

    return {
        "audit": audit,
        "lacunas": lacunas,
        "daily": daily_rows,
        "hourly": hourly_rows,
        "temp_avg": sum(temps) / len(temps),
        "hum_avg": sum(hums) / len(hums),
        "wind_avg": sum(winds) / len(winds),
    }


def build_daily_svg(daily_rows: list[dict]) -> tuple[str, float, float, float, float]:
    w, h = 1710.0, 380.0
    pad_l, pad_r, pad_t, pad_b = 64.0, 26.0, 24.0, 42.0
    pw = w - pad_l - pad_r
    ph = h - pad_t - pad_b
    n = len(daily_rows)
    y_max = 175.0

    def x_pos(i: int) -> float:
        return pad_l + (i / max(1, n - 1)) * pw

    def y_pos(v: float) -> float:
        return pad_t + ph - min(1.0, max(0.0, v / y_max)) * ph

    segments: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] = []
    peak_xy = (pad_l, pad_t)
    hourly_peak_x = pad_l

    for i, r in enumerate(daily_rows):
        if r["date_utc"] == "2022-07-29":
            hourly_peak_x = x_pos(i)
        if r["pm25_mean_ug_m3"]:
            val = float(r["pm25_mean_ug_m3"])
            pt = (x_pos(i), y_pos(val))
            cur.append(pt)
            if r["date_utc"] == "2023-07-18":
                peak_xy = pt
        else:
            if cur:
                segments.append(cur)
                cur = []
    if cur:
        segments.append(cur)

    line_paths = []
    area_paths = []
    y_base = pad_t + ph
    for seg in segments:
        d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in seg)
        line_paths.append(f'<path d="{d}" fill="none" stroke="#f09a54" stroke-width="2.1" stroke-linejoin="round"/>')
        da = f"M {seg[0][0]:.1f},{y_base:.1f} L " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in seg) + f" L {seg[-1][0]:.1f},{y_base:.1f} Z"
        area_paths.append(f'<path d="{da}" fill="url(#serieGrad)"/>')

    grid = []
    for tick in (0, 50, 100, 150):
        yy = y_pos(float(tick))
        grid.append(f'<line x1="{pad_l:.1f}" y1="{yy:.1f}" x2="{w - pad_r:.1f}" y2="{yy:.1f}" stroke="rgba(244,243,237,.08)"/>')
        grid.append(f'<text x="{pad_l - 12:.1f}" y="{yy + 5:.1f}" text-anchor="end" fill="#8ea396" font-size="16" font-family="JetBrains Mono,monospace">{tick}</text>')

    mean_y = y_pos(24.44)
    grid.append(f'<line x1="{pad_l:.1f}" y1="{mean_y:.1f}" x2="{w - pad_r:.1f}" y2="{mean_y:.1f}" stroke="#7ec896" stroke-width="1.5" stroke-dasharray="7 6" opacity=".85"/>')
    grid.append(f'<text x="{w - pad_r - 8:.1f}" y="{mean_y - 8:.1f}" text-anchor="end" fill="#9fd8b1" font-size="16" font-family="JetBrains Mono,monospace">Média 24,44 µg/m³</text>')

    year_ticks = []
    seen = set()
    for i, r in enumerate(daily_rows):
        yr = r["date_utc"][:4]
        if yr != "2020" and yr not in seen and r["date_utc"].endswith("-01-01"):
            seen.add(yr)
            xx = x_pos(i)
            year_ticks.append(f'<line x1="{xx:.1f}" y1="{y_base:.1f}" x2="{xx:.1f}" y2="{y_base + 7:.1f}" stroke="rgba(244,243,237,.22)"/>')
            year_ticks.append(f'<text x="{xx:.1f}" y="{y_base + 27:.1f}" text-anchor="middle" fill="#a8bab0" font-size="16" font-family="JetBrains Mono,monospace">{yr}</text>')

    svg = (
        f'<svg viewBox="0 0 {int(w)} {int(h)}" width="100%" height="100%" preserveAspectRatio="none">'
        f'<defs><linearGradient id="serieGrad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f09a54" stop-opacity=".38"/>'
        f'<stop offset="100%" stop-color="#f09a54" stop-opacity=".02"/></linearGradient></defs>'
        f'{"".join(grid)}{"".join(year_ticks)}'
        f'<g class="serie-clip">{"".join(area_paths)}{"".join(line_paths)}</g>'
        f'<circle class="peak-ring" cx="{peak_xy[0]:.1f}" cy="{peak_xy[1]:.1f}" r="16" fill="none" stroke="#f09a54" stroke-width="2.5"/>'
        f'<circle class="peak-dot" cx="{peak_xy[0]:.1f}" cy="{peak_xy[1]:.1f}" r="6.5" fill="#ffd5ab" stroke="#18241c" stroke-width="2"/>'
        f'<line class="hpeak-line" x1="{hourly_peak_x:.1f}" y1="{pad_t:.1f}" x2="{hourly_peak_x:.1f}" y2="{y_base:.1f}" stroke="#5cb8c7" stroke-width="2" stroke-dasharray="6 5"/>'
        f'<circle class="hpeak-dot" cx="{hourly_peak_x:.1f}" cy="{pad_t + 16:.1f}" r="6" fill="#a6e3ee"/>'
        f'</svg>'
    )
    return svg, peak_xy[0] / w * 100.0, peak_xy[1] / h * 100.0, hourly_peak_x / w * 100.0, y_base


def build_lacunas_svgs(lacunas: list[dict], daily_rows: list[dict]) -> tuple[str, str]:
    t0 = dt.datetime.fromisoformat("2020-12-01T12:00:00+00:00").timestamp()
    t1 = dt.datetime.fromisoformat("2026-09-22T11:00:00+00:00").timestamp()
    span = t1 - t0
    sw, sh = 960.0, 114.0
    bars = []
    max_x0, max_x1 = 0.0, 0.0
    for ep in lacunas:
        s = dt.datetime.fromisoformat(ep["start_utc"]).timestamp()
        e = dt.datetime.fromisoformat(ep["end_utc"]).timestamp() + 3600.0
        x0 = 24.0 + ((s - t0) / span) * (sw - 48.0)
        x1 = 24.0 + ((e - t0) / span) * (sw - 48.0)
        bw = max(4.0, x1 - x0)
        is_max = ep["hours"] == 120
        col = "#e87a64" if is_max else "#f09a54"
        op = "1" if is_max else ".78"
        if is_max:
            max_x0, max_x1 = x0, x0 + bw
        bars.append(f'<rect class="gap-notch" x="{x0:.1f}" y="34" width="{bw:.1f}" height="42" rx="2" fill="{col}" opacity="{op}"/>')

    strip_svg = (
        f'<svg viewBox="0 0 {int(sw)} {int(sh)}" width="100%" height="114">'
        f'<rect x="24" y="34" width="{int(sw - 48)}" height="42" rx="8" fill="rgba(126,200,150,.15)" stroke="rgba(126,200,150,.35)"/>'
        f'{"".join(bars)}'
        f'<rect x="{max_x0 - 4:.1f}" y="28" width="{(max_x1 - max_x0) + 8:.1f}" height="54" rx="5" fill="none" stroke="#ffb8aa" stroke-width="2"/>'
        f'<text x="24" y="102" fill="#9eb3a6" font-size="16" font-family="JetBrains Mono,monospace">Dez 2020</text>'
        f'<text x="{(max_x0 + max_x1) / 2:.1f}" y="19" text-anchor="middle" fill="#ffb8aa" font-size="16" font-family="JetBrains Mono,monospace">120 h · Mar–Abr 2025</text>'
        f'<text x="{int(sw - 24)}" y="102" text-anchor="end" fill="#9eb3a6" font-size="16" font-family="JetBrains Mono,monospace">Set 2026</text>'
        f'</svg>'
    )

    # Zoom around 2025-03-20 to 2025-04-12
    sub = [r for r in daily_rows if "2025-03-20" <= r["date_utc"] <= "2025-04-12"]
    zw, zh = 960.0, 260.0
    pl, pr, pt, pb = 56.0, 24.0, 24.0, 42.0
    pw, ph = zw - pl - pr, zh - pt - pb
    segs: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] = []
    gap_start_i, gap_end_i = None, None
    for i, r in enumerate(sub):
        xx = pl + (i / max(1, len(sub) - 1)) * pw
        if r["pm25_mean_ug_m3"]:
            val = float(r["pm25_mean_ug_m3"])
            yy = pt + ph - min(1.0, val / 60.0) * ph
            cur.append((xx, yy))
        else:
            if gap_start_i is None:
                gap_start_i = i
            gap_end_i = i
            if cur:
                segs.append(cur)
                cur = []
    if cur:
        segs.append(cur)

    gx0 = pl + ((gap_start_i - 0.35) / max(1, len(sub) - 1)) * pw
    gx1 = pl + ((gap_end_i + 0.35) / max(1, len(sub) - 1)) * pw
    zpaths = []
    for seg in segs:
        d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in seg)
        zpaths.append(f'<path class="zoom-line" d="{d}" fill="none" stroke="#f09a54" stroke-width="3.2" stroke-linecap="round"/>')
        for x, y in seg:
            zpaths.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#ffd5ab"/>')

    zoom_svg = (
        f'<svg viewBox="0 0 {int(zw)} {int(zh)}" width="100%" height="260">'
        f'<defs><pattern id="gapHatch" width="10" height="10" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">'
        f'<line x1="0" y1="0" x2="0" y2="10" stroke="rgba(232,122,100,.35)" stroke-width="2"/></pattern></defs>'
        f'<rect class="zoom-gap-box" x="{gx0:.1f}" y="{pt:.1f}" width="{gx1 - gx0:.1f}" height="{ph:.1f}" rx="8" fill="url(#gapHatch)" stroke="rgba(232,122,100,.65)" stroke-dasharray="6 5"/>'
        f'<line x1="{pl:.1f}" y1="{pt + ph:.1f}" x2="{zw - pr:.1f}" y2="{pt + ph:.1f}" stroke="rgba(244,243,237,.18)"/>'
        f'<text x="{pl - 10:.1f}" y="{pt + 10:.1f}" text-anchor="end" fill="#8ea396" font-size="16" font-family="JetBrains Mono,monospace">60</text>'
        f'<text x="{pl - 10:.1f}" y="{pt + ph:.1f}" text-anchor="end" fill="#8ea396" font-size="16" font-family="JetBrains Mono,monospace">0</text>'
        f'<text x="{(gx0 + gx1) / 2:.1f}" y="{pt + ph / 2 - 4:.1f}" text-anchor="middle" fill="#ffb8aa" font-size="18" font-weight="700" font-family="JetBrains Mono,monospace">120 h AUSENTES</text>'
        f'<text x="{(gx0 + gx1) / 2:.1f}" y="{pt + ph / 2 + 20:.1f}" text-anchor="middle" fill="#d8b9b2" font-size="16">30 mar — 04 abr 2025</text>'
        f'{"".join(zpaths)}'
        f'<text x="{pl:.1f}" y="{zh - 10:.1f}" fill="#9eb3a6" font-size="16" font-family="JetBrains Mono,monospace">20 mar</text>'
        f'<text x="{zw - pr:.1f}" y="{zh - 10:.1f}" text-anchor="end" fill="#9eb3a6" font-size="16" font-family="JetBrains Mono,monospace">12 abr 2025</text>'
        f'</svg>'
    )
    return strip_svg, zoom_svg


def build_horizontes_svg(hourly_rows: list[dict]) -> str:
    w, h = 1710.0, 410.0
    pl, pr, pt, pb = 72.0, 42.0, 52.0, 48.0
    pw, ph = w - pl - pr, h - pt - pb
    n = len(hourly_rows)
    y_max = 86.0

    def xp(i: int) -> float:
        return pl + (i / max(1, n - 1)) * pw

    def yp(v: float) -> float:
        return pt + ph - min(1.0, max(0.0, v / y_max)) * ph

    pts = [(xp(i), yp(float(r["pm2_5"]))) for i, r in enumerate(hourly_rows)]
    idx_t = next(i for i, r in enumerate(hourly_rows) if "2020-12-02 12:00" in r["timestamp_utc"])
    idx_t1 = idx_t - 1
    idx_h1 = idx_t + 1
    idx_h3 = idx_t + 3
    idx_h6 = idx_t + 6
    idx_peak = max(range(n), key=lambda i: float(hourly_rows[i]["pm2_5"]))

    x_cut = pts[idx_t][0]
    x_tm1 = pts[idx_t1][0]
    y_base = pt + ph

    past_pts = pts[: idx_t + 1]
    fut_pts = pts[idx_t:]
    d_past = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in past_pts)
    d_fut = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in fut_pts)

    grid = []
    for tk in (0, 25, 50, 75):
        yy = yp(float(tk))
        grid.append(f'<line x1="{pl:.1f}" y1="{yy:.1f}" x2="{w - pr:.1f}" y2="{yy:.1f}" stroke="rgba(244,243,237,.08)"/>')
        grid.append(f'<text x="{pl - 12:.1f}" y="{yy + 5:.1f}" text-anchor="end" fill="#8ea396" font-size="16" font-family="JetBrains Mono,monospace">{tk}</text>')

    time_labels = []
    for i in (0, 12, idx_t - 3, idx_t, idx_h3, idx_h6, n - 1):
        lbl = hourly_rows[i]["timestamp_utc"][11:16]
        col = "#ffd5ab" if i >= idx_t else "#9eb3a6"
        time_labels.append(f'<text x="{pts[i][0]:.1f}" y="{y_base + 28:.1f}" text-anchor="middle" fill="{col}" font-size="16" font-family="JetBrains Mono,monospace">{lbl}</text>')

    targets = [
        ("t1", idx_h1, "+1 h", "10,49", pt + 10),
        ("t3", idx_h3, "+3 h", "8,75", pt + 50),
        ("t6", idx_h6, "+6 h", "9,67", pt + 10),
    ]
    target_marks = []
    for cls, idx, lbl, val, box_y in targets:
        px, py = pts[idx]
        target_marks.append(
            f'<g class="target-pin target-{cls}">'
            f'<line x1="{px:.1f}" y1="{box_y + 32:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="#f09a54" stroke-width="2" stroke-dasharray="5 4"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="14" fill="none" stroke="#f09a54" stroke-width="2"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.5" fill="#ffd5ab" stroke="#18241c" stroke-width="2"/>'
            f'<rect x="{px - 56:.1f}" y="{box_y:.1f}" width="112" height="32" rx="8" fill="#2b1e14" stroke="#f09a54"/>'
            f'<text x="{px:.1f}" y="{box_y + 21:.1f}" text-anchor="middle" fill="#ffd5ab" font-size="16" font-weight="700" font-family="JetBrains Mono,monospace">{lbl} · {val}</text>'
            f'</g>'
        )

    return (
        f'<svg viewBox="0 0 {int(w)} {int(h)}" width="100%" height="100%" preserveAspectRatio="none">'
        f'<rect class="past-zone" x="{pl:.1f}" y="{pt:.1f}" width="{x_cut - pl:.1f}" height="{ph:.1f}" rx="10" fill="rgba(126,200,150,.09)"/>'
        f'<rect class="fut-zone" x="{x_cut:.1f}" y="{pt:.1f}" width="{w - pr - x_cut:.1f}" height="{ph:.1f}" rx="10" fill="rgba(240,154,84,.09)"/>'
        f'{"".join(grid)}{"".join(time_labels)}'
        f'<text x="{pl + 10:.1f}" y="26" fill="#aee3be" font-size="17" font-weight="700" font-family="JetBrains Mono,monospace">ENTRADA · HISTÓRICO ANTERIOR A t</text>'
        f'<text x="{w - pr - 10:.1f}" y="26" text-anchor="end" fill="#ffd5ab" font-size="17" font-weight="700" font-family="JetBrains Mono,monospace">ALVOS OBSERVADOS</text>'
        f'<path class="past-curve" d="{d_past}" fill="none" stroke="#7ec896" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path class="fut-curve" d="{d_fut}" fill="none" stroke="#f09a54" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<circle cx="{pts[idx_peak][0]:.1f}" cy="{pts[idx_peak][1]:.1f}" r="5.5" fill="#aee3be"/>'
        f'<text x="{pts[idx_peak][0] - 12:.1f}" y="{pts[idx_peak][1] - 12:.1f}" text-anchor="end" fill="#aee3be" font-size="16" font-family="JetBrains Mono,monospace">09:00 · 72,79</text>'
        f'<g class="delay-bracket">'
        f'<rect x="{x_tm1:.1f}" y="{pt + 14:.1f}" width="{x_cut - x_tm1:.1f}" height="{ph - 14:.1f}" fill="rgba(92,184,199,.18)" stroke="#5cb8c7" stroke-width="2" stroke-dasharray="4 4"/>'
        f'<text x="{x_tm1 - 14:.1f}" y="{y_base - 68:.1f}" text-anchor="end" fill="#a6e3ee" font-size="16" font-weight="700" font-family="JetBrains Mono,monospace">atraso 1 h (t−1 h)</text>'
        f'</g>'
        f'<line class="cut-line" x1="{x_cut:.1f}" y1="{pt:.1f}" x2="{x_cut:.1f}" y2="{y_base:.1f}" stroke="#f4f3ed" stroke-width="2.5" stroke-dasharray="7 5"/>'
        f'<rect class="cut-pill" x="{x_cut - 80:.1f}" y="6" width="160" height="28" rx="7" fill="#18241c" stroke="#f4f3ed"/>'
        f'<text class="cut-pill" x="{x_cut:.1f}" y="25" text-anchor="middle" fill="#f4f3ed" font-size="16" font-weight="700" font-family="JetBrains Mono,monospace">t · 12:00 UTC</text>'
        f'{"".join(target_marks)}'
        f'</svg>'
    )


def bokeh_html() -> str:
    return "".join(
        f'<div class="pdot {cls}" style="left:{x}%;top:{y}%;width:{sz}px;height:{sz}px"></div>'
        for x, y, sz, cls in PARTICLE_COORDS
    )


def chrome_head(idx: int) -> str:
    pills = []
    for i, sc in enumerate(SCENES):
        cls = "rail-pill"
        if i < idx:
            cls += " is-done"
        elif i == idx:
            cls += " is-active"
        fill = '<span class="rail-fill"></span>' if i == idx else ""
        pills.append(f'<span class="{cls}">{fill}{html.escape(sc["step"])}</span>')
    icon = (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round"><path d="M3 8h11a2.5 2.5 0 1 0-2.5-2.5"/>'
        '<path d="M3 12h15a2.5 2.5 0 1 1-2.5 2.5"/><path d="M3 16h7a2.5 2.5 0 1 1-2.5 2.5"/></svg>'
    )
    return (
        f'<header class="topbar">'
        f'<div class="brand"><span class="brand-mark">{icon}</span>PM2.5 / LUANDA<small>UNIPAMPA · PPGES · LIAA</small></div>'
        f'<div class="rail">{"".join(pills)}</div>'
        f'</header>'
    )


def scene_markup_and_script(idx: int, sc: dict, d: dict) -> tuple[str, str]:
    sid = sc["id"]
    dur = sc["duration"]
    p0 = sc["start"] / TOTAL_DUR
    p1 = (sc["start"] + dur) / TOTAL_DUR
    title_html = sc["title"]
    kicker = html.escape(sc["kicker"])

    base_js = [
        f"const tl=gsap.timeline({{paused:true}});",
        "tl.to('.orb-amber',{x:-46,y:28,duration:" + f"{dur:.3f},ease:'sine.inOut'}},0);",
        "tl.to('.orb-sage',{x:42,y:-24,duration:" + f"{dur:.3f},ease:'sine.inOut'}},0);",
        "tl.to('.pdot',{y:-38,x:18,opacity:.75,stagger:.12,duration:" + f"{dur:.3f},ease:'none'}},0);",
        f"tl.fromTo('.rail-fill',{{scaleX:0}},{{scaleX:1,duration:{max(0.2, dur - 0.1):.3f},ease:'none'}},0);",
        f"tl.fromTo('.time-progress',{{scaleX:{p0:.6f}}},{{scaleX:{p1:.6f},duration:{max(0.2, dur - 0.05):.3f},ease:'none'}},0);",
        "tl.fromTo('.title-inner',{y:46,opacity:0},{y:0,opacity:1,duration:0.65,ease:'power3.out'},0.08);",
    ]
    exit_t = max(0.5, dur - 0.35)

    extra_bg = ""
    credit_foot = "ESTUDO ACADÉMICO · DADOS HISTÓRICOS · VOZ SINTÉTICA AZURE"

    if sid == "pergunta":
        extra_bg = '<div class="photo-bg"><img class="hero-photo" src="assets/baia-de-luanda.webp" alt=""></div><div class="photo-scrim"></div>'
        credit_foot = "Foto: Baía de Luanda · Délcio Geovany Borges · CC BY 4.0 · recorte"
        scale_svg = (
            '<svg viewBox="0 0 640 320" width="640" height="320">'
            '<circle class="hair-ring" cx="185" cy="160" r="126" fill="rgba(244,243,237,.03)" stroke="rgba(244,243,237,.34)" stroke-width="2" stroke-dasharray="7 6"/>'
            '<line x1="185" y1="34" x2="345" y2="34" stroke="rgba(244,243,237,.35)" stroke-dasharray="4 4"/>'
            '<text x="354" y="40" fill="#d7e3db" font-size="18" font-family="JetBrains Mono,monospace">Fio de cabelo ~70 µm</text>'
            '<circle class="pm10-ring" cx="185" cy="160" r="56" fill="rgba(126,200,150,.15)" stroke="#7ec896" stroke-width="2.5"/>'
            '<line x1="223" y1="118" x2="345" y2="118" stroke="#7ec896"/>'
            '<text x="354" y="124" fill="#aee3be" font-size="18" font-family="JetBrains Mono,monospace">PM10 ≤ 10 µm</text>'
            '<circle class="pm25-pulse" cx="185" cy="160" r="32" fill="none" stroke="#f09a54" stroke-width="2"/>'
            '<circle class="pm25-core" cx="185" cy="160" r="20" fill="#f09a54"/>'
            '<line x1="205" y1="160" x2="345" y2="190" stroke="#ffd5ab" stroke-width="2"/>'
            '<text x="354" y="196" fill="#ffd5ab" font-size="22" font-weight="700" font-family="JetBrains Mono,monospace">PM2.5 ≤ 2,5 µm</text>'
            '<text x="354" y="224" fill="#b8c7bd" font-size="17">Partículas finas no ar</text>'
            '</svg>'
        )
        arc_svg = (
            '<svg viewBox="0 0 760 72" width="760" height="72" style="margin-top:26px">'
            '<path class="horizon-arc" d="M 16,54 C 180,54 240,18 380,18 C 520,18 590,46 744,24" fill="none" stroke="#f09a54" stroke-width="3" stroke-dasharray="900" stroke-dashoffset="900"/>'
            '<circle cx="16" cy="54" r="6" fill="#7ec896"/><circle cx="240" cy="30" r="6" fill="#f09a54"/><circle cx="480" cy="24" r="6" fill="#f09a54"/><circle cx="744" cy="24" r="6" fill="#ffd5ab"/>'
            '<text x="16" y="34" fill="#aee3be" font-size="16" font-family="JetBrains Mono,monospace">passado (t)</text>'
            '</svg>'
        )
        body = (
            '<div class="hero-grid">'
            '<div>'
            '<div class="pill-badge amber">QUESTÃO DE INVESTIGAÇÃO · UNIPAMPA · LIAA</div>'
            '<div class="title-wrap"><h1 class="h1-hero title-inner">Podemos antecipar<br>o <em>PM2.5</em> em Luanda?</h1></div>'
            '<p class="hero-sub">Usando dados históricos e meteorologia, podemos estimar a concentração 1, 3 ou 6 horas depois?</p>'
            f'{arc_svg}'
            '<div class="horizons-row">'
            '<div class="h-card h-c1"><strong>+1 h</strong><span>Curto prazo</span></div>'
            '<div class="h-card h-c2"><strong>+3 h</strong><span>Janela média</span></div>'
            '<div class="h-card h-c3"><strong>+6 h</strong><span>Antecipação longa</span></div>'
            '</div>'
            '</div>'
            f'<div class="glass scale-card"><span class="scale-title">ESCALA FÍSICA · DIÂMETRO AERODINÂMICO</span>{scale_svg}'
            '<div class="pill-badge sage">Pergunta de pesquisa · ainda sem previsões</div></div>'
            '</div>'
        )
        base_js.extend([
            f"tl.fromTo('.hero-photo',{{scale:1.03,x:0}},{{scale:1.12,x:-24,duration:{dur:.3f},ease:'none'}},0);",
            "tl.fromTo('.hero-sub',{y:18,opacity:0},{y:0,opacity:1,duration:0.6,ease:'power2.out'},0.35);",
            "tl.fromTo('.scale-card',{x:36,opacity:0,scale:.96},{x:0,opacity:1,scale:1,duration:0.75,ease:'power3.out'},0.55);",
            "tl.fromTo('.pm25-pulse',{scale:.85,opacity:.9},{scale:1.45,opacity:.15,transformOrigin:'center',repeat:5,yoyo:true,duration:1.4,ease:'sine.inOut'},1.0);",
            "tl.to('.horizon-arc',{strokeDashoffset:0,duration:1.6,ease:'power2.out'},6.8);",
            "tl.fromTo('.h-c1',{y:24,opacity:0,scale:.94},{y:0,opacity:1,scale:1,duration:0.5,ease:'back.out(1.4)'},7.4);",
            "tl.fromTo('.h-c2',{y:24,opacity:0,scale:.94},{y:0,opacity:1,scale:1,duration:0.5,ease:'back.out(1.4)'},8.1);",
            "tl.fromTo('.h-c3',{y:24,opacity:0,scale:.94},{y:0,opacity:1,scale:1,duration:0.5,ease:'back.out(1.4)'},8.8);",
        ])
    elif sid == "fontes":
        ta, ha, wa = f"{d['temp_avg']:.1f}".replace(".", ","), f"{d['hum_avg']:.1f}".replace(".", ","), f"{d['wind_avg']:.1f}".replace(".", ",")
        sync_svg = (
            '<svg viewBox="0 0 280 340" width="280" height="340" style="position:absolute;inset:0">'
            '<path class="flow-p" d="M 4,78 C 44,78 48,144 68,154" fill="none" stroke="#f09a54" stroke-width="3" stroke-dasharray="10 7"/>'
            '<path class="flow-m" d="M 4,262 C 44,262 48,196 68,186" fill="none" stroke="#5cb8c7" stroke-width="3" stroke-dasharray="10 7"/>'
            '<path class="flow-out" d="M 212,170 L 276,170" fill="none" stroke="#7ec896" stroke-width="3.5" stroke-dasharray="10 7"/>'
            '<circle class="orb-ring" cx="140" cy="170" r="88" fill="none" stroke="rgba(240,154,84,.4)" stroke-width="2" stroke-dasharray="18 10"/>'
            '</svg>'
        )
        body = (
            f'<div style="margin-top:16px"><div class="kicker">{kicker}</div>'
            f'<div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div></div>'
            '<div class="conv-grid">'
            '<div class="stack-col">'
            '<div class="glass-amber src-box src-pm"><div class="src-head"><h2>PM2.5</h2><span class="pill-badge amber">µg/m³</span></div>'
            '<p style="font-size:20px;color:#e6dcd0;margin:0">49.896 leituras horárias observadas (Dez 2020 — Set 2026).</p></div>'
            '<div class="glass-teal src-box src-met"><div class="src-head"><h2>Meteorologia</h2><span class="pill-badge teal">51.890 linhas</span></div>'
            '<div class="meteo-tiles">'
            f'<div class="m-tile mt-1"><div><strong>Temperatura</strong><span>Média {ta} °C</span></div></div>'
            f'<div class="m-tile mt-2"><div><strong>Umidade</strong><span>Média {ha}%</span></div></div>'
            '<div class="m-tile mt-3"><div><strong>Pressão</strong><span>Nível do mar</span></div></div>'
            f'<div class="m-tile mt-4"><div><strong>Vento</strong><span>Média {wa} m/s</span></div></div>'
            '</div></div></div>'
            f'<div class="sync-hub">{sync_svg}<div class="sync-core"><strong>UTC</strong><span>50.904 h</span></div></div>'
            '<div class="glass-sage record-card rec-box">'
            '<div style="display:flex;justify-content:space-between;align-items:center"><h3>Registro integrado por hora</h3><span class="pill-badge sage">Mesmo carimbo</span></div>'
            '<div class="rec-row"><b>timestamp</b><span>2020-12-02 12:00 UTC</span></div>'
            '<div class="rec-row"><b>PM2.5</b><span>24,99 µg/m³ (observado)</span></div>'
            '<div class="rec-row"><b>Meteorologia</b><span>Temp · Umidade · Pressão · Vento</span></div>'
            '<div class="pill-badge amber method-note" style="margin-top:4px;font-size:16px">Coincidência no tempo não demonstra causalidade</div>'
            '</div></div>'
        )
        base_js.extend([
            "tl.fromTo('.src-pm',{x:-32,opacity:0},{x:0,opacity:1,duration:0.65,ease:'power3.out'},0.6);",
            "tl.fromTo('.src-met',{x:-32,opacity:0},{x:0,opacity:1,duration:0.65,ease:'power3.out'},3.2);",
            "tl.fromTo('.mt-1',{scale:.9,opacity:0},{scale:1,opacity:1,duration:0.45,ease:'back.out(1.4)'},5.4);",
            "tl.fromTo('.mt-2',{scale:.9,opacity:0},{scale:1,opacity:1,duration:0.45,ease:'back.out(1.4)'},6.3);",
            "tl.fromTo('.mt-3',{scale:.9,opacity:0},{scale:1,opacity:1,duration:0.45,ease:'back.out(1.4)'},7.2);",
            "tl.fromTo('.mt-4',{scale:.9,opacity:0},{scale:1,opacity:1,duration:0.45,ease:'back.out(1.4)'},8.1);",
            "tl.fromTo('.sync-core',{scale:.75,opacity:0},{scale:1,opacity:1,duration:0.65,ease:'back.out(1.4)'},9.4);",
            f"tl.to('.orb-ring',{{rotation:160,transformOrigin:'center',duration:{dur - 1.0:.3f},ease:'none'}},0.5);",
            f"tl.to('.flow-p,.flow-m,.flow-out',{{strokeDashoffset:-220,duration:{dur - 1.0:.3f},ease:'none'}},0.5);",
            "tl.fromTo('.rec-box',{x:36,opacity:0},{x:0,opacity:1,duration:0.7,ease:'power3.out'},10.2);",
            "tl.fromTo('.method-note',{y:14,opacity:0},{y:0,opacity:1,duration:0.55,ease:'power2.out'},13.2);",
        ])
    elif sid == "serie":
        serie_svg, px_pct, py_pct, hpx_pct, _ = build_daily_svg(d["daily"])
        circ = 2 * 3.14159 * 28
        dash_98 = circ * 0.9802
        donut = (
            '<svg viewBox="0 0 72 72" width="72" height="72">'
            '<circle cx="36" cy="36" r="28" fill="none" stroke="rgba(244,243,237,.12)" stroke-width="7"/>'
            f'<circle class="cov-arc" cx="36" cy="36" r="28" fill="none" stroke="#7ec896" stroke-width="7" stroke-linecap="round" '
            f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 36 36)"/>'
            '</svg>'
        )
        body = (
            '<div class="serie-top">'
            f'<div><div class="kicker">{kicker}</div><div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div></div>'
            '<div class="kpi-strip">'
            '<div class="glass-amber kpi-card kpi-obs"><div><div class="kpi-num">49.896</div><div class="kpi-meta"><span>observações horárias</span></div></div></div>'
            f'<div class="glass-sage kpi-card kpi-cov">{donut}<div><div class="kpi-num" style="color:#9fd8b1">98,02%</div><div class="kpi-meta"><span>cobertura da grade</span></div></div></div>'
            '</div></div>'
            '<div class="glass chart-panel">'
            '<div class="chart-head"><span class="pill-badge amber">PM2.5 (µg/m³) · MÉDIAS DIÁRIAS UTC</span>'
            '<span class="pill-badge">Série interrompida nas lacunas (sem preenchimento)</span></div>'
            f'<div class="chart-stage">{serie_svg}<div class="scanline"></div>'
            f'<div class="pin-callout peak-call" style="left:{min(70, px_pct + 2):.1f}%;top:16%"><strong>Máx. diário: 156,45 µg/m³</strong><span>18 jul 2023 · média diária</span></div>'
            f'<div class="pin-callout hpeak-call" style="left:{max(4, hpx_pct - 26):.1f}%;top:14%;background:rgba(16,32,37,.95);border-color:rgba(92,184,199,.6)"><strong style="color:#a6e3ee">Pico horário: 568,32 µg/m³</strong><span>29 jul 2022 · médias suavizam picos</span></div>'
            '</div></div>'
        )
        base_js.extend([
            "tl.fromTo('.kpi-obs',{y:18,opacity:0},{y:0,opacity:1,duration:0.55},1.2);",
            "tl.fromTo('.kpi-cov',{y:18,opacity:0},{y:0,opacity:1,duration:0.55},4.8);",
            f"tl.to('.cov-arc',{{strokeDashoffset:{circ - dash_98:.2f},duration:1.4,ease:'power2.out'}},5.2);",
            "tl.fromTo('.serie-clip',{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0% 0 0)',duration:10.5,ease:'power1.inOut'},0.9);",
            "tl.fromTo('.scanline',{x:0,opacity:0.95},{x:1580,opacity:0,duration:10.5,ease:'power1.inOut'},0.9);",
            "tl.fromTo('.peak-dot,.peak-ring,.peak-call',{scale:.85,opacity:0},{scale:1,opacity:1,duration:0.6,ease:'back.out(1.4)'},7.4);",
            "tl.fromTo('.hpeak-line,.hpeak-dot,.hpeak-call',{y:12,opacity:0},{y:0,opacity:1,duration:0.6,ease:'power2.out'},12.6);",
        ])
    elif sid == "lacunas":
        strip_svg, zoom_svg = build_lacunas_svgs(d["lacunas"], d["daily"])
        mini_zero = (
            '<svg viewBox="0 0 420 96" width="100%" height="96">'
            '<text x="210" y="26" text-anchor="middle" fill="#ffb8aa" font-size="16" font-weight="700" font-family="JetBrains Mono,monospace">Falso zero artificial!</text>'
            '<path d="M 16,42 L 80,36 L 136,46 L 154,84 L 266,84 L 284,42 L 350,34 L 404,44" fill="none" stroke="#e87a64" stroke-width="3.5" stroke-linejoin="round"/>'
            '</svg>'
        )
        mini_gap = (
            '<svg viewBox="0 0 420 96" width="100%" height="96">'
            '<rect x="150" y="10" width="120" height="76" rx="8" fill="rgba(126,200,150,.10)" stroke="rgba(126,200,150,.45)" stroke-dasharray="5 4"/>'
            '<path d="M 16,40 L 80,32 L 136,44" fill="none" stroke="#7ec896" stroke-width="3.5" stroke-linecap="round"/>'
            '<path d="M 284,38 L 350,30 L 404,42" fill="none" stroke="#7ec896" stroke-width="3.5" stroke-linecap="round"/>'
            '<text x="210" y="54" text-anchor="middle" fill="#aee3be" font-size="16" font-weight="700" font-family="JetBrains Mono,monospace">Lacuna (NaN)</text>'
            '</svg>'
        )
        body = (
            '<div class="lac-head">'
            f'<div><div class="kicker">{kicker}</div><div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div></div>'
            '<div class="lac-pills">'
            '<div class="glass-amber lac-pill lp-1"><strong>1.008 h</strong><span>ausentes no total</span></div>'
            '<div class="glass lac-pill lp-2"><strong style="color:#f4f3ed">30</strong><span>episódios &gt; 1 h</span></div>'
            '<div class="glass lac-pill lp-3"><strong style="color:#ffb8aa">120 h</strong><span>maior lacuna</span></div>'
            '</div></div>'
            '<div class="lac-grid">'
            '<div class="lac-left">'
            f'<div class="glass strip-card"><div class="kicker" style="font-size:16px;margin-bottom:8px;color:#b8c7bd">LINHA COMPLETA 2020–2026 · 30 EPISÓDIOS REAIS</div>{strip_svg}</div>'
            f'<div class="glass zoom-card"><div style="display:flex;justify-content:space-between;align-items:center"><span class="kicker" style="font-size:16px;color:#ffd5ab">ZOOM NO MAIOR EPISÓDIO · MÉDIAS DIÁRIAS REAIS</span><span class="pill-badge warn">120 h consecutivas</span></div>{zoom_svg}</div>'
            '</div>'
            '<div class="lac-right">'
            f'<div class="glass cmp-card cmp-bad" style="border-color:rgba(232,122,100,.45)"><h3 style="color:#ffb8aa">✗ Transformar lacuna em zero</h3><p>Cria quedas irreais de poluição e distorce médias, treino e erro.</p>{mini_zero}</div>'
            f'<div class="glass-sage cmp-card cmp-ok"><h3 style="color:#aee3be">✓ Preservar ausência explícita</h3><p>Interrompe a curva e exclui janelas incompletas sem inventar valores.</p>{mini_gap}</div>'
            '</div></div>'
        )
        base_js.extend([
            "tl.fromTo('.lp-1',{y:16,opacity:0},{y:0,opacity:1,duration:0.45},0.8);",
            "tl.fromTo('.lp-2',{y:16,opacity:0},{y:0,opacity:1,duration:0.45},2.6);",
            "tl.fromTo('.lp-3',{y:16,opacity:0},{y:0,opacity:1,duration:0.45},4.8);",
            "tl.fromTo('.gap-notch',{opacity:0},{opacity:.92,stagger:.04,duration:0.35},2.4);",
            "tl.fromTo('.zoom-card',{y:24,opacity:0},{y:0,opacity:1,duration:0.65},5.4);",
            "tl.fromTo('.cmp-bad',{x:28,opacity:0},{x:0,opacity:1,duration:0.55},8.2);",
            "tl.fromTo('.cmp-ok',{x:28,opacity:0},{x:0,opacity:1,duration:0.55},10.2);",
        ])
    elif sid == "preparacao":
        pipes_svg = (
            '<svg viewBox="0 0 1640 36" width="100%" height="36" style="margin-bottom:-18px">'
            '<line x1="205" y1="18" x2="1435" y2="18" stroke="rgba(240,154,84,.25)" stroke-width="4"/>'
            '<line class="pipe-flow" x1="205" y1="18" x2="1435" y2="18" stroke="#f09a54" stroke-width="4" stroke-dasharray="16 12"/>'
            '<circle class="pipe-orb" cx="205" cy="18" r="9" fill="#ffd5ab"/>'
            '</svg>'
        )
        body = (
            f'<div style="margin-top:16px"><div class="kicker">{kicker}</div><div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div></div>'
            '<div class="glass pipe-frame">'
            '<div style="display:flex;justify-content:space-between;align-items:center">'
            '<span class="pill-badge amber">MESMA APLICAÇÃO · PIPELINE ÚNICO AUDITÁVEL</span>'
            '<span class="pill-badge">Diagrama de operações · não é gravação da tela</span></div>'
            f'{pipes_svg}'
            '<div class="pipe-nodes">'
            '<div class="glass pipe-node pn-1"><span class="pipe-num">01 · CONFERIR</span><h3>Horários e duplicações</h3><p>Valida UTC, unidades em µg/m³ e 146 linhas repetidas.</p></div>'
            '<div class="glass pipe-node pn-2"><span class="pipe-num">02 · ALINHAR</span><h3>Grade horária UTC</h3><p>Integra PM2.5 e OpenWeather em 50.904 horas contínuas.</p></div>'
            '<div class="glass pipe-node pn-3"><span class="pipe-num">03 · ORGANIZAR</span><h3>Conjuntos supervisionados</h3><p>Constrói 39 atributos e alvos para 1 h, 3 h e 6 h.</p></div>'
            '<div class="glass-sage pipe-node pn-4"><span class="pipe-num" style="color:#aee3be">04 · PRESERVAR</span><h3>Concentrações intactas</h3><p>Assinatura SHA-256 sem imputação artificial.</p></div>'
            '</div>'
            '<div class="retention-row">'
            '<div class="ret-card rc-1"><div class="ret-top"><strong>Horizonte +1 h</strong><span>49.124 amostras · 96,50%</span></div><div class="ret-bar-bg"><div class="ret-bar-fill rb-1" style="width:96.5%"></div></div></div>'
            '<div class="ret-card rc-2"><div class="ret-top"><strong>Horizonte +3 h</strong><span>49.068 amostras · 96,39%</span></div><div class="ret-bar-bg"><div class="ret-bar-fill rb-2" style="width:96.4%"></div></div></div>'
            '<div class="ret-card rc-3"><div class="ret-top"><strong>Horizonte +6 h</strong><span>48.984 amostras · 96,23%</span></div><div class="ret-bar-bg"><div class="ret-bar-fill rb-3" style="width:96.2%"></div></div></div>'
            '</div></div>'
        )
        base_js.extend([
            "tl.fromTo('.pn-1',{y:22,opacity:0},{y:0,opacity:1,duration:0.55},0.9);",
            "tl.fromTo('.pn-2',{y:22,opacity:0},{y:0,opacity:1,duration:0.55},3.8);",
            "tl.fromTo('.pn-3',{y:22,opacity:0},{y:0,opacity:1,duration:0.55},6.2);",
            "tl.fromTo('.pn-4',{y:22,opacity:0,scale:.96},{y:0,opacity:1,scale:1,duration:0.65,ease:'back.out(1.3)'},8.8);",
            "tl.to('.pipe-flow',{strokeDashoffset:-240,duration:18.0,ease:'none'},0.8);",
            "tl.fromTo('.pipe-orb',{attr:{cx:205}},{attr:{cx:1435},duration:9.5,ease:'power1.inOut'},0.9);",
            "tl.fromTo('.ret-card',{y:16,opacity:0},{y:0,opacity:1,stagger:.25,duration:0.5},11.4);",
            "tl.fromTo('.ret-bar-fill',{scaleX:0},{scaleX:1,stagger:.25,duration:0.9,ease:'power2.out'},11.6);",
        ])
    elif sid == "horizontes":
        hor_svg = build_horizontes_svg(d["hourly"])
        body = (
            '<div class="hor-head">'
            f'<div><div class="kicker">{kicker}</div><div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div></div>'
            '<div class="pill-badge amber hon-badge">Dados históricos observados — não são previsões</div>'
            '</div>'
            '<div class="glass hor-panel">'
            f'<div class="chart-stage">{hor_svg}</div>'
            '<div class="hor-cards">'
            '<div class="glass-amber hor-val-card hc-1"><div><b>+1 H · 13:00 UTC</b><div style="font-size:16px;color:#d6c9ba">Alvo observado</div></div><strong>10,49 µg/m³</strong></div>'
            '<div class="glass-amber hor-val-card hc-3"><div><b>+3 H · 15:00 UTC</b><div style="font-size:16px;color:#d6c9ba">Alvo observado</div></div><strong>8,75 µg/m³</strong></div>'
            '<div class="glass-amber hor-val-card hc-6"><div><b>+6 H · 18:00 UTC</b><div style="font-size:16px;color:#d6c9ba">Alvo observado</div></div><strong>9,67 µg/m³</strong></div>'
            '</div>'
            '<div class="pill-badge teal hyp-badge" style="margin-top:14px;align-self:flex-start">Disponibilidade com 1 h de atraso: hipótese retrospectiva, não latência comprovada</div>'
            '</div>'
        )
        base_js.extend([
            "tl.fromTo('.past-zone,.past-curve',{opacity:0},{opacity:1,duration:0.7},0.7);",
            "tl.fromTo('.cut-line,.cut-pill',{scaleY:0,opacity:0},{scaleY:1,opacity:1,transformOrigin:'center top',duration:0.6},2.0);",
            "tl.fromTo('.fut-zone,.fut-curve',{opacity:0},{opacity:1,duration:0.8},4.8);",
            "tl.fromTo('.target-t1,.hc-1',{y:14,opacity:0},{y:0,opacity:1,duration:0.5},5.8);",
            "tl.fromTo('.target-t3,.hc-3',{y:14,opacity:0},{y:0,opacity:1,duration:0.5},6.8);",
            "tl.fromTo('.target-t6,.hc-6',{y:14,opacity:0},{y:0,opacity:1,duration:0.5},7.8);",
            "tl.fromTo('.hon-badge',{scale:.92,opacity:0},{scale:1,opacity:1,duration:0.5},10.8);",
            "tl.fromTo('.delay-bracket,.hyp-badge',{y:12,opacity:0},{y:0,opacity:1,duration:0.6},15.8);",
        ])
    elif sid == "avaliacao":
        svg_pers = '<svg viewBox="0 0 380 86" width="100%" height="86"><polyline points="20,58 95,58 95,30 190,30 190,30 355,30" fill="none" stroke="#f09a54" stroke-width="3.5"/><line x1="190" y1="8" x2="190" y2="78" stroke="#f4f3ed" stroke-dasharray="5 4"/><text x="198" y="22" fill="#ffd5ab" font-size="16" font-family="JetBrains Mono,monospace">PM2.5(t−1h) → t+h</text></svg>'
        svg_rf = '<svg viewBox="0 0 380 86" width="100%" height="86"><circle cx="90" cy="22" r="8" fill="#7ec896"/><circle cx="60" cy="64" r="6" fill="#aee3be"/><circle cx="120" cy="64" r="6" fill="#aee3be"/><line x1="90" y1="22" x2="60" y2="64" stroke="#7ec896" stroke-width="2.5"/><line x1="90" y1="22" x2="120" y2="64" stroke="#7ec896" stroke-width="2.5"/><circle cx="200" cy="22" r="8" fill="#7ec896"/><circle cx="170" cy="64" r="6" fill="#aee3be"/><circle cx="230" cy="64" r="6" fill="#aee3be"/><line x1="200" y1="22" x2="170" y2="64" stroke="#7ec896" stroke-width="2.5"/><line x1="200" y1="22" x2="230" y2="64" stroke="#7ec896" stroke-width="2.5"/><text x="275" y="48" fill="#aee3be" font-size="16" font-family="JetBrains Mono,monospace">Média árvores</text></svg>'
        svg_lstm = '<svg viewBox="0 0 380 86" width="100%" height="86"><rect x="26" y="22" width="76" height="42" rx="10" fill="rgba(92,184,199,.18)" stroke="#5cb8c7" stroke-width="2"/><rect x="148" y="22" width="76" height="42" rx="10" fill="rgba(92,184,199,.18)" stroke="#5cb8c7" stroke-width="2"/><rect x="270" y="22" width="76" height="42" rx="10" fill="rgba(92,184,199,.18)" stroke="#5cb8c7" stroke-width="2"/><line x1="102" y1="43" x2="148" y2="43" stroke="#a6e3ee" stroke-width="2.5"/><line x1="224" y1="43" x2="270" y2="43" stroke="#a6e3ee" stroke-width="2.5"/><text x="64" y="49" text-anchor="middle" fill="#a6e3ee" font-size="16" font-family="JetBrains Mono,monospace">hₜ₋₂</text><text x="186" y="49" text-anchor="middle" fill="#a6e3ee" font-size="16" font-family="JetBrains Mono,monospace">hₜ₋₁</text><text x="308" y="49" text-anchor="middle" fill="#a6e3ee" font-size="16" font-family="JetBrains Mono,monospace">hₜ</text></svg>'
        body = (
            f'<div style="margin-top:16px"><div class="kicker">{kicker}</div><div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div></div>'
            '<div class="mod-grid">'
            f'<div class="glass-amber mod-card mc-1"><span class="pill-badge amber" style="align-self:flex-start">REFERÊNCIA</span><h3>Persistência</h3><p>Baseline que repete o último valor disponível para cada horizonte.</p>{svg_pers}</div>'
            f'<div class="glass-sage mod-card mc-2"><span class="pill-badge sage" style="align-self:flex-start">PLANEJADO</span><h3>Random Forest</h3><p>Conjunto de árvores de decisão sobre os 39 atributos temporais.</p>{svg_rf}</div>'
            f'<div class="glass-teal mod-card mc-3"><span class="pill-badge teal" style="align-self:flex-start">PLANEJADO</span><h3>LSTM (24 h)</h3><p>Rede recorrente sequencial sobre janela temporal de 24 horas.</p>{svg_lstm}</div>'
            '</div>'
            '<div class="glass split-panel">'
            '<div style="display:flex;justify-content:space-between;align-items:center">'
            '<span class="kicker" style="font-size:16px;color:#d7e3db">SEPARAÇÃO CRONOLÓGICA OBRIGATÓRIA · SEM EMBARALHAMENTO</span>'
            '<span class="pill-badge warn no-res">Ainda sem resultados preditivos neste vídeo</span></div>'
            '<div class="split-bar">'
            '<div class="split-seg seg-1" style="background:rgba(126,200,150,.22);border:1px solid rgba(126,200,150,.48);color:#d7f2df"><span>Treino · 2020–2023</span><span>~54%</span></div>'
            '<div class="split-seg seg-2" style="background:rgba(92,184,199,.22);border:1px solid rgba(92,184,199,.48);color:#c8eff6"><span>Val · 2024</span><span>~17%</span></div>'
            '<div class="split-seg seg-3" style="background:rgba(240,154,84,.24);border:1px solid rgba(240,154,84,.54);color:#ffe0c2"><span>Teste · 2025–2026</span><span>~29%</span></div>'
            '</div>'
            '<div style="display:flex;gap:14px;align-items:center">'
            '<span class="pill-badge">Métricas por horizonte: MAE · RMSE (µg/m³) · R² complementar</span>'
            '<span class="pill-badge">Mesmo período de teste para os 3 modelos</span></div>'
            '</div>'
        )
        base_js.extend([
            "tl.fromTo('.mc-1',{y:24,opacity:0},{y:0,opacity:1,duration:0.6},1.1);",
            "tl.fromTo('.mc-2',{y:24,opacity:0},{y:0,opacity:1,duration:0.6},3.2);",
            "tl.fromTo('.mc-3',{y:24,opacity:0},{y:0,opacity:1,duration:0.6},4.2);",
            "tl.fromTo('.split-panel',{y:24,opacity:0},{y:0,opacity:1,duration:0.6},6.5);",
            "tl.fromTo('.split-seg',{clipPath:'inset(0 100% 0 0)',opacity:0.4},{clipPath:'inset(0 0% 0 0)',opacity:1,stagger:.35,duration:0.75,ease:'power2.out'},7.2);",
            "tl.fromTo('.no-res',{scale:.9,opacity:0},{scale:1,opacity:1,duration:0.55},13.2);",
        ])
    else:  # conclusao
        extra_bg = '<div class="photo-bg"><img class="hero-photo" src="assets/baia-de-luanda.webp" alt=""></div><div class="photo-scrim"></div>'
        credit_foot = "Foto: Baía de Luanda · Délcio Geovany Borges · CC BY 4.0 · recorte"
        body = (
            '<div class="hero-grid">'
            '<div>'
            '<div class="pill-badge sage">SÍNTESE DO ESTUDO · PORTAL ABERTO</div>'
            '<div class="title-wrap"><h1 class="h1-hero title-inner">Dados preparados.<br><em>Pesquisa em evolução.</em></h1></div>'
            '<p class="hero-sub">Base verificável, lacunas explícitas e separação temporal documentada para investigar o PM2.5 em Luanda.</p>'
            '<div class="horizons-row" style="margin-top:26px">'
            '<div class="h-card c-h1"><strong>+1 h</strong><span>Horizonte</span></div>'
            '<div class="h-card c-h2"><strong>+3 h</strong><span>Horizonte</span></div>'
            '<div class="h-card c-h3"><strong>+6 h</strong><span>Horizonte</span></div>'
            '</div>'
            '</div>'
            '<div class="bento-4">'
            '<div class="glass portal-tile pt-1"><span>01 · DADOS</span><h3>Série histórica</h3><p>Explore 49.896 horas e picos diários em Luanda.</p></div>'
            '<div class="glass portal-tile pt-2"><span>02 · QUALIDADE</span><h3>Lacunas explícitas</h3><p>30 episódios documentados sem zero artificial.</p></div>'
            '<div class="glass portal-tile pt-3"><span>03 · MÉTODO</span><h3>Protocolo de 6 etapas</h3><p>Da ingestão à validação cronológica sem vazamento.</p></div>'
            '<div class="glass-amber portal-tile pt-4"><span>04 · ACERVO</span><h3>Materiais</h3><p>Roteiros, código, auditoria e aplicação local.</p></div>'
            '</div>'
            '</div>'
        )
        base_js.extend([
            f"tl.fromTo('.hero-photo',{{scale:1.12}},{{scale:1.03,duration:{dur:.3f},ease:'none'}},0);",
            "tl.fromTo('.hero-sub',{y:16,opacity:0},{y:0,opacity:1,duration:0.6},0.45);",
            "tl.fromTo('.pt-1',{y:22,opacity:0},{y:0,opacity:1,duration:0.5},4.6);",
            "tl.fromTo('.pt-2',{y:22,opacity:0},{y:0,opacity:1,duration:0.5},5.6);",
            "tl.fromTo('.pt-3',{y:22,opacity:0},{y:0,opacity:1,duration:0.5},6.6);",
            "tl.fromTo('.pt-4',{y:22,opacity:0},{y:0,opacity:1,duration:0.5},7.6);",
            "tl.fromTo('.c-h1,.c-h2,.c-h3',{scale:.92,opacity:0},{scale:1,opacity:1,stagger:.25,duration:0.5},9.0);",
        ])

    base_js.append(f"tl.to('.canvas',{{opacity:0.9,y:-4,duration:0.35,ease:'power1.in'}},{exit_t:.3f});")
    base_js.append(f"window.__timelines=window.__timelines||{{}};window.__timelines['{sid}']=tl;")

    html_out = (
        f'<div class="dot-grid"></div>'
        f'<div class="orb orb-amber"></div><div class="orb orb-sage"></div><div class="orb orb-teal"></div>'
        f'{extra_bg}'
        f'<div class="bokeh-layer">{bokeh_html()}</div>'
        f'<div class="canvas">{chrome_head(idx)}{body}</div>'
        f'<footer class="foot"><span>{html.escape(credit_foot)}</span><span>{idx + 1:02d} / {len(SCENES):02d}</span></footer>'
    )
    return html_out, "".join(base_js)


def main() -> None:
    A.mkdir(parents=True, exist_ok=True)
    C.mkdir(parents=True, exist_ok=True)
    d = load_real_data()

    css = BASE_CSS + EXTRA_CSS
    hosts = []
    for idx, sc in enumerate(SCENES):
        sid = sc["id"]
        wav = A / f"{sid}.wav"
        assert wav.exists() and wav.stat().st_size > 1000, f"WAV em falta: {wav}"
        body_html, script = scene_markup_and_script(idx, sc, d)
        comp = (
            f"<template><style>{css}</style>"
            f'<div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">'
            f'<div id="{sid}-clip" class="clip" data-start="0" data-duration="{sc["duration"]}">'
            f'{body_html}<div class="time-progress"></div></div></div>'
            f"<script>{script}</script></template>"
        )
        (C / f"{sid}.html").write_text(comp, encoding="utf-8")

        hosts.append(
            f'<div id="{sid}" class="clip" data-composition-id="{sid}" '
            f'data-composition-src="compositions/{sid}.html" '
            f'data-start="{sc["start"]}" data-duration="{sc["duration"]}" '
            f'data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>'
            f'<audio id="voice-{sid}" class="clip" src="assets/{sid}.wav" '
            f'data-start="{sc["start"]}" data-duration="{sc["audio_duration"]:.3f}" '
            f'data-track-index="2" data-volume="1"></audio>'
        )

    doc = (
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<script src="assets/gsap.min.js"></script></head>'
        '<body style="margin:0;background:#0b110d">'
        f'<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL_DUR}" '
        f'data-width="1920" data-height="1080">{"".join(hosts)}</div>'
        "<script>window.__timelines=window.__timelines||{};window.__timelines.main=gsap.timeline({paused:true});</script>"
        "</body></html>"
    )
    (P / "index.html").write_text(doc, encoding="utf-8")

    storyboard = {
        "locale": "pt-BR",
        "timing": "actual-wave",
        "scenes": [
            {
                "id": sc["id"],
                "title": sc["title"].replace("<em>", "").replace("</em>", ""),
                "narration": sc["narration"],
                "start": sc["start"],
                "duration": sc["duration"],
                "audio": True,
            }
            for sc in SCENES
        ],
    }
    (P / "storyboard.json").write_text(json.dumps(storyboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Estudo Hyperframes gerado: {len(SCENES)} cenas · {TOTAL_DUR:.3f}s")


if __name__ == "__main__":
    main()
