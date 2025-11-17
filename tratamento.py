import pandas as pd

def tratamento_planilha_dimensao(planilha, opcao):
    planilha = planilha.copy()
    
    planilha.drop(["Unnamed: 0", "Unnamed: 1"], axis=1, inplace=True)
    planilha.dropna(how="all", inplace=True)
    planilha = planilha.iloc[2:]
    planilha.columns = ["Medidas", "Total Mavil", "Dimensão 1", "Dimensão 2", "Dimensão 3"]
    planilha.set_index("Medidas", inplace=True)
    
    planilhas = []
    
    planilha_mavil_ubsa = planilha.iloc[0:15].copy()
    planilha_mavil_ubsb = planilha.iloc[15:30].copy()
    planilha_mavil_total = planilha.iloc[30:45].copy()
    
    planilhas.append(planilha_mavil_ubsa)
    planilhas.append(planilha_mavil_ubsb)
    planilhas.append(planilha_mavil_total)
    
    dicionario = {"UBSA": 0, "UBSB": 1, "Total": 2}
    
    def limpar_transposto(df_input):
        df_t = df_input.transpose()
        df_t.columns = df_t.columns.str.strip()
        return df_t

    try:
        if opcao in dicionario:
            planilha_escolhida = planilhas[dicionario[opcao]]
            return limpar_transposto(planilha_escolhida)
        else:
            return [limpar_transposto(p) for p in planilhas]
    except:
        return [limpar_transposto(p) for p in planilhas]

def tratamento_planilha_dimensao_criterio(planilha_criterio, planilha_dimensao_input, opcao):
    planilha_criterio = planilha_criterio.copy()
    planilha_dimensao = planilha_dimensao_input.copy()
    
    planilha_criterio.drop(["Unnamed: 0", "Unnamed: 1"], axis=1, inplace=True)
    planilha_criterio.dropna(how="all", inplace=True)
    
    colunas = list(planilha_criterio.columns)
    planilha_criterio.drop(colunas[13:], axis=1, inplace=True)
    
    labels = planilha_criterio.iloc[0]
    planilha_criterio.columns = labels.values
    planilha_criterio = planilha_criterio.iloc[2:]
    planilha_criterio.set_index("Critérios", inplace=True)
    planilha_criterio.drop(["Variação", " Variação"], axis=0, inplace=True)
    planilha_criterio.rename({"D3/C23": "D3/C2"}, inplace=True, axis=1)
    
    planilha_ubsA = planilha_criterio.iloc[0:14].copy()
    planilha_ubsB = planilha_criterio.iloc[14:28].copy()
    
    planilhas = [planilha_ubsA, planilha_ubsB]
    
    dicionario = {"UBSA": 0, "UBSB": 1}
    
    planilha_escolhida = planilhas[dicionario[opcao]]
    
    planilha_escolhida_dimensoes = [
        planilha_escolhida.iloc[:, 0].copy(),
        planilha_escolhida.iloc[:, 1:6].copy(),
        planilha_escolhida.iloc[:, 6:].copy()
    ]
    
    if "Total Mavil" in planilha_dimensao.index:
        planilha_dimensao = planilha_dimensao.drop("Total Mavil", axis=0)
    
    if "Soma" in planilha_dimensao.columns and "Percentual" in planilha_dimensao.columns:
        planilha_dimensao = planilha_dimensao[["Soma", "Percentual"]].reset_index(names="Dimensão")
    else:
        planilha_dimensao = planilha_dimensao.reset_index(names="Dimensão")

    return planilha_escolhida_dimensoes, planilha_dimensao