import pandas as pd
import panel as pn
import altair as alt
import io
import traceback
import tratamento  # Importa o arquivo tratamento.py
import graficos    # Importa o arquivo graficos.py

pn.extension('vega')

# --- CARREGAMENTO E EXECUÇÃO ---

nomeArquivo = "cope Mavil_pontos_Dourados (1).ods"

try:
    planilha_dimensao_df = pd.read_excel(nomeArquivo, sheet_name="Planilha1",)
    planilha_criterio_df = pd.read_excel(nomeArquivo, sheet_name="Planilha2",)
    dados_dimensao_json = planilha_dimensao_df.to_json(orient='split')
    dados_criterio_json = planilha_criterio_df.to_json(orient='split')
except Exception as e:
    print(f"Erro ao ler arquivo Excel: {e}")
    exit()

# --- 1. TOPO (Estático) ---
planilha1 = pd.read_json(io.StringIO(dados_dimensao_json), orient='split')
lista_planilhas = tratamento.tratamento_planilha_dimensao(planilha1, None)

df_ubsa_topo = lista_planilhas[0].copy()
df_ubsb_topo = lista_planilhas[1].copy()
df_total_topo = lista_planilhas[2].copy()

g1 = graficos.grafico_barra_individual(df_ubsa_topo, titulo_grafico="UBS A", mostrar_titulo_y=True)
g2 = graficos.grafico_barra_individual(df_ubsb_topo, titulo_grafico="UBS B", mostrar_titulo_y=False)
g3 = graficos.grafico_barra_individual(df_total_topo, titulo_grafico="Total", mostrar_titulo_y=False)

grafico_topo_unificado = alt.hconcat(g1, g2, g3).resolve_scale(
    color='shared'
).configure_axis(
    grid=True
).configure_view(
    strokeWidth=0
)

# --- 2. RODAPÉ (Estático) ---
df_ubsa_comp = lista_planilhas[0].copy()
df_ubsb_comp = lista_planilhas[1].copy()
df_total_comp = lista_planilhas[2].copy()

chart_teste = graficos.grafico_agrupado(df_ubsa_comp, df_ubsb_comp, df_total_comp)

# --- WIDGETS ---
selector_criterio = pn.widgets.RadioBoxGroup(
    name='Selecione a Unidade (Critério)', 
    options=["UBSA", "UBSB"], 
    value='UBSA'
)

# --- REATIVIDADE ---
@pn.depends(selector_criterio.param.value)
def exibir_grafico_criterio(ubs_selection):
    try:
        planilha_criterio = pd.read_json(io.StringIO(dados_criterio_json), orient='split')
        planilha_dimensao_criterio = pd.read_json(io.StringIO(dados_dimensao_json), orient='split')
        
        planilha_tratada_dimensao_criterio = tratamento.tratamento_planilha_dimensao(planilha_dimensao_criterio, ubs_selection)
        
        planilha_tratada_criterio, planilha_tratada_dimensao = tratamento.tratamento_planilha_dimensao_criterio(
            planilha_criterio, 
            planilha_tratada_dimensao_criterio, 
            ubs_selection
        )
        
        chart_criterio = graficos.grafico_barra_dimensao_criterio(planilha_tratada_criterio, planilha_tratada_dimensao)
        return pn.pane.Vega(chart_criterio)
    except Exception as e:
        return pn.pane.Alert(f"Erro ao gerar gráfico de critério: {e}\n{traceback.format_exc()}", alert_type='danger')
    
# --- LAYOUT ---
dashboard = pn.Column( 
    pn.pane.Markdown("# Resultado (Manguinhos) — Dimensões MAVIL", align="center"),
    pn.pane.Markdown(
        "O gráfico abaixo apresenta os percentuais obtidos por dimensão, destacando visualmente os níveis de desempenho.",
        align="center"),
    pn.Spacer(height=20),
    
    pn.pane.Markdown("## Visualização por Dimensão", align='center'),
    pn.Row(
        pn.pane.Vega(grafico_topo_unificado),
        align='center'
    ),
    
    pn.Spacer(height=40),
    
    pn.pane.Markdown("## Visualização por Critério", align='center'),
    pn.Row(selector_criterio, align='center'),
    pn.Row(exibir_grafico_criterio, align='center'),
    
    pn.Spacer(height=40),
    
    pn.pane.Markdown("## Comparativo entre duas Unidades", align='center'),
    pn.Row(chart_teste, align='center'),
    
    sizing_mode="stretch_width"
)

print("Gerando o arquivo HTML")
dashboard.save("./panel_dashboard.html", embed=True)
print("\nArquivo 'panel_dashboard.html' gerado com sucesso!")