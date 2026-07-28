import time
import httpx
import json
import threading
from contextlib import asynccontextmanager
from fastapi import FastAPI
from datetime import datetime
print('a')




tax_acq = 60   # Intervalo desejado (segundos)

dados_atuais = {
            'Parametros CC': {
                'Potencia CC (W)': 0,
                'Tensao CC (V)': 0,
                'Tensao da bateria (V)': 0,
                'Corrente de carga da bateria (A)': 0,
                'Energia descarregada da bateria no Dia (kWh)': 0,
            },
            'Energia e Geracao': {
                'Energia gerada no dia (kWh)': 0,
                'Capacidade total instalada (kW)': 0,
                'Energia descarregada hoje para a carga (kWh)': 0,
            },
            'Parametros CA': {
                'P_total_out (W)': 0,
                'Vout (V)': 0,
                'Fout (Hz)': 0,
                'Pout (W)': 0,
                'Sout (VA)': 0,
                'Iout (A)': 0,
                'Percent_carga': 0,
            },
            'Temperatura e monitoramento interno': {
                'Temperatura Interna do inversor (°C)': 0,
                'Temperatura do estágio DC-DC (°C)': 0,
                'Temperatura do circuito Buck1 (°C)': 0,
                'Temperatura do circuito Buck2 (°C)': 0,
            },
            'Informações gerais': {
                'Data': ""
            }
        }

def buscar_growatt_loop():

    global dados_atuais

    # Configurações de acesso
    Url = "https://openapi.growatt.com/v1/device/storage/storage_last_data"
    token = "875t61w642p3rk9b781w98kf09435e56"
    Device_sn = "JNK1CHX09B"

    header = {
        'token': token,
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json"
    }

    
    payload = {'storage_sn': Device_sn}

    with httpx.Client() as client:

        while True:


            requisicoes_feitas = 0
            meu_timeout = httpx.Timeout(10.0)
            timestamp_inicio = datetime.now().strftime("%Y%m%d_%H%M%S")


            tempo_inicio_total = time.time()

            try:
                inicio_ciclo = time.time()
                response = client.post(Url, headers=header, data=payload, timeout=meu_timeout)
                response.raise_for_status()
                Arduino = response.json()

                if Arduino.get('error_msg') == '':
                    d = Arduino['data']

                    # Parâmetros CC
                    dados_atuais['Parametros CC']['Potencia CC (W)'] = d.get('ppv', 0)
                    dados_atuais['Parametros CC']['Tensao CC (V)'] = d.get('vpv', 0)
                    dados_atuais['Parametros CC']['Tensao da bateria (V)'] = d.get('vBat', 0)
                    dados_atuais['Parametros CC']['Corrente de carga da bateria (A)'] = d.get('chgCurr', 0)
                    dados_atuais['Parametros CC']['Energia descarregada da bateria no Dia (kWh)'] = d.get('eBatDisChargeToday', 0)

                    # Energia e Geração
                    dados_atuais['Energia e Geracao']['Energia gerada no dia (kWh)'] = d.get('etoday', 0)
                    dados_atuais['Energia e Geracao']['Capacidade total instalada (kW)'] = d.get('capacity', 0)
                    dados_atuais['Energia e Geracao']['Energia descarregada hoje para a carga (kWh)'] = d.get('eopDischrToday', 0)

                    # Parametros CA
                    dados_atuais['Parametros CA']['P_total_out (W)'] = d.get('sysOut', 0)
                    dados_atuais['Parametros CA']['Vout (V)'] = d.get('outPutVolt', 0)
                    dados_atuais['Parametros CA']['Fout (Hz)'] = d.get('freqOutPut', 0)
                    dados_atuais['Parametros CA']['Pout (W)'] = d.get('outPutPower', 0)
                    dados_atuais['Parametros CA']['Sout (VA)'] = d.get('rateVA', 0)
                    dados_atuais['Parametros CA']['Iout (A)'] = d.get('outPutcurrent', 0)
                    dados_atuais['Parametros CA']['Percent_carga'] = d.get('loadPercent', 0)

                    # Temperaturas
                    dados_atuais['Temperatura e monitoramento interno']['Temperatura Interna do inversor (°C)'] = d.get('invTemperature', 0)
                    dados_atuais['Temperatura e monitoramento interno']['Temperatura do estágio DC-DC (°C)'] = d.get('dcDcTemperature', 0)
                    dados_atuais['Temperatura e monitoramento interno']['Temperatura do circuito Buck1 (°C)'] = d.get('buck1_NTCTemperature', 0)
                    dados_atuais['Temperatura e monitoramento interno']['Temperatura do circuito Buck2 (°C)'] = d.get('buck2_NTCTemperature', 0)

                    # Informações gerais
                    dados_atuais['Informacoes gerais']['Data'] = d.get('time', '')

                    
                    calendar_time = d.get('calendar', {}).get('time', {})

                   
                    if calendar_time:
                        h = calendar_time.get('hours', 0)
                        m = calendar_time.get('minutes', 0)
                        s = calendar_time.get('seconds', 0)
                    else:
                        h, m, s = 0, 0, 0

                    
                    horario_formatado = f"{h:02d}:{m:02d}:{s:02d}"

                    
                    dados_atuais['Informacoes gerais']['Data'] = d.get('time', '')
                    dados_atuais['Informacoes gerais']['Horas'] = h
                    dados_atuais['Informacoes gerais']['Minutos'] = m
                    dados_atuais['Informacoes gerais']['Segundos'] = s
                    dados_atuais['Informacoes gerais']['Horario_Formatado'] = horario_formatado

                    #nome_arquivo = fr"C:\Users\boave\OneDrive\Desktop\Pasta Pessoal - Boaventura Filho\Estagio\H2V\Projeto\Comunicação\Saída\dados_inversor_Atual.json"

                    #with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
                    #    json.dump(dados_atuais, arquivo, indent=4, ensure_ascii=False)

                    print("Amostra coletada com sucesso!")
                    print(dados_atuais)


                else:
                    print(f"Erro da API Growatt: {Arduino.get('error_msg')}")
                    #break

            except httpx.HTTPStatusError as e:
                print(f"Erro HTTP {e.response.status_code}")
                break
            except Exception as e:
                print(f"Erro na requisição: {e}")
                break

            tempo_processamento = time.time() - inicio_ciclo
            tempo_para_dormir = tax_acq - tempo_processamento

            if tempo_para_dormir > 0:
                time.sleep(tempo_para_dormir)
                

app = FastAPI()


# Definindo o gerenciador de vida útil (lifespan) da aplicação
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- CÓDIGO EXECUTADO AO LIGAR A API ---
    thread_growatt = threading.Thread(target=buscar_growatt_loop, daemon=True)
    thread_growatt.start()
    
    yield  # Ponto onde a aplicação fica rodando e recebendo requisições
    
    # --- CÓDIGO EXECUTADO AO DESLIGAR A API (Opcional) ---
    # Se precisar fechar conexões no futuro, coloca aqui.

# Passa o lifespan como parâmetro na criação do app
app = FastAPI(lifespan=lifespan)

@app.get("/")
def home():
    return dados_atuais

# Rota para o ESP32 pegar os dados
@app.get('/dados.json')
def entregar_json():
    return dados_atuais
