# util/desempenho.py

from datetime import date
from typing import List

def analisar_desempenho(meta_total: float, dias_uteis: List[date], vendas: List[float], data_referencia: date) -> dict:
    """
    Analisa o desempenho das vendas até a data de referência.

    Retorna:
    - Meta diária
    - Meta esperada até o dia atual
    - Percentuais (atingido, faltante, excedente)
    - Valores (faltante, excedente)
    - Situação geral (abaixo, dentro ou acima da meta)
    """

    total_dias_uteis = len(dias_uteis)
    meta_diaria = meta_total / total_dias_uteis if total_dias_uteis > 0 else 0.0

    # Dias úteis até a data de referência
    dias_passados = [d for d in dias_uteis if d <= data_referencia]
    dias_restantes = [d for d in dias_uteis if d > data_referencia]

    total_passados = len(dias_passados)
    total_restantes = len(dias_restantes)

    # Meta esperada até o dia atual
    meta_esperada_ate_agora = meta_diaria * total_passados

    # Vendas acumuladas até hoje
    vendas_ate_agora = sum(vendas[:total_passados])

    # Percentual atingido
    percentual_atingido = (vendas_ate_agora / meta_esperada_ate_agora * 100) if meta_esperada_ate_agora > 0 else 0.0

    # Diferença em valor
    diferenca_valor = vendas_ate_agora - meta_esperada_ate_agora

    # Percentuais e valores faltantes/excedentes
    if percentual_atingido < 100:
        percentual_faltante = round(100 - percentual_atingido, 2)
        percentual_excedente = 0.0
        valor_faltante = round(abs(diferenca_valor), 2)
        valor_excedente = 0.0
    elif percentual_atingido > 100:
        percentual_faltante = 0.0
        percentual_excedente = round(percentual_atingido - 100, 2)
        valor_faltante = 0.0
        valor_excedente = round(abs(diferenca_valor), 2)
    else:
        percentual_faltante = percentual_excedente = 0.0
        valor_faltante = valor_excedente = 0.0

    # Situação textual
    if percentual_atingido > 102:
        situacao = "acima da meta"
    elif percentual_atingido < 98:
        situacao = "abaixo da meta"
    else:
        situacao = "dentro da meta"

    # Cálculos complementares
    restante_meta_total = round(meta_total - vendas_ate_agora, 2)
    meta_restante_esperada = round(meta_diaria * total_restantes, 2)

    # Projeção de vendas pela fórmula da imagem:
    # Projeção = (Vendas Realizadas / Dias Úteis Passados) * Total de Dias Úteis
    if total_passados > 0:
        media_diaria_realizada = vendas_ate_agora / total_passados
        projecao_formula_img = media_diaria_realizada * total_dias_uteis
    else:
        media_diaria_realizada = 0.0
        projecao_formula_img = 0.0

    # Retorno final no formato exato desejado
    return {
        "ano": data_referencia.year,
        "mes": data_referencia.month,
        "meta_mensal": float(round(meta_total, 2)),
        "total_dias_uteis": total_dias_uteis,
        "vendas_totais": round(sum(vendas), 2),
        "meta_diaria": round(meta_diaria, 2),
        "meta_esperada_ate_agora": round(meta_esperada_ate_agora, 2),
        "vendas_ate_agora": round(vendas_ate_agora, 2),
        "percentual_atingido": round(percentual_atingido, 2),
        "percentual_faltante": percentual_faltante,
        "percentual_excedente": percentual_excedente,
        "valor_faltante": valor_faltante,
        "valor_excedente": valor_excedente,
        "situacao": situacao,
        "restante_meta_total": restante_meta_total,
        "meta_restante_esperada": meta_restante_esperada,
        "projecao_formula_img": round(projecao_formula_img, 2),
        "dias_uteis_passados": total_passados,
        "dias_uteis_restantes": total_restantes
    }
