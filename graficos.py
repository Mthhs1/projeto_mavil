import altair as alt
import pandas as pd

def grafico_barra_individual(planilha, titulo_grafico="", mostrar_titulo_y=True):
    df = planilha.copy()
    
    cols_numericas = ["Soma", "Percentual", "Máximo possível"]
    for col in cols_numericas:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    if "Dimensão" not in df.columns:
        df = df.reset_index(names="Dimensão")
        
    ordem_barras = ["Total Mavil", "Dimensão 1", "Dimensão 2", "Dimensão 3"]
    
    titulo_y = "Valor" if mostrar_titulo_y else None
    
    legenda_config = alt.Legend(title="Atingimento", format='.0%')

    chart_maximo = alt.Chart(df).mark_bar(
        cornerRadius=5, size=50
    ).encode(
        x=alt.X('Dimensão:N', title=None, axis=alt.Axis(labelAngle=0), sort=ordem_barras), 
        y=alt.Y('Máximo possível:Q', 
                title=titulo_y,
                stack='normalize', 
                axis=alt.Axis(values=[0, 0.25, 0.5, 0.75, 1], format='%')
        ),
        color=alt.value('#e0e0e0'),
        tooltip=[alt.Tooltip('Dimensão'), alt.Tooltip('Máximo possível', title='Máximo', format='.0f')]
    )
    
    chart_soma = alt.Chart(df).mark_bar(
        cornerRadius=5, size=50
    ).encode(
        x=alt.X('Dimensão:N', axis=alt.Axis(tickCount=2), sort=ordem_barras),
        y=alt.Y('Percentual:Q', axis=alt.Axis(values=[0, 0.25, 0.5, 0.75, 1])), 
        color=alt.Color('Percentual:Q', 
                        title='Atingimento', 
                        scale=alt.Scale(scheme='viridis', domain=[0, 1]), 
                        legend=legenda_config), 
        tooltip=[alt.Tooltip('Dimensão'), alt.Tooltip('Soma', format='.0f'), alt.Tooltip('Percentual', format='.1%')]
    ).properties(
        width=alt.Step(80), 
        title=titulo_grafico
    )
    
    return (chart_maximo + chart_soma)

def grafico_barra_dimensao_criterio(planilha_criterio, planilha_dimensao):
    
    def grafico_barra_interno(planilha_interna, dimensao, valor_total_dimensao):
        planilha_interna = planilha_interna.copy()
        
        dimensao_nome = f"Dimensão {dimensao}"
        nome_total = f"Total Dimensão {dimensao}"
        
        titulo_y = "Valor" if dimensao == 1 else None
        
        if dimensao == 1:
            planilha_interna = planilha_interna.to_frame().transpose()
        else:
            planilha_interna = planilha_interna.transpose()

        planilha_interna.columns = planilha_interna.columns.str.strip()

        try:
            planilha_interna.index = [x[1] for x in planilha_interna.index.str.split("/")]
        except:
            pass 
            
        planilha_interna = planilha_interna.reset_index(names="Critério")
        
        linha_total = pd.DataFrame({
            "Critério": [nome_total],
            "Percentual": [valor_total_dimensao],
            "Soma": [0], 
            "Máximo possível": [1.0]
        })
        
        planilha_interna = pd.concat([linha_total, planilha_interna], ignore_index=True)
        
        cols_check = ["Soma", "Percentual", "Máximo possível"]
        for c in cols_check:
            if c in planilha_interna.columns:
                planilha_interna[c] = pd.to_numeric(planilha_interna[c], errors='coerce').fillna(0)
        
        planilha_interna_soma = planilha_interna[["Critério", "Soma", "Percentual"]].copy()
        planilha_interna_máximo = planilha_interna[["Critério", "Máximo possível"]].copy()
        
        limite = 0.0001
        
        planilha_interna_soma["Aviso"] = planilha_interna_soma.apply(
            lambda row: 'Nenhum' if row['Critério'] == nome_total else ('Atenção: Abaixo do percentil!' if row['Percentual'] < limite else 'Nenhum'),
            axis=1
        )
        
        ordem_eixo_x = list(planilha_interna_soma['Critério'])
        
        legenda_config = alt.Legend(title="Atingimento", format='.0%')

        chart_maximo = alt.Chart(planilha_interna_máximo).mark_bar(
            cornerRadius=5, size=50
        ).encode(
            x=alt.X('Critério:N', title=dimensao_nome, axis=alt.Axis(labelAngle=0), sort=ordem_eixo_x),
            y=alt.Y('Máximo possível:Q', 
                    title=titulo_y, 
                    stack='normalize', 
                    axis=alt.Axis(values=[0, 0.25, 0.5, 0.75, 1], format='%')), 
            color=alt.value('#e0e0e0'),
            tooltip=[alt.Tooltip('Critério'), alt.Tooltip('Máximo possível', title='Máximo Possível', format='.0f')]
        )
        
        chart_soma = alt.Chart(planilha_interna_soma).mark_bar(
            cornerRadius=5, size=50
        ).encode(
            x=alt.X('Critério:N', sort=ordem_eixo_x),
            y=alt.Y('Percentual:Q', axis=alt.Axis(values=[0, 0.25, 0.5, 0.75, 1])),
            color=alt.Color('Percentual:Q', scale=alt.Scale(scheme='viridis', domain=[0, 1]), legend=legenda_config),
            tooltip=[
                alt.Tooltip('Critério'), 
                alt.Tooltip('Soma', format='.0f'), 
                alt.Tooltip('Percentual', format='.1%'),
                alt.Tooltip("Aviso")
            ]
        ).properties(width=400)
        
        return (chart_maximo + chart_soma)
    
    graficos = []
    df_dimensao_temp = planilha_dimensao.copy()
    
    if "Dimensão" in df_dimensao_temp.columns:
        df_dimensao_temp.set_index("Dimensão", inplace=True)
    
    total_itens = len(planilha_criterio)
    
    for i in range(total_itens):
        try:
            chave = f"Dimensão {i+1}"
            if chave in df_dimensao_temp.index:
                valor_total = df_dimensao_temp.loc[chave, "Percentual"]
            else:
                valor_total = 0
        except:
            valor_total = 0
        
        grafico = grafico_barra_interno(planilha_criterio[i], i+1, valor_total)
        graficos.append(grafico)
        
    final = alt.hconcat(*graficos).resolve_scale(
        color='shared'
    ).properties(
        title='Atingimento por Dimensão (Primeira barra indica o Total da Dimensão)'
    ).configure_axis(
        grid=True 
    ).configure_view(
        strokeWidth=0 
    )
    
    return final

def grafico_agrupado(planilha_dimensao_ubsa, planilha_dimensao_ubsb, planilha_dimensao_total):
    
    if "Dimensão" not in planilha_dimensao_ubsa.columns:
        planilha_dimensao_ubsa = planilha_dimensao_ubsa.reset_index(names="Dimensão")
        
    if "Dimensão" not in planilha_dimensao_ubsb.columns:
        planilha_dimensao_ubsb = planilha_dimensao_ubsb.reset_index(names="Dimensão")
        
    if "Dimensão" not in planilha_dimensao_total.columns:
        planilha_dimensao_total = planilha_dimensao_total.reset_index(names="Dimensão")

    planilha_dimensao_ubsa.insert(loc=0, column='UBS', value="UBS A")
    planilha_dimensao_ubsb.insert(loc=0, column='UBS', value="UBS B")
    
    planilha_concat = pd.concat((planilha_dimensao_ubsa, planilha_dimensao_ubsb))
    planilha_final = planilha_concat 
    
    for col in ["Máximo possível", "Percentual", "Soma"]:
        if col in planilha_final.columns:
            planilha_final[col] = pd.to_numeric(planilha_final[col], errors='coerce').fillna(0)

    largura_barra = 40 
    
    base = alt.Chart(planilha_final).encode(
        x=alt.X('Dimensão:N', 
                axis=alt.Axis(title='Dimensão', labelAngle=0), 
                scale=alt.Scale(padding=0.4) 
        ),
        xOffset=alt.XOffset('UBS:N'), 
        tooltip=[alt.Tooltip('Dimensão'), alt.Tooltip('UBS'), alt.Tooltip('Percentual', format='.1%')]
    )

    chart_maximo = base.mark_bar(
        cornerRadius=5, 
        size=largura_barra
    ).encode(
        y=alt.Y('Máximo possível:Q', title='Valor', stack='normalize', axis=alt.Axis(format='%')),
        color=alt.value('#e0e0e0')
    )
    
    chart_soma = base.mark_bar(
        cornerRadius=5,
        size=largura_barra
    ).encode(
        y=alt.Y('Percentual:Q'),
        color=alt.Color('Percentual:Q', 
                        title='Atingimento', 
                        scale=alt.Scale(scheme='viridis', domain=[0, 1]), 
                        legend=alt.Legend(format='.0%'))
    )
    
    chart_final = (chart_maximo + chart_soma).properties(
        width=600 
    ).configure_view(
        stroke=None 
    )

    return chart_final