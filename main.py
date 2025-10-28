import matplotlib.pyplot as plt
import numpy as np
import datetime
import holidays
import json
import os

from util.calculadora import calcular_metas_ajustadas
from util.utils import obter_dias_uteis
from util.desempenho import analisar_desempenho  # ✅ novo módulo


def main():
    """
    Simulador de Metas e Projeção de Vendas (versão híbrida realista).
    - Média ponderada móvel de 3 dias (incluindo zeros)
    - Penaliza dias consecutivos sem venda
    - Projeção limitada a 2 dias úteis após o dia atual
    - Gera JSON no formato idêntico ao modelo de referência
    - Inclui módulo de desempenho (util/desempenho.py)
    """

    print("\n=== Simulador de Metas e Projeção de Vendas (com Desempenho) ===\n")

    # 🔹 Parâmetros principais
    meta_mensal = 295000.00
    ano, mes = 2025, 10

    # 🔹 Data dinâmica com fallback
    hoje_real = datetime.date.today()
    if hoje_real.year == ano and hoje_real.month == mes:
        hoje = hoje_real
    else:
        hoje = datetime.date(ano, mes, 17)

    print(f"🗓️ Data de referência: {hoje.strftime('%d/%m/%Y')}")

    # 🔹 Vendas reais
    vendas_realizadas = {
        1: 18546.21,
        2: 21592.00,
        3: 1886.44,
        6: 15912.31,
        7: 7282.02,
        8: 14608.71,
        9: 19059.40,
        10: 17711.20,
        13: 7524.77,
        14: 11894.17,
        15: 34894.33,
        16: 14473.64,
        17: 0.00
    }

    # =====================
    # 📆 PREPARAÇÃO DE DIAS
    # =====================
    dias_uteis = obter_dias_uteis(ano, mes)
    total_dias_uteis = len(dias_uteis)
    vendas = [vendas_realizadas.get(d.day, 0.0) for d in dias_uteis]

    dias_semana_pt = {
        'Monday': 'Segunda-feira', 'Tuesday': 'Terça-feira',
        'Wednesday': 'Quarta-feira', 'Thursday': 'Quinta-feira',
        'Friday': 'Sexta-feira', 'Saturday': 'Sábado', 'Sunday': 'Domingo'
    }

    # =====================
    # META AJUSTADA (MEN)
    # =====================
    metas_uteis = calcular_metas_ajustadas(meta_mensal, dias_uteis, vendas)

    if hoje.weekday() >= 5:
        dias_a_adicionar = 7 - hoje.weekday()
        inicio_semana = hoje + datetime.timedelta(days=dias_a_adicionar)
    else:
        inicio_semana = hoje - datetime.timedelta(days=hoje.weekday())
    fim_semana = inicio_semana + datetime.timedelta(days=4)
    if hoje.weekday() == 4:
        fim_semana += datetime.timedelta(days=7)

    metas_dias_plot = [d.day for d in dias_uteis if d <= fim_semana]
    metas_vals_plot = metas_uteis[:len(metas_dias_plot)]

    # =================
    # 💰 VENDAS REAIS
    # =================
    ultimo_dia_util = max([d for d in dias_uteis if d <= hoje], default=hoje)
    vendas_dias_uteis = [d for d in dias_uteis if d <= ultimo_dia_util]
    vendas_dias_plot = [d.day for d in vendas_dias_uteis]
    vendas_vals_plot = vendas[:len(vendas_dias_uteis)]

    # ======================
    # 📈 PROJEÇÃO HÍBRIDA REALISTA (limitada)
    # ======================
    proj_dias_plot, proj_vals_plot = [], []
    janela = 3  # média móvel de 3 dias
    
    # Calcula projeção para cada dia até hoje
    num_vendas = len(vendas_vals_plot)
    for i in range(num_vendas):
        start = max(0, i - janela + 1)
        y_window = vendas[start:i + 1]
        if len(y_window) > 0:
            pesos = np.arange(1, len(y_window) + 1)
            media_ponderada = np.average(y_window, weights=pesos)
        else:
            media_ponderada = 0.0
        proj_dias_plot.append(dias_uteis[i].day)
        proj_vals_plot.append(round(float(media_ponderada), 6))

    # 🔹 Calcula tendência real e penalização
    if len(vendas_vals_plot) >= 3:
        vendas_reais_ultimos = vendas_vals_plot[-3:]
        if vendas_reais_ultimos[0] > 0:
            tendencia_real = (vendas_reais_ultimos[-1] - vendas_reais_ultimos[0]) / vendas_reais_ultimos[0]
        else:
            tendencia_real = 0.0
    else:
        tendencia_real = 0.0

    dias_sem_venda_consecutivos = 0
    for v in reversed(vendas_vals_plot[-3:]):
        if v == 0:
            dias_sem_venda_consecutivos += 1
        else:
            break

    penalizacao = dias_sem_venda_consecutivos * 0.05
    tendencia_real -= penalizacao

    # 🔹 Projeta apenas 2 dias úteis após o dia atual
    dias_pos_hoje = [d for d in dias_uteis if d > hoje][:2]
    for idx, d in enumerate(dias_pos_hoje):
        if tendencia_real > 0:
            fator = 1 + (0.04 * (idx + 1))
        elif tendencia_real < 0:
            fator = 1 - (0.04 * (idx + 1))
        else:
            fator = 1
        novo_valor = proj_vals_plot[-1] * fator
        proj_dias_plot.append(d.day)
        proj_vals_plot.append(round(float(novo_valor), 6))

    # ======================
    # 📊 DESEMPENHO (novo módulo)
    # ======================
    desempenho = analisar_desempenho(meta_mensal, dias_uteis, vendas, hoje)

    # ======================
    # 📦 JSON DE SAÍDA (FORMATO AJUSTADO + desempenho)
    # ======================
    saida_json = {
        "dias_uteis": [
            {
                "data": d.isoformat(),
                "dia_mes": d.day,
                "dia_semana": dias_semana_pt[d.strftime("%A")]
            }
            for d in dias_uteis
        ],
        "metas_ajustadas": [
            {"data": d.isoformat(), "valor": float(metas_uteis[i])}
            for i, d in enumerate(dias_uteis)
            if d <= fim_semana
        ],
        "projecao_linear": [
            {"data": datetime.date(ano, mes, dia).isoformat(), "valor": float(valor)}
            for dia, valor in zip(proj_dias_plot, proj_vals_plot)
        ],
        "resumo": {
            "ano": ano,
            "mes": mes,
            "meta_mensal": int(meta_mensal),
            "percentual_atingido": float(round(sum(vendas_vals_plot) / meta_mensal * 100, 8)),
            "semana_exibida": {
                "inicio": inicio_semana.isoformat(),
                "fim": fim_semana.isoformat()
            },
            "total_dias_uteis": total_dias_uteis,
            "vendas_totais": float(round(sum(vendas_vals_plot), 8))
        },
        "desempenho": desempenho,  # ✅ novo bloco integrado
        "vendas_reais": [
            {"data": d.isoformat(), "valor": float(vendas[i])}
            for i, d in enumerate(dias_uteis)
            if d <= hoje
        ]
    }

    # 💾 Salvar JSON
    json_path = os.path.join(os.getcwd(), "saida_simulacao.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(saida_json, f, ensure_ascii=False, indent=2)

    print(f"\n📁 Arquivo JSON salvo com sucesso em: {json_path}")
    print(json.dumps(saida_json, indent=2, ensure_ascii=False))

    # ==========
    # 🎨 GRÁFICO
    # ==========
    plt.figure(figsize=(14, 6))
    plt.plot(metas_dias_plot, metas_vals_plot, "--", label="Meta Ajustada (MEN)", color="blue")
    plt.plot(vendas_dias_plot, vendas_vals_plot, "o-", label="Vendas Reais", color="green")
    plt.plot(proj_dias_plot, proj_vals_plot, "x-.", label="Projeção Suavizada (2 dias úteis)", color="orange")

    plt.axvline(x=hoje.day, color="gray", linestyle=":", alpha=0.7)
    plt.text(hoje.day + 0.2, meta_mensal * 0.9, "Hoje", color="gray", fontsize=9)
    plt.title(f"Simulador de Metas e Projeção de Vendas - {hoje.strftime('%B/%Y').capitalize()}")
    plt.xlabel("Dia do Mês")
    plt.ylabel("Valor (R$)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.ylim(0, meta_mensal)
    plt.xticks([d.day for d in dias_uteis], [str(d.day) for d in dias_uteis], fontsize=9)
    plt.xlim(0, dias_uteis[-1].day + 1)

    feriados = holidays.Brazil(years=ano)
    ax = plt.gca()
    for label in ax.get_xticklabels():
        try:
            dia = int(label.get_text())
            data = datetime.date(ano, mes, dia)
            if data.weekday() >= 5 or data in feriados:
                label.set_color("red")
        except:
            pass

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
