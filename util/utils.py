# util/utils.py

import datetime
import holidays


def obter_dias_uteis(ano: int, mes: int):
    """
    Retorna uma lista de objetos datetime.date correspondentes
    aos dias úteis do mês especificado.

    - Exclui sábados (weekday=5) e domingos (weekday=6).
    - Exclui apenas feriados nacionais (federais) do Brasil.
    - Inclui feriados estaduais e municipais como dias úteis.
    """
    # Último dia do mês
    if mes == 12:
        proximo_mes = datetime.date(ano + 1, 1, 1)
    else:
        proximo_mes = datetime.date(ano, mes + 1, 1)
    ultimo_dia = (proximo_mes - datetime.timedelta(days=1)).day

    # Gera todos os dias do mês
    todos_dias = [
        datetime.date(ano, mes, dia) for dia in range(1, ultimo_dia + 1)
    ]

    # Pega feriados nacionais
    feriados_nacionais = holidays.Brazil(years=ano)

    # Filtra apenas dias úteis
    dias_uteis = [
        d for d in todos_dias
        if d.weekday() < 5 and d not in feriados_nacionais
    ]

    return dias_uteis
