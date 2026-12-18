"""Gera o projecto Hyperframes 0.9.100 da aplicação PM2.5 Luanda (Etapas 1 a 6).

Sem WAVs Azure: gera prévia validável com durações estimadas.
Com os 9 WAVs Azure (`app-01-abertura.wav` .. `app-09-avaliacao.wav` em `video-hyperframes/assets/`):
calcula as durações reais, gera/reutiliza legendas sincronizadas, capítulos e transcrição.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import textwrap
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "video-hyperframes"
A = P / "assets"
C = P / "compositions"

STAGE_LABELS = [
    (1, "Fontes"),
    (2, "Preparação"),
    (3, "Multivariada"),
    (4, "Persistência"),
    (5, "Previsão"),
    (6, "Avaliação"),
]

PARTICLE_COORDS = [
    (8, 22, 12, ""),
    (17, 68, 16, "sage"),
    (26, 36, 10, ""),
    (35, 76, 14, "sage"),
    (44, 18, 17, ""),
    (53, 64, 11, "sage"),
    (62, 24, 18, ""),
    (71, 72, 13, "sage"),
    (80, 30, 10, ""),
    (88, 60, 15, "sage"),
    (93, 42, 11, ""),
    (13, 82, 10, ""),
]

SCENES = [
    {
        "id": "app-01-abertura",
        "stage": 0,
        "kicker": "APLICAÇÃO DE INVESTIGAÇÃO · UNIPAMPA · LIAA",
        "title": "<em>PM2.5 Luanda</em> em seis etapas",
        "badge": "Captura real da aplicação local",
        "shot": "02-preparacao.png",
        "url": "127.0.0.1:5173/#preparacao",
        "narration": (
            "Este vídeo apresenta o funcionamento da aplicação PM dois ponto cinco Luanda, "
            "desenvolvida no Laboratório de Inteligência Artificial Aplicada da Unipampa. "
            "Em seis etapas encadeadas, o sistema organiza dados históricos para estudar previsões "
            "com uma, três e seis horas de antecedência."
        ),
        "caption": (
            "Este vídeo apresenta o funcionamento da aplicação PM2.5 Luanda, desenvolvida no LIAA · UNIPAMPA. "
            "Em seis etapas encadeadas, o sistema organiza dados históricos para estudar previsões com 1, 3 e 6 horas de antecedência."
        ),
    },
    {
        "id": "app-02-fontes",
        "stage": 1,
        "kicker": "ETAPA 01 / 06 · PROVENIÊNCIA",
        "title": "Fontes e <em>proveniência</em>",
        "badge": "Captura real da aplicação local",
        "shot": "01-fontes.png",
        "url": "127.0.0.1:5173/#fontes",
        "narration": (
            "Tudo começa na etapa Fontes. O pesquisador pode carregar arquivos JSON ou CSV de até vinte megabytes, "
            "consultar registros por identificador ou abrir o conjunto de referência sem fazer upload."
        ),
        "caption": (
            "Tudo começa na etapa Fontes. O pesquisador pode carregar arquivos JSON ou CSV até 20 MiB, "
            "consultar registros por identificador ou abrir o conjunto de referência sem fazer upload."
        ),
    },
    {
        "id": "app-03-preparacao",
        "stage": 2,
        "kicker": "ETAPA 02 / 06 · RASTREABILIDADE",
        "title": "Preparar e <em>preservar</em>",
        "badge": "Captura real da aplicação local",
        "shot": "02-preparacao.png",
        "url": "127.0.0.1:5173/#preparacao",
        "narration": (
            "Na etapa Preparação, a aplicação executa um diagnóstico em oito passos rastreáveis e doze verificações "
            "com assinatura SHA duzentos e cinquenta e seis. Os valores observados são preservados sem alterar a série original."
        ),
        "caption": (
            "Na etapa Preparação, a aplicação executa um diagnóstico em 8 passos rastreáveis e 12 verificações "
            "com assinatura SHA-256. Os valores observados são preservados sem alterar a série original."
        ),
    },
    {
        "id": "app-04-qualidade",
        "stage": 2,
        "kicker": "ETAPA 02 / 06 · QUALIDADE DA SÉRIE",
        "title": "Qualidade e <em>lacunas</em>",
        "badge": "Captura real da aplicação local",
        "shot": "02b-preparacao-graficos.png",
        "url": "127.0.0.1:5173/#preparacao",
        "narration": (
            "A grade horária em UTC reúne cinquenta mil novecentas e quatro horas, com noventa e oito vírgula zero dois por cento de cobertura. "
            "As mil e oito horas ausentes ficam marcadas como lacunas, nunca transformadas em zero."
        ),
        "caption": (
            "A grade horária em UTC reúne 50.904 horas, com 98,02% de cobertura. "
            "As 1.008 horas ausentes ficam marcadas como lacunas, nunca transformadas em zero."
        ),
    },
    {
        "id": "app-05-multivariada-validar",
        "stage": 3,
        "kicker": "ETAPA 03 / 06 · METEOROLOGIA",
        "title": "Meteorologia e <em>validação</em>",
        "badge": "Captura real da aplicação local",
        "shot": "03-multivariada-validar.png",
        "url": "127.0.0.1:5173/#multivariada/3",
        "narration": (
            "Na série multivariada, o usuário importa e valida a meteorologia. O formulário em quatro abas confere datas, "
            "unidades, pressão ao nível do mar, duplicados e a hipótese retrospectiva de uma hora de atraso."
        ),
        "caption": (
            "Na série multivariada, o usuário importa e valida a meteorologia. O formulário em quatro abas confere datas, "
            "unidades, pressão ao nível do mar, duplicados e a hipótese retrospectiva de 1 h de atraso."
        ),
    },
    {
        "id": "app-06-multivariada-resultados",
        "stage": 3,
        "kicker": "ETAPA 03 / 06 · CONJUNTOS SUPERVISIONADOS",
        "title": "Atributos e <em>horizontes</em>",
        "badge": "Captura real da aplicação local",
        "shot": "03b-multivariada-resultados.png",
        "url": "127.0.0.1:5173/#multivariada/7",
        "narration": (
            "Após integrar as fontes em UTC, a aplicação gera trinta e nove atributos e três conjuntos supervisionados "
            "para uma, três e seis horas. Cada amostra usa apenas o passado, excluindo origens com lacunas."
        ),
        "caption": (
            "Após integrar as fontes em UTC, a aplicação gera 39 atributos e três conjuntos supervisionados "
            "para 1, 3 e 6 horas. Cada amostra usa apenas o passado, excluindo origens com lacunas."
        ),
    },
    {
        "id": "app-07-persistencia",
        "stage": 4,
        "kicker": "ETAPA 04 / 06 · REFERÊNCIA",
        "title": "Baseline de <em>persistência</em>",
        "badge": "Captura real da aplicação local",
        "shot": "04-persistencia.png",
        "url": "127.0.0.1:5173/#persistencia",
        "narration": (
            "Na etapa Persistência, define-se o protocolo temporal em treino, validação e teste, repetindo o último valor disponível como referência. "
            "No teste do conjunto de referência, o erro absoluto médio foi de dois vírgula zero três, três vírgula quarenta e cinco "
            "e quatro vírgula quarenta e oito microgramas por metro cúbico."
        ),
        "caption": (
            "Na etapa Persistência, define-se o protocolo temporal em treino, validação e teste, repetindo o último valor disponível como referência. "
            "No teste do conjunto de referência, o erro absoluto médio foi de 2,03, 3,45 e 4,48 µg/m³."
        ),
    },
    {
        "id": "app-08-previsao",
        "stage": 5,
        "kicker": "ETAPA 05 / 06 · MODELAÇÃO",
        "title": "Previsão <em>experimental</em>",
        "badge": "Pronta para treino · sem execução guardada",
        "shot": "05-previsao.png",
        "url": "127.0.0.1:5173/#previsao",
        "narration": (
            "A quinta etapa prepara o treino acompanhado de Random Forest e L S T M, nos protocolos residual ou direto. "
            "A seleção é congelada na validação antes de revelar o teste. "
            "No ambiente analisado, a etapa está pronta para iniciar o treino, ainda sem resultados salvos."
        ),
        "caption": (
            "A quinta etapa prepara o treino acompanhado de Random Forest e LSTM, nos protocolos residual ou direto. "
            "A seleção é congelada na validação antes de revelar o teste. "
            "No ambiente analisado, a etapa está pronta para iniciar o treino, ainda sem resultados salvos."
        ),
    },
    {
        "id": "app-09-avaliacao",
        "stage": 6,
        "kicker": "ETAPA 06 / 06 · SÍNTESE FINAL",
        "title": "Avaliação <em>consolidada</em>",
        "badge": "Esquema ilustrativo · desbloqueada após a modelação",
        "shot": None,
        "url": "127.0.0.1:5173/#avaliacao",
        "narration": (
            "Ao concluir o treino, a Avaliação consolidada é desbloqueada. "
            "Essa etapa compara os três modelos nos três horizontes, mede o desvio entre partições, "
            "separa o erro em picos extremos e exporta o relatório em PDF."
        ),
        "caption": (
            "Ao concluir o treino, a Avaliação consolidada é desbloqueada. "
            "Essa etapa compara os três modelos nos três horizontes, mede o desvio entre partições, "
            "separa o erro em picos extremos e exporta o relatório em PDF."
        ),
    },
]

CSS = """*{box-sizing:border-box}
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
.photo-bg{position:absolute;inset:0;overflow:hidden;opacity:.22}
.photo-bg img{width:100%;height:100%;object-fit:cover;display:block}
.photo-scrim{position:absolute;inset:0;background:radial-gradient(circle at 30% 45%,rgba(11,17,13,.88) 0%,rgba(11,17,13,.96) 100%)}
.canvas{position:relative;width:1920px;height:1080px;padding:34px 76px 124px;display:flex;flex-direction:column;justify-content:flex-start}
.topbar{display:flex;align-items:center;justify-content:space-between;padding-bottom:16px;border-bottom:1px solid rgba(244,243,237,.10);position:relative;z-index:4}
.brand{display:flex;align-items:center;gap:14px;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:19px;letter-spacing:.12em;color:#f4f3ed;font-weight:700}
.brand-mark{width:34px;height:34px;border-radius:9px;background:rgba(240,154,84,.14);border:1px solid rgba(240,154,84,.36);display:flex;align-items:center;justify-content:center;color:#f09a54}
.brand small{color:#9eb3a6;font-weight:500;letter-spacing:.09em;font-size:16px}
.stepper{display:flex;gap:8px;align-items:center}
.step-pill{position:relative;overflow:hidden;display:inline-flex;align-items:center;gap:7px;padding:6px 13px;border-radius:999px;border:1px solid rgba(244,243,237,.12);background:rgba(18,27,21,.75);color:#90a498;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px}
.step-pill.is-done{border-color:rgba(126,200,150,.32);background:rgba(24,42,30,.72);color:#9fd8b1}
.step-pill.is-active{border-color:rgba(240,154,84,.65);background:rgba(52,33,19,.86);color:#fff2e3;font-weight:700}
.step-fill{position:absolute;left:0;top:0;bottom:0;width:100%;background:rgba(240,154,84,.22);transform-origin:left center;transform:scaleX(0);pointer-events:none}
.kicker{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:17px;letter-spacing:.12em;color:#f09a54;text-transform:uppercase}
.title-wrap{padding-bottom:4px}
h1{font-family:"EB Garamond",Georgia,serif;font-weight:500;font-size:62px;line-height:1.1;color:#f4f3ed;letter-spacing:-.015em;margin:8px 0 0}
h1 em{font-style:italic;color:#f09a54}
.glass{background:rgba(17,26,20,.85);border:1px solid rgba(244,243,237,.12);border-radius:20px;box-shadow:0 24px 60px rgba(0,0,0,.4)}
.glass-amber{background:rgba(34,24,16,.88);border:1px solid rgba(240,154,84,.42);border-radius:18px}
.glass-sage{background:rgba(16,31,22,.88);border:1px solid rgba(126,200,150,.38);border-radius:18px}
.glass-teal{background:rgba(15,28,31,.88);border:1px solid rgba(92,184,199,.38);border-radius:18px}
.pill-badge{display:inline-flex;align-items:center;gap:8px;padding:8px 15px;border-radius:999px;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;letter-spacing:.04em;border:1px solid rgba(244,243,237,.16);background:rgba(17,26,20,.84);color:#d7e3db}
.pill-badge.amber{border-color:rgba(240,154,84,.50);background:rgba(46,30,17,.88);color:#ffd5ab}
.pill-badge.sage{border-color:rgba(126,200,150,.48);background:rgba(18,38,25,.86);color:#aee3be}
.pill-badge.teal{border-color:rgba(92,184,199,.48);background:rgba(16,35,40,.86);color:#a6e3ee}
.pill-badge.warn{border-color:rgba(232,122,100,.54);background:rgba(48,22,18,.90);color:#ffb8aa}
.browser-frame{border-radius:18px;border:1px solid rgba(244,243,237,.18);background:#101612;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 28px 70px rgba(0,0,0,.52)}
.browser-bar{height:40px;padding:0 18px;background:#17201a;border-bottom:1px solid rgba(244,243,237,.10);display:flex;align-items:center;gap:14px;flex-shrink:0}
.dots{display:flex;gap:7px}.dots i{width:10px;height:10px;border-radius:50%;background:#3b4b41;display:block}
.url{font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;color:#b2c4b8}
.browser-viewport{position:relative;flex:1;min-height:0;overflow:hidden;background:#101612}
.shot-full{width:100%;height:auto;display:block}
.spotlight{position:absolute;border-radius:14px;border:2.5px solid #f09a54;background:rgba(240,154,84,.06);box-shadow:0 0 0 4px rgba(240,154,84,.18);pointer-events:none}
.split-left{display:grid;grid-template-columns:670px 1fr;gap:38px;align-items:stretch;margin-top:22px;flex:1;min-height:0}
.split-right{display:grid;grid-template-columns:1fr 670px;gap:38px;align-items:stretch;margin-top:22px;flex:1;min-height:0}
.split-wide-l{display:grid;grid-template-columns:760px 1fr;gap:34px;align-items:stretch;margin-top:22px;flex:1;min-height:0}
.info-col{display:flex;flex-direction:column;justify-content:center;gap:16px}
.step-cards{display:flex;flex-direction:column;gap:12px}
.s-card{padding:16px 20px;border-radius:14px;background:rgba(17,26,20,.88);border:1px solid rgba(244,243,237,.12)}
.s-card strong{display:block;font-size:21px;color:#f4f3ed}
.s-card span{display:block;font-size:18px;color:#b8c7bd;margin-top:4px;line-height:1.35}
.kpi-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.k-tile{padding:14px 16px;border-radius:14px;background:rgba(17,26,20,.88);border:1px solid rgba(244,243,237,.12)}
.k-tile span{display:block;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;color:#9eb3a6}
.k-tile strong{display:block;font-size:21px;color:#f4f3ed;margin-top:4px}
.hero-app{display:grid;grid-template-columns:720px 1fr;gap:40px;align-items:center;margin-top:20px;flex:1;perspective:1400px}
.showcase-wrap{position:relative;height:520px;display:flex;align-items:center;justify-content:center}
.showcase-back{position:absolute;right:12px;top:16px;width:720px;height:420px;opacity:.45;transform:rotateY(-8deg) translateZ(-60px)}
.showcase-front{position:relative;width:860px;height:485px;transform:rotateY(-8deg)}
.ribbon-6{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin-top:16px}
.r-node{padding:12px 14px;border-radius:14px;background:rgba(17,26,20,.86);border:1px solid rgba(244,243,237,.14);font-size:17px;color:#d6e2da;text-align:center}
.r-node b{display:block;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;color:#f09a54;margin-bottom:2px}
.bento-top{display:grid;grid-template-columns:1.1fr auto auto auto;gap:18px;align-items:center;margin-top:14px}
.qual-kpi{padding:14px 20px;display:flex;align-items:center;gap:14px;min-width:250px}
.qual-kpi strong{display:block;font-family:"EB Garamond",Georgia,serif;font-size:44px;line-height:1;color:#f09a54;font-weight:500}
.qual-kpi span{display:block;font-size:17px;color:#cbd8cf;margin-top:2px}
.panoramic-wrap{margin-top:16px;flex:1;display:flex;flex-direction:column;position:relative;min-height:0}
.mae-bars{display:flex;flex-direction:column;gap:12px;padding:18px 20px}
.mae-row{display:grid;grid-template-columns:86px 1fr 180px;gap:14px;align-items:center;font-size:18px}
.mae-tracks{display:flex;flex-direction:column;gap:6px}
.bar-bg{height:10px;border-radius:999px;background:rgba(244,243,237,.10);overflow:hidden}
.bar-val{height:100%;border-radius:999px;background:#f09a54;transform-origin:left center}
.bar-tst{height:100%;border-radius:999px;background:#7ec896;transform-origin:left center}
.ret-list{display:flex;flex-direction:column;gap:12px}
.ret-item{padding:14px 18px}
.ret-top{display:flex;justify-content:space-between;font-size:19px;margin-bottom:8px}
.eval-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;margin-top:20px;flex:1}
.eval-card{padding:24px 28px;display:flex;flex-direction:column;justify-content:space-between;gap:12px}
.eval-card h3{font-family:"EB Garamond",Georgia,serif;font-size:34px;font-weight:500;color:#f09a54;margin:0}
.eval-card p{font-size:20px;line-height:1.4;color:#cbd8cf;margin:0}
.foot{position:absolute;left:76px;right:76px;bottom:22px;display:flex;justify-content:space-between;align-items:center;font-family:"JetBrains Mono",ui-monospace,Menlo,monospace;font-size:16px;letter-spacing:.08em;color:#8ea396;z-index:4}
.time-progress{position:absolute;bottom:0;left:0;width:100%;height:5px;background:linear-gradient(90deg,#f09a54 0%,#7ec896 100%);transform-origin:left center;z-index:5}
"""


def stamp(seconds: float) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def voiced_span(path: Path, full: float) -> tuple[float, float]:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "silencedetect=noise=-42dB:d=0.22", "-f", "null", "-"],
        text=True, capture_output=True, check=True,
    )
    starts = re.findall(r"silence_start:\s*([\d.]+)", proc.stderr)
    ends = re.findall(r"silence_end:\s*([\d.]+)", proc.stderr)
    intervals = [(float(s), float(e)) for s, e in zip(starts, ends)]
    if not intervals:
        return 0.0, full
    first, last = intervals[0], intervals[-1]
    v_start = first[1] if first[0] <= 0.08 else 0.0
    v_end = last[0] if last[1] >= full - 0.08 else full
    return v_start, max(0.4, v_end - v_start)


def build_cues_from_wavs(records: list[dict]) -> dict:
    cues = []
    reports = []
    for rec in records:
        wav = A / f"{rec['id']}.wav"
        digest = hashlib.sha256(wav.read_bytes()).hexdigest()
        full = wav_duration(wav)
        v_start, v_dur = voiced_span(wav, full)
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", rec["caption"]) if s.strip()]
        total_words = sum(len(s.split()) for s in sentences)
        cursor = rec["start"] + v_start
        for sent in sentences:
            words = sent.split()
            sent_dur = v_dur * (len(words) / max(1, total_words))
            chunks = [words[i : i + 10] for i in range(0, len(words), 10)]
            used = 0
            for ch in chunks:
                a = cursor + sent_dur * used / len(words)
                used += len(ch)
                b = cursor + sent_dur * used / len(words)
                if cues and a < cues[-1]["end"]:
                    a = cues[-1]["end"]
                if b <= a:
                    b = a + 0.1
                cues.append({"start": round(a, 3), "end": round(b, 3), "text": textwrap.fill(" ".join(ch), 48)})
            cursor += sent_dur
        reports.append({"scene": rec["id"], "audio_sha256": digest})
    return {"method": "ffmpeg-silencedetect-proportional", "human_review": "pending", "scenes": reports, "cues": cues}


def bokeh_html() -> str:
    return "".join(
        f'<div class="pdot {cls}" style="left:{x}%;top:{y}%;width:{sz}px;height:{sz}px"></div>'
        for x, y, sz, cls in PARTICLE_COORDS
    )


def topbar_html(active_stage: int) -> str:
    pills = []
    for num, lbl in STAGE_LABELS:
        cls = "step-pill"
        fill = ""
        if active_stage > 0 and num < active_stage:
            cls += " is-done"
        elif active_stage > 0 and num == active_stage:
            cls += " is-active"
            fill = '<span class="step-fill"></span>'
        pills.append(f'<span class="{cls}">{fill}{num} {html.escape(lbl)}</span>')
    icon = (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round"><path d="M3 8h11a2.5 2.5 0 1 0-2.5-2.5"/>'
        '<path d="M3 12h15a2.5 2.5 0 1 1-2.5 2.5"/><path d="M3 16h7a2.5 2.5 0 1 1-2.5 2.5"/></svg>'
    )
    return (
        f'<header class="topbar">'
        f'<div class="brand"><span class="brand-mark">{icon}</span>PM2.5 / LUANDA<small>UNIPAMPA · PPGES · LIAA</small></div>'
        f'<div class="stepper">{"".join(pills)}</div>'
        f'</header>'
    )


def browser_box(url: str, shot: str, extra_cls: str = "", extra_inner: str = "", img_cls: str = "shot-full") -> str:
    url_span = f'<span class="url">{html.escape(url)}</span>' if url else ""
    return (
        f'<div class="browser-frame {extra_cls}">'
        f'<div class="browser-bar"><span class="dots"><i></i><i></i><i></i></span>'
        f'{url_span}</div>'
        f'<div class="browser-viewport"><img class="{img_cls}" src="assets/{html.escape(shot)}" alt="">{extra_inner}</div>'
        f'</div>'
    )


def build_scene_html_and_js(idx: int, sc: dict, dur: float, start: float, total_dur: float) -> tuple[str, str]:
    sid = sc["id"]
    p0 = start / total_dur
    p1 = (start + dur) / total_dur
    kicker = html.escape(sc["kicker"])
    title_html = sc["title"]
    exit_t = max(0.5, dur - 0.35)

    js = [
        f"const tl=gsap.timeline({{paused:true}});",
        f"tl.to('.orb-amber',{{x:-44,y:24,duration:{dur:.3f},ease:'sine.inOut'}},0);",
        f"tl.to('.orb-sage',{{x:38,y:-24,duration:{dur:.3f},ease:'sine.inOut'}},0);",
        f"tl.to('.pdot',{{y:-34,x:16,opacity:.75,stagger:.12,duration:{dur:.3f},ease:'none'}},0);",
        f"tl.fromTo('.time-progress',{{scaleX:{p0:.6f}}},{{scaleX:{p1:.6f},duration:{max(0.2, dur - 0.05):.3f},ease:'none'}},0);",
        "tl.fromTo('.title-inner',{y:40,opacity:0},{y:0,opacity:1,duration:0.65,ease:'power3.out'},0.08);",
    ]
    if sc["stage"] > 0:
        js.append(f"tl.fromTo('.step-fill',{{scaleX:0}},{{scaleX:1,duration:{max(0.2, dur - 0.1):.3f},ease:'none'}},0);")

    extra_bg = ""
    foot_left = "APLICAÇÃO PM2.5 LUANDA · CAPTURAS REAIS · VOZ AZURE PT-BR"

    if sid == "app-01-abertura":
        extra_bg = '<div class="photo-bg"><img src="assets/baia-de-luanda.webp" alt=""></div><div class="photo-scrim"></div>'
        foot_left = "Foto fundo: Baía de Luanda · Délcio Geovany Borges · CC BY 4.0 · recorte"
        front_box = browser_box(sc["url"], sc["shot"], "showcase-front", "", "shot-full shot-front")
        back_box = browser_box("", "04-persistencia.png", "showcase-back")
        body = (
            '<div class="hero-app">'
            '<div class="info-col">'
            f'<div class="kicker">{kicker}</div>'
            f'<div class="title-wrap"><h1 style="font-size:74px" class="title-inner">{title_html}</h1></div>'
            '<p class="ab-sub" style="font-size:23px;line-height:1.42;color:#cbd8cf;margin:4px 0">Fluxo científico completo: da leitura das fontes ao relatório consolidado para 1 h, 3 h e 6 h.</p>'
            '<div class="kpi-3">'
            '<div class="k-tile ab-h1"><span>HORIZONTE</span><strong style="color:#f09a54">+1 h · Curto</strong></div>'
            '<div class="k-tile ab-h3"><span>HORIZONTE</span><strong style="color:#f09a54">+3 h · Médio</strong></div>'
            '<div class="k-tile ab-h6"><span>HORIZONTE</span><strong style="color:#f09a54">+6 h · Longo</strong></div>'
            '</div>'
            '<div class="pill-badge sage ab-tag" style="align-self:flex-start">Dez 2020 — Set 2026 · 50.904 h em UTC</div>'
            '</div>'
            f'<div class="showcase-wrap">{back_box}{front_box}</div>'
            '</div>'
            '<div class="ribbon-6">'
            '<div class="r-node rn-1"><b>01</b>Fontes</div>'
            '<div class="r-node rn-2"><b>02</b>Preparação</div>'
            '<div class="r-node rn-3"><b>03</b>Multivariada</div>'
            '<div class="r-node rn-4"><b>04</b>Persistência</div>'
            '<div class="r-node rn-5"><b>05</b>Previsão</div>'
            '<div class="r-node rn-6"><b>06</b>Avaliação</div>'
            '</div>'
        )
        js.extend([
            "tl.fromTo('.ab-sub',{y:16,opacity:0},{y:0,opacity:1,duration:0.6},0.4);",
            "tl.fromTo('.showcase-front',{rotateY:-13,x:40,opacity:0},{rotateY:-5,x:0,opacity:1,duration:0.9,ease:'power3.out'},0.3);",
            "tl.fromTo('.showcase-back',{x:60,opacity:0},{x:0,opacity:.42,duration:0.9,ease:'power2.out'},0.6);",
            f"tl.fromTo('.shot-front',{{y:0}},{{y:-190,duration:{dur - 1.0:.3f},ease:'sine.inOut'}},0.8);",
            "tl.fromTo('.r-node',{y:18,opacity:0},{y:0,opacity:1,stagger:.45,duration:0.5},7.2);",
            "tl.fromTo('.ab-h1,.ab-h3,.ab-h6',{y:14,opacity:0},{y:0,opacity:1,stagger:.4,duration:0.45},11.4);",
            "tl.fromTo('.ab-tag',{opacity:0},{opacity:1,duration:0.5},13.4);",
        ])
    elif sid == "app-02-fontes":
        box = browser_box(sc["url"], sc["shot"], "", "", "shot-full shot-f")
        body = (
            '<div class="split-left">'
            '<div class="info-col">'
            f'<div class="kicker">{kicker}</div>'
            f'<div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div>'
            '<div class="step-cards">'
            '<div class="s-card fc-1"><strong>1. Upload local</strong><span>JSON ou CSV até 20 MiB com registro de unidade.</span></div>'
            '<div class="s-card fc-2"><strong>2. Consulta por UUID</strong><span>Recupera PM2.5, meteorologia e validações salvas.</span></div>'
            '<div class="glass-sage s-card fc-3"><strong style="color:#aee3be">3. Conjunto de referência</strong><span>Abertura imediata dos dados históricos sem upload.</span></div>'
            '</div>'
            f'<div class="pill-badge sage" style="align-self:flex-start">{html.escape(sc["badge"])}</div>'
            '</div>'
            f'{box}</div>'
        )
        js.extend([
            "tl.fromTo('.fc-1',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},2.2);",
            "tl.fromTo('.fc-2',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},5.6);",
            "tl.fromTo('.fc-3',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},8.2);",
            "tl.fromTo('.browser-frame',{x:30,opacity:0},{x:0,opacity:1,duration:0.7},0.4);",
            "tl.fromTo('.shot-f',{y:0},{y:-18,duration:7.5,ease:'power1.inOut'},2.0);",
        ])
    elif sid == "app-03-preparacao":
        box = browser_box(sc["url"], sc["shot"], "", "", "shot-full shot-p")
        body = (
            '<div class="split-right">'
            f'{box}'
            '<div class="info-col">'
            f'<div class="kicker">{kicker}</div>'
            f'<div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div>'
            '<div class="glass s-card pc-1"><strong>Diagnóstico auditável em 8 passos</strong><span>Da leitura bruta à validação final e exportação.</span>'
            '<div class="bar-bg" style="margin-top:10px"><div class="bar-tst pb-8" style="width:100%"></div></div></div>'
            '<div class="glass-sage s-card pc-2"><strong style="color:#aee3be">12 / 12 verificações · SHA-256</strong><span>c62ffa9c…e41e61 · integridade garantida.</span></div>'
            '<div class="glass-amber s-card pc-3"><strong style="color:#ffd5ab">Valores observados intactos</strong><span>Nenhuma alteração artificial na série original.</span></div>'
            f'<div class="pill-badge sage" style="align-self:flex-start">{html.escape(sc["badge"])}</div>'
            '</div></div>'
        )
        js.extend([
            "tl.fromTo('.browser-frame',{x:-30,opacity:0},{x:0,opacity:1,duration:0.7},0.4);",
            f"tl.fromTo('.shot-p',{{y:0}},{{y:-195,duration:{dur - 1.5:.3f},ease:'sine.inOut'}},1.2);",
            "tl.fromTo('.pc-1',{x:24,opacity:0},{x:0,opacity:1,duration:0.55},1.8);",
            "tl.fromTo('.pb-8',{scaleX:0},{scaleX:1,duration:2.0,ease:'power2.out'},2.2);",
            "tl.fromTo('.pc-2',{x:24,opacity:0},{x:0,opacity:1,duration:0.55},5.2);",
            "tl.fromTo('.pc-3',{x:24,opacity:0},{x:0,opacity:1,duration:0.55},8.8);",
        ])
    elif sid == "app-04-qualidade":
        circ = 2 * 3.14159 * 24
        dash_98 = circ * 0.9802
        donut = (
            '<svg viewBox="0 0 64 64" width="64" height="64">'
            '<circle cx="32" cy="32" r="24" fill="none" stroke="rgba(244,243,237,.12)" stroke-width="6"/>'
            f'<circle class="q-arc" cx="32" cy="32" r="24" fill="none" stroke="#7ec896" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 32 32)"/></svg>'
        )
        box = browser_box(sc["url"], sc["shot"], "panoramic-wrap", "", "shot-full shot-q")
        body = (
            '<div class="bento-top">'
            f'<div><div class="kicker">{kicker}</div><div class="title-wrap"><h1 style="font-size:54px" class="title-inner">{title_html}</h1></div></div>'
            '<div class="glass qual-kpi qk-1"><div><strong>50.904 h</strong><span>49.896 observadas</span></div></div>'
            f'<div class="glass-sage qual-kpi qk-2">{donut}<div><strong style="color:#9fd8b1">98,02%</strong><span>cobertura UTC</span></div></div>'
            '<div class="glass qual-kpi qk-3" style="border-color:rgba(232,122,100,.42)"><div ><strong style="color:#ffb8aa">1.008 h</strong><span>30 lacunas (não zero)</span></div></div>'
            '</div>'
            f'{box}'
        )
        js.extend([
            "tl.fromTo('.qk-1',{y:16,opacity:0},{y:0,opacity:1,duration:0.5},1.0);",
            "tl.fromTo('.qk-2',{y:16,opacity:0},{y:0,opacity:1,duration:0.5},3.2);",
            f"tl.to('.q-arc',{{strokeDashoffset:{circ - dash_98:.2f},duration:1.4,ease:'power2.out'}},3.5);",
            "tl.fromTo('.qk-3',{y:16,opacity:0},{y:0,opacity:1,duration:0.5},7.2);",
            "tl.fromTo('.shot-q',{y:-220},{y:-220,duration:0.1},0);",
            "tl.to('.shot-q',{y:-870,duration:6.5,ease:'power2.inOut'},5.8);",
        ])
    elif sid == "app-05-multivariada-validar":
        box = browser_box(sc["url"], sc["shot"], "", "", "shot-full shot-v")
        body = (
            '<div class="split-left">'
            '<div class="info-col">'
            f'<div class="kicker">{kicker}</div>'
            f'<div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div>'
            '<div class="step-cards">'
            '<div class="glass-amber s-card mv-1"><strong style="color:#ffd5ab">1 · Tempo · 2 · Variáveis · 3 · Estação · 4 · Disponibilidade</strong><span>Formulário em 4 abas com preenchimento OpenWeather.</span></div>'
            '<div class="s-card mv-2"><strong>51.890 linhas · 146 duplicados</strong><span>Confere datas em UTC, unidades e pressão ao nível do mar.</span></div>'
            '<div class="glass-teal s-card mv-3"><strong style="color:#a6e3ee">Atraso retrospectivo de 1 h</strong><span>Registrado explicitamente antes da construção supervisionada.</span></div>'
            '</div>'
            f'<div class="pill-badge sage" style="align-self:flex-start">{html.escape(sc["badge"])}</div>'
            '</div>'
            f'{box}</div>'
        )
        js.extend([
            "tl.fromTo('.mv-1',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},2.5);",
            "tl.fromTo('.mv-2',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},5.8);",
            "tl.fromTo('.mv-3',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},9.4);",
            "tl.fromTo('.browser-frame',{x:30,opacity:0},{x:0,opacity:1,duration:0.7},0.4);",
            "tl.fromTo('.shot-v',{y:0},{y:-250,duration:7.5,ease:'power2.inOut'},2.8);",
        ])
    elif sid == "app-06-multivariada-resultados":
        fan_svg = (
            '<svg viewBox="0 0 600 110" width="100%" height="110">'
            '<rect x="10" y="34" width="180" height="44" rx="12" fill="rgba(240,154,84,.18)" stroke="#f09a54" stroke-width="2"/>'
            '<text x="100" y="62" text-anchor="middle" fill="#ffd5ab" font-size="18" font-weight="700" font-family="JetBrains Mono,monospace">39 atributos UTC</text>'
            '<path class="fan-p" d="M 190,56 C 270,56 300,20 390,20" fill="none" stroke="#f09a54" stroke-width="2.5" stroke-dasharray="10 6"/>'
            '<path class="fan-p" d="M 190,56 L 390,56" fill="none" stroke="#7ec896" stroke-width="2.5" stroke-dasharray="10 6"/>'
            '<path class="fan-p" d="M 190,56 C 270,56 300,92 390,92" fill="none" stroke="#5cb8c7" stroke-width="2.5" stroke-dasharray="10 6"/>'
            '<rect x="394" y="4" width="196" height="30" rx="8" fill="rgba(240,154,84,.15)" stroke="#f09a54"/><text x="492" y="25" text-anchor="middle" fill="#ffd5ab" font-size="16" font-family="JetBrains Mono,monospace">+1 h · 49.124</text>'
            '<rect x="394" y="40" width="196" height="30" rx="8" fill="rgba(126,200,150,.15)" stroke="#7ec896"/><text x="492" y="61" text-anchor="middle" fill="#aee3be" font-size="16" font-family="JetBrains Mono,monospace">+3 h · 49.068</text>'
            '<rect x="394" y="76" width="196" height="30" rx="8" fill="rgba(92,184,199,.15)" stroke="#5cb8c7"/><text x="492" y="97" text-anchor="middle" fill="#a6e3ee" font-size="16" font-family="JetBrains Mono,monospace">+6 h · 48.984</text>'
            '</svg>'
        )
        box = browser_box(sc["url"], sc["shot"], "", "", "shot-full shot-r")
        body = (
            '<div class="split-left">'
            '<div class="info-col">'
            f'<div class="kicker">{kicker}</div>'
            f'<div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div>'
            f'<div class="glass" style="padding:14px 18px">{fan_svg}</div>'
            '<div class="ret-list">'
            '<div class="glass ret-item ri-1"><div class="ret-top"><strong>Horizonte 1 h</strong><span>96,50% aproveitamento</span></div><div class="bar-bg"><div class="bar-val rb-a" style="width:96.5%"></div></div></div>'
            '<div class="glass ret-item ri-2"><div class="ret-top"><strong>Horizonte 3 h</strong><span>96,39% aproveitamento</span></div><div class="bar-bg"><div class="bar-tst rb-b" style="width:96.39%"></div></div></div>'
            '<div class="glass ret-item ri-3"><div class="ret-top"><strong>Horizonte 6 h</strong><span>96,23% aproveitamento</span></div><div class="bar-bg"><div class="bar-tst rb-c" style="width:96.23%;background:#5cb8c7"></div></div></div>'
            '</div>'
            '<div class="pill-badge sage lock-r" style="align-self:flex-start">Somente passado · exclui origens com lacunas</div>'
            '</div>'
            f'{box}</div>'
        )
        js.extend([
            "tl.fromTo('.browser-frame',{x:30,opacity:0},{x:0,opacity:1,duration:0.7},0.4);",
            "tl.fromTo('.shot-r',{y:-55},{y:-410,duration:9.0,ease:'power2.inOut'},2.5);",
            f"tl.to('.fan-p',{{strokeDashoffset:-160,duration:{dur - 1.0:.3f},ease:'none'}},0.5);",
            "tl.fromTo('.ri-1,.ri-2,.ri-3',{x:-18,opacity:0},{x:0,opacity:1,stagger:.55,duration:0.5},3.8);",
            "tl.fromTo('.rb-a,.rb-b,.rb-c',{scaleX:0},{scaleX:1,stagger:.55,duration:0.9,ease:'power2.out'},4.0);",
            "tl.fromTo('.lock-r',{y:12,opacity:0},{y:0,opacity:1,duration:0.5},8.8);",
        ])
    elif sid == "app-07-persistencia":
        box = browser_box(sc["url"], sc["shot"], "", "", "shot-full shot-pers")
        body = (
            '<div class="split-wide-l">'
            '<div class="info-col">'
            f'<div class="kicker">{kicker}</div>'
            f'<div class="title-wrap"><h1 style="font-size:56px" class="title-inner">{title_html}</h1></div>'
            '<div class="pill-badge amber" style="align-self:flex-start">previsão(t + h) = PM2.5(t − 1 h)</div>'
            '<div class="glass" style="padding:14px 18px">'
            '<div style="font-size:16px;font-family:JetBrains Mono,monospace;color:#b8c7bd;margin-bottom:8px">PROTOCOLO UTC · CORTES 01/01/2024 E 01/01/2025</div>'
            '<div style="display:grid;grid-template-columns:54fr 17.5fr 28.5fr;gap:6px;height:36px">'
            '<div class="ps-1" style="border-radius:8px;background:rgba(126,200,150,.22);border:1px solid #7ec896;display:flex;align-items:center;justify-content:center;font-size:16px;color:#d7f2df">Treino</div>'
            '<div class="ps-2" style="border-radius:8px;background:rgba(240,154,84,.22);border:1px solid #f09a54;display:flex;align-items:center;justify-content:center;font-size:16px;color:#ffe0c2">Val 2024</div>'
            '<div class="ps-3" style="border-radius:8px;background:rgba(92,184,199,.22);border:1px solid #5cb8c7;display:flex;align-items:center;justify-content:center;font-size:16px;color:#c8eff6">Teste 25–26</div>'
            '</div></div>'
            '<div class="glass mae-bars">'
            '<div style="display:flex;justify-content:space-between;font-size:16px;font-family:JetBrains Mono,monospace"><span style="color:#ffd5ab">■ Validação MAE</span><span style="color:#aee3be">■ Teste MAE (µg/m³)</span></div>'
            '<div class="mae-row"><strong>1 hora</strong><div class="mae-tracks"><div class="bar-bg"><div class="bar-val mb-v1" style="width:46.5%"></div></div><div class="bar-bg"><div class="bar-tst mb-t1" style="width:5.4%"></div></div></div><span>17,42 / <b style="color:#aee3be">2,03</b></span></div>'
            '<div class="mae-row"><strong>3 horas</strong><div class="mae-tracks"><div class="bar-bg"><div class="bar-val mb-v3" style="width:78.2%"></div></div><div class="bar-bg"><div class="bar-tst mb-t3" style="width:9.2%"></div></div></div><span>29,29 / <b style="color:#aee3be">3,45</b></span></div>'
            '<div class="mae-row"><strong>6 horas</strong><div class="mae-tracks"><div class="bar-bg"><div class="bar-val mb-v6" style="width:100%"></div></div><div class="bar-bg"><div class="bar-tst mb-t6" style="width:12.0%"></div></div></div><span>37,44 / <b style="color:#aee3be">4,48</b></span></div>'
            '</div>'
            '<div class="pill-badge" style="align-self:flex-start">Exporta CSV · métricas · manifesto · trace JSON · PDF</div>'
            '</div>'
            f'{box}</div>'
        )
        js.extend([
            "tl.fromTo('.ps-1,.ps-2,.ps-3',{clipPath:'inset(0 100% 0 0)',opacity:0.4},{clipPath:'inset(0 0% 0 0)',opacity:1,stagger:.3,duration:0.65},1.8);",
            "tl.fromTo('.mb-v1,.mb-v3,.mb-v6',{scaleX:0},{scaleX:1,stagger:.3,duration:0.8,ease:'power2.out'},5.5);",
            "tl.fromTo('.mb-t1,.mb-t3,.mb-t6',{scaleX:0},{scaleX:1,stagger:.8,duration:0.9,ease:'power2.out'},11.8);",
            "tl.fromTo('.browser-frame',{x:30,opacity:0},{x:0,opacity:1,duration:0.7},0.4);",
            "tl.fromTo('.shot-pers',{scale:1.22,y:-110,transformOrigin:'58% 0%'},{scale:1.22,y:-110,duration:0.1},0);",
            "tl.to('.shot-pers',{y:-330,duration:8.5,ease:'power2.inOut'},8.5);",
        ])
    elif sid == "app-08-previsao":
        box = browser_box(sc["url"], sc["shot"], "", "", "shot-full shot-prev")
        body = (
            '<div class="split-left">'
            '<div class="info-col">'
            f'<div class="kicker">{kicker}</div>'
            f'<div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div>'
            '<div class="step-cards">'
            '<div class="glass-sage s-card pr-1"><strong style="color:#aee3be">Random Forest &amp; LSTM (24 h)</strong><span>Protocolos selecionáveis: 2.0 · Residual ou 1.0 · Direto.</span></div>'
            '<div class="glass-teal s-card pr-2"><strong style="color:#a6e3ee">Seleção congelada na validação</strong><span>Bloqueia ajuste após olhar o conjunto de teste.</span></div>'
            '<div class="glass-amber s-card pr-3"><strong style="color:#ffd5ab">Pronta para treino · HTTP 404</strong><span>Nenhuma execução guardada no ambiente analisado.</span></div>'
            '</div>'
            f'<div class="pill-badge warn" style="align-self:flex-start">{html.escape(sc["badge"])}</div>'
            '</div>'
            f'{box}</div>'
        )
        js.extend([
            "tl.fromTo('.pr-1',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},1.5);",
            "tl.fromTo('.pr-2',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},5.8);",
            "tl.fromTo('.pr-3',{x:-24,opacity:0},{x:0,opacity:1,duration:0.55},10.5);",
            "tl.fromTo('.browser-frame',{x:30,opacity:0},{x:0,opacity:1,duration:0.7},0.4);",
            "tl.fromTo('.shot-prev',{y:-190},{y:-305,duration:7.5,ease:'power2.inOut'},5.5);",
        ])
    else:  # app-09-avaliacao
        svg1 = '<svg viewBox="0 0 380 68" width="100%" height="68"><rect x="10" y="10" width="140" height="14" rx="5" fill="#7ec896"/><rect x="10" y="30" width="210" height="14" rx="5" fill="#f09a54"/><rect x="10" y="50" width="270" height="14" rx="5" fill="#5cb8c7"/><text x="292" y="42" fill="#ffd5ab" font-size="16" font-family="JetBrains Mono,monospace">menor MAE</text></svg>'
        svg2 = '<svg viewBox="0 0 380 68" width="100%" height="68"><path d="M 16,58 C 60,58 80,14 130,14 C 180,14 200,58 250,58" fill="rgba(126,200,150,.18)" stroke="#7ec896" stroke-width="2.5"/><path d="M 110,58 C 155,58 185,20 235,20 C 285,20 315,58 360,58" fill="rgba(240,154,84,.18)" stroke="#f09a54" stroke-width="2.5"/></svg>'
        svg3 = '<svg viewBox="0 0 380 68" width="100%" height="68"><line x1="16" y1="24" x2="364" y2="24" stroke="#e87a64" stroke-dasharray="6 4"/><polyline points="16,50 70,46 120,48 155,10 185,48 250,42 290,14 330,48 364,45" fill="none" stroke="#f09a54" stroke-width="2.5"/><text x="24" y="18" fill="#ffb8aa" font-size="16" font-family="JetBrains Mono,monospace">Limiar IQR</text></svg>'
        svg4 = '<svg viewBox="0 0 380 68" width="100%" height="68"><circle cx="70" cy="40" r="4" fill="#7ec896"/><circle cx="110" cy="24" r="4" fill="#f09a54"/><circle cx="150" cy="48" r="4" fill="#7ec896"/><circle cx="190" cy="34" r="4" fill="#5cb8c7"/><rect x="250" y="12" width="110" height="44" rx="8" fill="rgba(240,154,84,.16)" stroke="#f09a54"/><text x="305" y="40" text-anchor="middle" fill="#ffd5ab" font-size="16" font-weight="700" font-family="JetBrains Mono,monospace">PDF</text></svg>'
        body = (
            '<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-top:16px">'
            f'<div><div class="kicker">{kicker}</div><div class="title-wrap"><h1 class="title-inner">{title_html}</h1></div></div>'
            '<div class="pill-badge warn">Desbloqueada após Etapa 5 · esquema ilustrativo sem métricas RF/LSTM</div>'
            '</div>'
            '<div class="eval-grid">'
            f'<div class="glass eval-card ec-1"><h3>01 · Horizontes 1 h, 3 h e 6 h</h3><p>Compara Persistência, Random Forest e LSTM no mesmo teste.</p>{svg1}</div>'
            f'<div class="glass eval-card ec-2"><h3>02 · Desvio de distribuição</h3><p>Quantifica média, mediana, P90 e extremos IQR entre partições.</p>{svg2}</div>'
            f'<div class="glass eval-card ec-3"><h3>03 · Regime regular vs. picos</h3><p>Separa o MAE da série regular dos episódios extremos IQR.</p>{svg3}</div>'
            f'<div class="glass-amber eval-card ec-4"><h3>04 · Resíduos e relatório PDF</h3><p>Resume resíduos no teste e exporta o relatório consolidado.</p>{svg4}</div>'
            '</div>'
        )
        js.extend([
            "tl.fromTo('.ec-1',{y:22,opacity:0},{y:0,opacity:1,duration:0.55},1.4);",
            "tl.fromTo('.ec-2',{y:22,opacity:0},{y:0,opacity:1,duration:0.55},3.6);",
            "tl.fromTo('.ec-3',{y:22,opacity:0},{y:0,opacity:1,duration:0.55},5.8);",
            "tl.fromTo('.ec-4',{y:22,opacity:0},{y:0,opacity:1,duration:0.55},8.0);",
        ])

    js.append(f"tl.to('.canvas',{{opacity:0.9,y:-4,duration:0.35,ease:'power1.in'}},{exit_t:.3f});")
    js.append(f"window.__timelines=window.__timelines||{{}};window.__timelines['{sid}']=tl;")

    html_out = (
        f'<div class="dot-grid"></div>'
        f'<div class="orb orb-amber"></div><div class="orb orb-sage"></div><div class="orb orb-teal"></div>'
        f'{extra_bg}'
        f'<div class="bokeh-layer">{bokeh_html()}</div>'
        f'<div class="canvas">{topbar_html(sc["stage"])}{body}</div>'
        f'<footer class="foot"><span>{html.escape(foot_left)}</span><span>{idx + 1:02d} / {len(SCENES):02d}</span></footer>'
    )
    return html_out, "".join(js)


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera o projecto Hyperframes 0.9.100 da aplicação.")
    parser.add_argument("--burn-captions", action="store_true", help="Inclui a faixa de legendas gravadas no index.html.")
    args = parser.parse_args()

    A.mkdir(parents=True, exist_ok=True)
    C.mkdir(parents=True, exist_ok=True)
    esc = html.escape
    stale_web = P / "web.html"
    if stale_web.exists():
        stale_web.unlink()

    records = []
    start = 0.0
    for scene in SCENES:
        wav = A / f"{scene['id']}.wav"
        has_wav = wav.exists() and wav.stat().st_size > 1000
        if has_wav:
            audio_dur = wav_duration(wav)
            dur = audio_dur + 0.85
        else:
            audio_dur = 0.0
            dur = max(12.0, len(scene["narration"].split()) / 2.35 + 1.0)
        records.append(
            {
                "id": scene["id"],
                "title": scene["title"].replace("<em>", "").replace("</em>", ""),
                "narration": scene["narration"],
                "caption": scene["caption"],
                "start": round(start, 3),
                "duration": round(dur, 3),
                "audio": has_wav,
                "audio_duration": round(audio_dur, 3),
            }
        )
        start += dur

    total_dur = round(max(0.1, start), 3)

    for idx, (scene, rec) in enumerate(zip(SCENES, records)):
        ident = rec["id"]
        body_html, script = build_scene_html_and_js(idx, scene, rec["duration"], rec["start"], total_dur)
        comp_html = (
            f"<template><style>{CSS}</style>"
            f'<div id="root" data-composition-id="{ident}" data-width="1920" data-height="1080">'
            f'<div id="{ident}-clip" class="clip" data-start="0" data-duration="{rec["duration"]}">'
            f'{body_html}<div class="time-progress"></div></div></div>'
            f"<script>{script}</script></template>"
        )
        (C / f"{ident}.html").write_text(comp_html, encoding="utf-8")

    hosts = []
    for r in records:
        hosts.append(
            f'<div id="{r["id"]}" class="clip" data-composition-id="{r["id"]}" '
            f'data-composition-src="compositions/{r["id"]}.html" '
            f'data-start="{r["start"]}" data-duration="{r["duration"]}" '
            f'data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>'
        )
        if r["audio"]:
            hosts.append(
                f'<audio id="voice-{r["id"]}" class="clip" src="assets/{r["id"]}.wav" '
                f'data-start="{r["start"]}" data-duration="{r["audio_duration"]:.3f}" '
                f'data-track-index="2" data-volume="1"></audio>'
            )

    hosts_html = "".join(hosts)
    all_audio = all(r["audio"] for r in records)

    if all_audio:
        caption_file = P / "captions.json"
        captions = None
        if caption_file.exists():
            candidate = json.loads(caption_file.read_text(encoding="utf-8"))
            valid = (
                len(candidate.get("scenes", [])) == len(records)
                and all(
                    (A / f"{item['scene']}.wav").exists()
                    and hashlib.sha256((A / f"{item['scene']}.wav").read_bytes()).hexdigest()
                    == item["audio_sha256"]
                    for item in candidate["scenes"]
                )
            )
            if valid:
                captions = candidate
        if captions is None:
            captions = build_cues_from_wavs(records)
            caption_file.write_text(json.dumps(captions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        vtt_lines = ["WEBVTT", ""]
        for c in captions["cues"]:
            vtt_lines.append(f"{stamp(c['start'])} --> {stamp(c['end'])} line:82% position:50% align:center")
            vtt_lines.append(c["text"])
            vtt_lines.append("")
        (P / "legendas.vtt").write_text("\n".join(vtt_lines).rstrip() + "\n", encoding="utf-8")

        caption_clips = "".join(
            f'<div id="subtitle-{i}" class="clip" data-start="{c["start"]}" '
            f'data-duration="{max(0.1, c["end"] - c["start"]):.3f}"><span>{esc(c["text"]).replace(chr(10), "<br>")}</span></div>'
            for i, c in enumerate(captions["cues"])
        )
        (C / "captions.html").write_text(
            "<template><style>"
            "#root{position:absolute;inset:0;pointer-events:none}"
            ".clip{position:absolute;left:180px;right:180px;top:878px;text-align:center;"
            "font:40px/1.32 Inter,ui-sans-serif,system-ui,sans-serif;color:#fff}"
            ".clip span{display:inline-block;padding:8px 20px;background:rgba(13,20,15,.94);border-radius:8px}"
            "</style>"
            f'<div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-no-timeline>{caption_clips}</div>'
            "</template>",
            encoding="utf-8",
        )
        hosts_with_caps = (
            hosts_html
            + f'<div id="captions" class="clip" data-composition-id="captions" '
            f'data-composition-src="compositions/captions.html" data-start="0" '
            f'data-duration="{total_dur:.3f}" data-track-index="3" data-track-kind="captions" '
            f'data-no-timeline data-width="1920" data-height="1080" style="z-index:20"></div>'
        )
    else:
        hosts_with_caps = hosts_html

    def wrap_doc(inner: str) -> str:
        return (
            '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            '<script src="assets/gsap.min.js"></script></head>'
            '<body style="margin:0;background:#0b110d">'
            f'<div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur:.3f}" '
            f'data-width="1920" data-height="1080">{inner}</div>'
            "<script>window.__timelines=window.__timelines||{};window.__timelines.main=gsap.timeline({paused:true});</script>"
            "</body></html>"
        )

    (P / "index.html").write_text(wrap_doc(hosts_with_caps if args.burn_captions else hosts_html), encoding="utf-8")

    storyboard = {
        "locale": "pt-BR",
        "timing": "actual-wave" if all_audio else "estimated-preview",
        "scenes": [
            {
                "id": r["id"],
                "title": r["title"],
                "narration": r["narration"],
                "start": r["start"],
                "duration": r["duration"],
                "audio": r["audio"],
            }
            for r in records
        ],
    }
    (P / "storyboard.json").write_text(json.dumps(storyboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    chap_lines = ["WEBVTT", ""]
    for i, r in enumerate(records):
        end_sec = records[i + 1]["start"] if i + 1 < len(records) else total_dur
        chap_lines.append(str(i + 1))
        chap_lines.append(f"{stamp(r['start'])} --> {stamp(end_sec)}")
        chap_lines.append(r["title"])
        chap_lines.append("")
    (P / "capitulos.vtt").write_text("\n".join(chap_lines).rstrip() + "\n", encoding="utf-8")

    (P / "transcricao.txt").write_text(
        "PM2.5 em Luanda — Funcionamento da aplicação (Etapas 1 a 6)\n"
        "Jeorgel Chitende · UNIPAMPA / PPGES · LIAA\n"
        "Voz sintética: Azure Speech, português brasileiro (pt-BR-FranciscaNeural).\n\n"
        + "\n\n".join(f"{r['title']}\n{r['caption']}" for r in records)
        + "\n",
        encoding="utf-8",
    )

    status = "áudio completo" if all_audio else "prévia sem narração; Azure pendente"
    print(f"{len(records)} cenas · {total_dur:.1f} segundos · {status}")


if __name__ == "__main__":
    main()
