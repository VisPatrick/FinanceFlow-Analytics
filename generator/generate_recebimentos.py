import logging
import random
from datetime import datetime, timedelta

import pandas as pd
from faker import Faker

from data_loader import (
    carregar_contas_receber,
    salvar_csv
)

from mappings import BANCOS

# ==========================================================
# CONFIGURAÇÕES
# ==========================================================

fake = Faker("pt_BR")

Faker.seed(42)
random.seed(42)

OUTPUT_FILE = "recebimentos.csv"

# ==========================================================
# LOGGING
# ==========================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

# ==========================================================
# FORMAS DE RECEBIMENTO
# ==========================================================

FORMAS_RECEBIMENTO = {

    "PIX": 45,

    "TED": 20,

    "Transferência": 15,

    "Boleto": 10,

    "Cartão": 5,

    "Dinheiro": 5

}

# ==========================================================
# STATUS DO RECEBIMENTO
# ==========================================================

STATUS_RECEBIMENTO = "Liquidado"

# ==========================================================
# CONTAS A RECEBER
# ==========================================================


def carregar_base():

    df = carregar_contas_receber()

    logger.info(
        "%s contas carregadas.",
        len(df)
    )

    return df

# ==========================================================
# FORMA DE RECEBIMENTO
# ==========================================================


def gerar_forma_recebimento():

    return random.choices(

        population=list(
            FORMAS_RECEBIMENTO.keys()
        ),

        weights=list(
            FORMAS_RECEBIMENTO.values()
        ),

        k=1

    )[0]


# ==========================================================
# NÚMERO DA TRANSAÇÃO
# ==========================================================

def gerar_numero_transacao(numero):

    ano = datetime.today().year

    return f"REC{ano}{numero:08d}"


# ==========================================================
# JUROS
# ==========================================================

def gerar_juros():

    if random.random() <= 0.15:

        return round(

            random.uniform(5, 300),

            2

        )

    return 0.0


# ==========================================================
# DESCONTO
# ==========================================================

def gerar_desconto(valor):

    if random.random() <= 0.20:

        percentual = random.uniform(

            0.01,

            0.08

        )

        return round(

            valor * percentual,

            2

        )

    return 0.0


# ==========================================================
# DATA DE RECEBIMENTO
# ==========================================================

def gerar_data_recebimento(data_vencimento):

    sorteio = random.random()

    if sorteio <= 0.60:

        dias = random.randint(1, 10)

        return data_vencimento - timedelta(days=dias)

    elif sorteio <= 0.90:

        return data_vencimento

    else:

        dias = random.randint(1, 15)

        return data_vencimento + timedelta(days=dias)


# ==========================================================
# BANCO
# ==========================================================

def gerar_banco():

    return random.choice(

        list(BANCOS.keys())

    )


# ==========================================================
# GERAÇÃO DOS RECEBIMENTOS
# ==========================================================

def gerar_recebimentos() -> pd.DataFrame:
    """
    Gera os registros de recebimentos a partir das contas
    com status 'Recebida'.
    """

    logger.info("Iniciando geração dos recebimentos...")

    contas = carregar_base()

    # Apenas contas recebidas
    contas = contas[
        contas["status"] == "Recebida"
    ].copy()

    logger.info(
        "%s contas elegíveis para recebimento.",
        len(contas)
    )

    recebimentos = []

    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    contador = 1

    for _, conta in contas.iterrows():

        data_vencimento = datetime.strptime(
            conta["data_vencimento"],
            "%Y-%m-%d"
        )

        valor = float(conta["valor"])

        juros = gerar_juros()

        desconto = gerar_desconto(valor)

        valor_recebido = round(
            valor + juros - desconto,
            2
        )

        recebimento = {

            "id_recebimento": contador,

            "id_receber": int(
                conta["id_receber"]
            ),

            "id_banco": gerar_banco(),

            "forma_recebimento":
                gerar_forma_recebimento(),

            "data_recebimento":
                gerar_data_recebimento(
                    data_vencimento
                ).strftime("%Y-%m-%d"),

            "valor_recebido":
                valor_recebido,

            "juros":
                juros,

            "desconto":
                desconto,

            "numero_transacao":
                gerar_numero_transacao(
                    contador
                ),

            "status":
                STATUS_RECEBIMENTO,

            "created_at":
                agora,

            "updated_at":
                agora

        }

        recebimentos.append(recebimento)

        if contador % 1000 == 0:

            logger.info(
                "%s recebimentos gerados...",
                contador
            )

        contador += 1

    logger.info(
        "%s recebimentos gerados com sucesso.",
        len(recebimentos)
    )

    return pd.DataFrame(recebimentos)


if __name__ == "__main__":

    df_recebimentos = gerar_recebimentos()

    salvar_csv(
        df_recebimentos,
        OUTPUT_FILE
    )

    logger.info(
        "Arquivo '%s' gerado com sucesso.",
        OUTPUT_FILE
    )
    logger.info("Fim da execução.")
