# ============================================
# 🤖 BOT DE MONITORAMENTO DE BITCOIN
# Autor: Thiago (configuração personalizada)
# Funciona 24h via Render + Telegram
# ============================================

import requests
import pandas as pd
import time
from datetime import datetime
import ta  # biblioteca de análise técnica (médias móveis, etc.)

# ============================================
# 🔧 CONFIGURAÇÕES
# ============================================

# ➜ Substitua pelos seus dados do Telegram
TELEGRAM_TOKEN =   8252358050: AAGnboRaBlAo_G4QQA5bo
RI_3аНy5wovzb4  # Ex: 123456789:ABCdefGHIjklMNOPqrsTUVwxyz
TELEGRAM_CHAT_ID =  1020395922# Ex: 123456

# Intervalo de checagem (em minutos)
INTERVALO_MINUTOS = 5

# Percentual mínimo de variação para alerta (ex: 1.5 = 1,5%)
VARIACAO_ALERTA = 1.5

# ============================================
# 🔍 FUNÇÕES PRINCIPAIS
# ============================================

def get_btc_price():
    """Consulta o preço atual do Bitcoin em USD pela API do CoinGecko"""
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": "bitcoin", "vs_currencies": "usd"}
    data = requests.get(url, params=params).json()
    return data["bitcoin"]["usd"]

def send_telegram_message(msg):
    """Envia mensagem no Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "text": msg})

def calcular_tendencia(df):
    """Calcula médias móveis e retorna a tendência"""
    df["SMA_20"] = ta.trend.sma_indicator(df["close"], window=20)
    df["SMA_50"] = ta.trend.sma_indicator(df["close"], window=50)

    if df["SMA_20"].iloc[-1] > df["SMA_50"].iloc[-1]:
        return "📈 Tendência de alta"
    else:
        return "📉 Tendência de baixa"

def monitor_btc():
    """Loop principal: coleta preço, analisa e envia alertas"""
    historico = pd.DataFrame(columns=["time", "close"])
    ultimo_preco = None

    while True:
        try:
            preco = get_btc_price()
            agora = datetime.now()
            historico.loc[len(historico)] = [agora, preco]
            print(f"{agora:%H:%M:%S} - BTC: ${preco}")

            # só calcula tendência se já tiver histórico suficiente
            tendencia = ""
            if len(historico) > 50:
                tendencia = calcular_tendencia(historico)
                print(tendencia)

            # verifica variação desde a última leitura
            if ultimo_preco:
                variacao = ((preco - ultimo_preco) / ultimo_preco) * 100
                if abs(variacao) > VARIACAO_ALERTA:
                    msg = (
                        f"🚨 Bitcoin variou {variacao:.2f}% desde a última leitura\n"
                        f"💰 Preço atual: ${preco:,.2f}\n"
                        f"{tendencia}"
                    )
                    send_telegram_message(msg)

            ultimo_preco = preco
            time.sleep(INTERVALO_MINUTOS * 60)

        except Exception as e:
            print(f"⚠️ Erro: {e}")
            time.sleep(60)  # espera 1 min antes de tentar de novo

# ============================================
# ▶️ EXECUÇÃO
# ============================================

if __name__ == "__main__":
    send_telegram_message("🤖 Bot de monitoramento do Bitcoin iniciado!")
    monitor_btc()
