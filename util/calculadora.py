# util/calculadora.py

import numpy as np
from typing import List


def calcular_metas_ajustadas(meta_total: float, dias_uteis: List, vendas: List[float]) -> List[float]:
    """
    Calcula a meta ajustada dinamicamente (efeito bola de neve crescente).

    - Redistribui o saldo pelos dias úteis restantes.
    - Se as vendas estão abaixo da média, a meta sobe.
    - Garante que a meta nunca diminua (crescimento monotônico).
    """
    metas_ajustadas = []
    vendas_acumuladas = 0.0
    total_dias = len(dias_uteis)

    for i in range(total_dias):
        meta_restante = meta_total - vendas_acumuladas
        dias_restantes = total_dias - i

        meta_dia = meta_restante / dias_restantes if dias_restantes > 0 else 0.0

        # 🔹 Garante crescimento progressivo (não deixa a meta cair)
        if metas_ajustadas and meta_dia < metas_ajustadas[-1]:
            meta_dia = metas_ajustadas[-1]

        metas_ajustadas.append(meta_dia)

        if i < len(vendas) and vendas[i] is not None:
            vendas_acumuladas += vendas[i]

    return metas_ajustadas


def regressao_linear_coef(x, y):
    """
    Calcula os coeficientes (a, b) de uma regressão linear simples: y = ax + b.
    Se houver menos de 2 pontos, retorna a média como intercepto.
    """
    x = np.asarray(x)
    y = np.asarray(y)

    if len(x) < 2:
        media = float(np.mean(y)) if len(y) > 0 else 0.0
        return 0.0, media

    a, b = np.polyfit(x, y, 1)
    return float(a), float(b)
