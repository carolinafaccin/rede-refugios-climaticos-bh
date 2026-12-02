"""Escreve as saídas finais e o dicionário de dados.

Consome: a seleção final e o índice por hexágono.
Produz:  um GeoPackage com as camadas do produto, numeradas na ordem do
         método, com a descrição de cada coluna gravada no próprio arquivo
         (ADR-0041), e o dicionário de dados em xlsx, com as abas camadas,
         dicionario, fontes e metadados.
Rodar:   python -m src.pipeline <cidade> --only saida
"""

from __future__ import annotations

import geopandas as gpd

# Descrição e unidade de cada coluna que vai para o GeoPackage. Coluna sem
# entrada aqui falha na escrita, para o dicionário nunca ficar incompleto.
DICIONARIO = {
    "h3_id": ("Identificador da célula H3 resolução 9", ""),
    "moradores": ("Moradores na célula, Censo 2022 por interpolação dasimétrica dos setores (com casas decimais, como a seleção usa)", "pessoas"),
    "qtd_dom": ("Domicílios na célula, Censo 2022", "domicílios"),
    "calor": ("Ilha de calor: temperatura de superfície média de setembro a abril, 2014 a 2024, Landsat 8/9", "°C"),
    "vulnerabilidade": ("Vulnerabilidade: média do IQVU-BH invertido e do saneamento inadequado do Censo 2022", "0 a 1"),
    "arborizacao": ("Cobertura vegetal: NDVI (peso 1), fração com vegetação na classificação da SMPU, árvores do inventário arbóreo e plantios do Arvorômetro (peso 0,5 cada)", "0 a 1"),
    "distancia_resfriamento": ("Caminhada até a área verde pública, área protegida ou refúgio existente mais próximo", "m"),
    "densidade": ("Densidade e fluxo: moradores, comércio de rua, linhas de ônibus e centralidades", "0 a 1"),
    "equipamentos": ("Equipamentos institucionais da lista da GCLIM na célula", "contagem"),
    "norm_calor": ("Ilha de calor normalizada, como entra no índice (mais quente, mais perto de 1)", "0 a 1"),
    "norm_vulnerabilidade": ("Vulnerabilidade normalizada, como entra no índice", "0 a 1"),
    "norm_arborizacao": ("Cobertura vegetal normalizada e invertida, como entra no índice (menos verde, mais perto de 1)", "0 a 1"),
    "norm_distancia_resfriamento": ("Distância ao resfriamento normalizada, saturada em 800 m, como entra no índice", "0 a 1"),
    "norm_densidade": ("Densidade e fluxo normalizada, como entra no índice", "0 a 1"),
    "norm_equipamentos": ("Equipamentos normalizados, como entra no índice", "0 a 1"),
    "ipr": ("Índice de Prioridade Territorial da célula: soma ponderada dos seis critérios normalizados", "0 a 1"),
    "nivel": ("Nível da escala de sete da metodologia, de 1 (I) a 7 (VII); V a VII são elegíveis", "1 a 7"),
    "expo_situacao_de_rua": ("Componente da exposição: abordagens de pessoas em situação de rua por km² (SMASDH, jan a jul de 2026)", "0 a 1"),
    "expo_centralidades": ("Componente da exposição: fração da célula em centralidade regional, local ou do Programa Perto de Casa", "0 a 1"),
    "expo_fluxo": ("Componente da exposição: comércio de rua e linhas de ônibus", "0 a 1"),
    "expo_galpoes": ("Componente da exposição: proximidade a galpão de reciclagem, 1 junto ao galpão e 0 a 800 m ou mais", "0 a 1"),
    "origem": ("De onde veio o local candidato: ponto ou estação de ônibus, parque, praça, equipamento institucional ou interseção de vias", ""),
    "declividade_pct": ("Declividade do trecho de logradouro mais próximo", "%"),
    "dist_resfriamento_ponto_m": ("Distância à área verde pública, área protegida ou refúgio existente mais próximo", "m"),
    "dist_rede_agua_m": ("Distância à rede de água mais próxima", "m"),
    "dist_rede_eletrica_m": ("Distância à rede elétrica mais próxima", "m"),
    "em_area_de_risco": ("Local em área de risco de escorregamento ou inundação", "verdadeiro ou falso"),
    "passa_declividade": ("Passa no filtro de declividade máxima (8%)", "verdadeiro ou falso"),
    "passa_rede_agua": ("Passa no filtro de distância máxima à rede de água (100 m)", "verdadeiro ou falso"),
    "passa_rede_eletrica": ("Passa no filtro de distância máxima à rede elétrica (50 m)", "verdadeiro ou falso"),
    "passa_risco": ("Passa no filtro de área de risco (fora dela)", "verdadeiro ou falso"),
    "elegivel": ("Passa em todos os filtros físicos; os candidatos já estão só em células de nível V a VII", "verdadeiro ou falso"),
    "tipologia": ("Tipologia recomendada: Urbano, Verde ou Institucional", ""),
    "fase": ("Fase da seleção: 1 urbanos da meta, 2 verdes e institucionais até 80% de cobertura, 4 verdes e institucionais que ainda caberiam (fora da rede proposta)", ""),
    "ordem": ("Posição na ordem de seleção, de 1 ao total de áreas", ""),
    "regional": ("Regional administrativa da PBH", ""),
    "requer_validacao_comunitaria": ("Local em vila, favela ou ocupação, onde a priorização é preliminar até a escuta comunitária", "verdadeiro ou falso"),
    "vistoria_agua": ("Vistoria do BH Verde: presença de água (lago, curso d'água, córrego); vazio se a área não foi vistoriada", "1 sim, 0 não"),
    "vistoria_invasao": ("Vistoria do BH Verde: risco de invasão; vazio se a área não foi vistoriada", "1 sim, 0 não"),
    "vistoria_situacao_de_rua": ("Vistoria do BH Verde: presença de pessoas em situação de vulnerabilidade social; vazio se a área não foi vistoriada", "1 sim, 0 não"),
    "vistoria_depredacao": ("Vistoria do BH Verde: sinais de depredação; vazio se a área não foi vistoriada", "1 sim, 0 não"),
    "percurso_m": ("Caminhada que define o polígono: área de busca (onde procurar o local exato, 300 m) ou área de influência (quem o refúgio atende: 800 m para todas as tipologias)", "m"),
    "id_candidato": ("Número do local candidato, o mesmo em todas as camadas e tabelas", ""),
    "bairro": ("Bairro oficial da PBH onde fica a área", ""),
    "latitude": ("Latitude do ponto, WGS 84", "graus"),
    "longitude": ("Longitude do ponto, WGS 84", "graus"),
    "google_maps": ("Link do ponto no Google Maps, com o Street View", ""),
    "cobertura_acumulada_pct": ("Moradores cobertos pela rede até esta área, na ordem de seleção, em percentual dos moradores da cidade", "%"),
    "disputa_selecao": ("Entra na seleção da rede: o elegível de maior IPR do hexágono para cada tipologia; os demais elegíveis são vizinhos dele e ficam de fora", "verdadeiro ou falso"),
    "ordem_disputa": ("Ordem em que a seleção percorre os candidatos da disputa (maior índice primeiro); decide os empates exatos", ""),
    "excluir": ("Coluna para o recálculo da rede: mude para 1 o local que a prefeitura descartou e rode recalcular_rede.py", "0 ou 1"),
    "exposicao": ("Exposição: média ponderada dos quatro componentes (galpões com peso 0,5); a seleção pesa os moradores por 1 + exposição", "0 a 1"),
    "demanda": ("Demanda que a seleção maximiza: moradores × (1 + exposição)", "pessoas ponderadas"),
    "id_vizinho": ("Outro local candidato a até 800 m de caminhada do id_candidato", ""),
    "caminhada_m": ("Caminhada pela rede de ruas entre o local candidato e o centro do hexágono (3_cobertura) ou o outro candidato (3_vizinhos)", "m"),
    "vulnerabilidade_iqvu": ("Subcomponente da vulnerabilidade: IQVU-BH 2016 (série nova) da Unidade de Planejamento; quanto maior, melhor a qualidade de vida, e o critério usa o inverso", "0 a 1"),
    "vulnerabilidade_saneamento_pct": ("Subcomponente da vulnerabilidade: domicílios com esgoto fora da rede geral, água fora da rede geral ou lixo sem coleta, Censo 2022 (variáveis na aba fontes)", "% dos domicílios"),
    "arborizacao_ndvi": ("Subcomponente da cobertura vegetal: NDVI médio, Landsat 8/9", "-1 a 1"),
    "arborizacao_area_vegetada": ("Subcomponente da cobertura vegetal: fração da célula com vegetação na classificação da SMPU, ponderada pela classe", "0 a 1"),
    "arborizacao_arvores_km2": ("Subcomponente da cobertura vegetal: árvores vivas do inventário arbóreo da PBH por km²", "árvores por km²"),
    "arborizacao_plantios_km2": ("Subcomponente da cobertura vegetal: mudas plantadas pelo Arvorômetro por km²", "plantios por km²"),
    "densidade_moradores_km2": ("Subcomponente da densidade: moradores por km², Censo 2022", "pessoas por km²"),
    "densidade_comercio": ("Subcomponente da densidade: estabelecimentos de comércio de rua na célula, sem MEI", "contagem"),
    "densidade_linhas_onibus": ("Subcomponente da densidade: linhas de ônibus distintas que cruzam a célula", "contagem"),
    "densidade_centralidades": ("Subcomponente da densidade: fração da célula em centralidade regional, local ou do Programa Perto de Casa", "0 a 1"),
}

# Camadas do GeoPackage, na ordem do método (ADR-0041). O número na frente do
# nome agrupa as camadas no QGIS, que lista em ordem alfabética: 1 é o
# resultado, 2 o índice e 3 o que o recálculo da rede usa. Cada
# camada leva só as colunas do seu passo; as que faltarem na origem ficam de
# fora sem erro.
COLUNAS_AREA = [
    "ordem", "fase", "tipologia", "regional", "bairro", "nivel", "ipr", "origem",
    "cobertura_acumulada_pct", "requer_validacao_comunitaria", "vistoria_agua", "vistoria_invasao",
    "vistoria_situacao_de_rua", "vistoria_depredacao", "declividade_pct", "dist_resfriamento_ponto_m",
    "dist_rede_agua_m", "dist_rede_eletrica_m", "latitude", "longitude", "google_maps", "h3_id", "id_candidato",
]
CRITERIOS = ["calor", "vulnerabilidade", "arborizacao", "distancia_resfriamento", "densidade", "equipamentos"]

# nome no GeoPackage: (chave em `escrever`, grupo, colunas ou None para todas, conteúdo, uso)
CAMADAS = {
    "1_areas_prioritarias": ("areas_prioritarias", "Resultados", COLUNAS_AREA,
        "As áreas prioritárias da rede proposta, um ponto por área, na ordem de seleção (fases 1 e 2)",
        "Ver e conferir a rede; abrir cada área no Google Maps"),
    "1_area_de_busca": ("area_de_busca", "Resultados", ["ordem", "tipologia", "regional", "percurso_m"],
        "Polígono de 300 m de caminhada em volta de cada área, onde procurar o local exato na vistoria",
        "Vistoria em campo"),
    "1_area_de_influencia": ("area_de_influencia", "Resultados", ["ordem", "tipologia", "regional", "percurso_m"],
        "Polígono dos 800 m de caminhada que cada área atende",
        "Ver quem cada refúgio atende"),
    "1_areas_potenciais": ("areas_potenciais", "Resultados", COLUNAS_AREA,
        "Verdes e institucionais que ainda caberiam depois da meta de 80% (fase 4), fora da rede proposta",
        "Alternativas para adaptar, se a prefeitura quiser ir além da meta"),
    "2_indice_h3": ("indice_h3", "Índice", ["h3_id", *CRITERIOS, *[f"norm_{c}" for c in CRITERIOS], "ipr", "nivel"],
        "Índice de Prioridade Territorial por hexágono: os seis critérios, brutos e normalizados, o índice e o nível",
        "Mapear os critérios; recalcular o índice com outros pesos na calculadora de campos"),
    "2_subcomponentes_h3": ("subcomponentes_h3", "Índice", None,
        "Os subcomponentes da vulnerabilidade, da cobertura vegetal e da densidade, nas unidades de origem",
        "Ver o que pesa em cada critério composto; não entram em nenhuma conta"),
    "3_candidatos": ("candidatos", "Para recalcular a rede", [
        "id_candidato", "origem", "h3_id", "regional", "ipr", "nivel", "declividade_pct", "dist_resfriamento_ponto_m",
        "dist_rede_agua_m", "dist_rede_eletrica_m", "em_area_de_risco", "passa_declividade", "passa_rede_agua",
        "passa_rede_eletrica", "passa_risco", "elegivel", "tipologia", "disputa_selecao", "ordem_disputa", "excluir"],
        "Todos os locais candidatos dos níveis V a VII, com o resultado de cada filtro e a tipologia",
        "Ver por que um local saiu; marcar excluir = 1 para tirar um local e recalcular a rede"),
    "3_demanda_h3": ("demanda_h3", "Para recalcular a rede", [
        "h3_id", "moradores", "expo_situacao_de_rua", "expo_centralidades", "expo_fluxo", "expo_galpoes",
        "exposicao", "demanda"],
        "Moradores, exposição e demanda por hexágono, os números que a seleção soma",
        "Recalcular a rede; ver onde há mais gente a atender"),
    "3_cobertura": ("cobertura", "Para recalcular a rede", ["id_candidato", "h3_id", "caminhada_m"],
        "Tabela sem mapa, lida pelo script: cada local candidato e os hexágonos que ele alcança a até 1 km de caminhada",
        "Usada por recalcular_rede.py no lugar da rede de ruas"),
    "3_vizinhos": ("vizinhos", "Para recalcular a rede", ["id_candidato", "id_vizinho", "caminhada_m"],
        "Tabela sem mapa, lida pelo script: cada local candidato e os outros candidatos a até 800 m de caminhada",
        "Usada por recalcular_rede.py para o espaçamento mínimo entre refúgios"),
}


def camadas_tabela() -> "pd.DataFrame":
    import pandas as pd

    return pd.DataFrame(
        [(n, grupo, conteudo, uso) for n, (_, grupo, _, conteudo, uso) in CAMADAS.items()],
        columns=["camada", "grupo", "conteudo", "uso"])


def _coordenadas_e_bairro(cfg, sel: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Bairro, latitude, longitude e link de mapa, para conferir cada área no olho."""
    t = sel.copy()
    # O nome completo do bairro é TIPO mais NOME: sozinho, `NOME` devolve
    # "Quinta" onde o bairro é "Seção Urbana Quinta".
    bairros = gpd.read_file(cfg.pbh("bairro"), columns=["TIPO", "NOME"]).to_crs(cfg.crs)
    bairros["bairro"] = (bairros["TIPO"].fillna("") + " " + bairros["NOME"].fillna("")).str.strip()
    juncao = gpd.sjoin(sel[["geometry"]], bairros[["bairro", "geometry"]], how="left", predicate="within")
    t["bairro"] = juncao.groupby(level=0)["bairro"].first()
    wgs = sel.to_crs("EPSG:4326").geometry
    t["latitude"] = wgs.y.round(6)
    t["longitude"] = wgs.x.round(6)
    t["google_maps"] = [
        f"https://www.google.com/maps?q={lat},{lon}&layer=c&cbll={lat},{lon}"
        for lat, lon in zip(t["latitude"], t["longitude"])
    ]
    return t


def _dicionario(cfg, camadas: dict) -> list:
    """Grava o xlsx e devolve as linhas (camada, coluna, descrição, unidade)."""
    import pandas as pd

    linhas, faltando = [], []
    for nome, gdf in camadas.items():
        for col in gdf.columns.drop("geometry", errors="ignore"):
            if col not in DICIONARIO:
                faltando.append(f"{nome}.{col}")
                continue
            descricao, unidade = DICIONARIO[col]
            linhas.append({"camada": nome, "coluna": col, "descricao": descricao, "unidade": unidade})
    if faltando:
        raise KeyError(f"colunas sem entrada no DICIONARIO de saida.py: {faltando}")

    camadas_xlsx = camadas_tabela()[lambda d: d["camada"].isin(camadas)]
    fontes = pd.DataFrame(cfg.documentacao_fontes, columns=["uso", "base", "produtor", "periodo", "o_que_entrou"])
    metadados = pd.DataFrame([
        ("Cidade", cfg.cidade["nome"]),
        ("Gerado em", pd.Timestamp.now().strftime("%d/%m/%Y")),
        ("CRS de saída", cfg.crs),
        ("Malha de análise", f"H3 resolução {cfg.h3_res}"),
        ("Arquivo", f"refugios_{cfg.slug}.gpkg"),
    ], columns=["item", "valor"])

    xlsx = cfg.caminho("dicionario_de_dados", ".xlsx")
    abas = {
        "camadas": (camadas_xlsx, [26, 26, 90, 70]),
        "dicionario": (pd.DataFrame(linhas), [26, 32, 110, 20]),
        "fontes": (fontes, [34, 40, 34, 22, 110]),
        "metadados": (metadados, [24, 60]),
    }
    from openpyxl.styles import Alignment

    with pd.ExcelWriter(xlsx, engine="openpyxl") as w:
        for aba, (t, larguras) in abas.items():
            t.to_excel(w, sheet_name=aba, index=False)
            ws = w.sheets[aba]
            for letra, largura in zip("ABCDE", larguras):
                ws.column_dimensions[letra].width = largura
            for linha in ws.iter_rows(min_row=2):
                for celula in linha:
                    celula.alignment = Alignment(wrap_text=True, vertical="top")
            ws.freeze_panes = "A2"
    return linhas


def _descricoes_no_gpkg(gpkg, linhas: list) -> None:
    """Grava a descrição de cada coluna na tabela gpkg_data_columns.

    É a extensão de esquema do GeoPackage: o GDAL lê `description` como
    comentário do campo, e o QGIS mostra esse comentário nas propriedades da
    camada e ao passar o mouse sobre a coluna na tabela de atributos.
    """
    import sqlite3

    con = sqlite3.connect(gpkg)
    try:
        con.execute("""CREATE TABLE IF NOT EXISTS gpkg_data_columns (
            table_name TEXT NOT NULL, column_name TEXT NOT NULL, name TEXT, title TEXT,
            description TEXT, mime_type TEXT, constraint_name TEXT,
            CONSTRAINT pk_gdc PRIMARY KEY (table_name, column_name),
            CONSTRAINT gdc_tn UNIQUE (table_name, name))""")
        con.execute("""CREATE TABLE IF NOT EXISTS gpkg_data_column_constraints (
            constraint_name TEXT NOT NULL, constraint_type TEXT NOT NULL, value TEXT, min NUMERIC,
            min_is_inclusive BOOLEAN, max NUMERIC, max_is_inclusive BOOLEAN, description TEXT,
            CONSTRAINT gdcc_ntv UNIQUE (constraint_name, constraint_type, value))""")
        con.execute("""CREATE TABLE IF NOT EXISTS gpkg_extensions (
            table_name TEXT, column_name TEXT, extension_name TEXT NOT NULL, definition TEXT NOT NULL,
            scope TEXT NOT NULL, CONSTRAINT ge_tce UNIQUE (table_name, column_name, extension_name))""")
        for tabela in ("gpkg_data_columns", "gpkg_data_column_constraints"):
            con.execute("INSERT OR IGNORE INTO gpkg_extensions VALUES (?, NULL, 'gpkg_schema', "
                        "'http://www.geopackage.org/spec/#extension_schema', 'read-write')", (tabela,))
        con.executemany(
            "INSERT OR REPLACE INTO gpkg_data_columns (table_name, column_name, name, description) VALUES (?, ?, ?, ?)",
            [(r["camada"], r["coluna"], r["coluna"],
              r["descricao"] + (f" ({r['unidade']})" if r["unidade"] else "")) for r in linhas])
        con.commit()
    finally:
        con.close()


def escrever(cfg, partes: dict, pop_total: float) -> None:
    """Grava o GeoPackage e o dicionário.

    `partes` traz as camadas pela chave de CAMADAS; as que vierem como None
    (por exemplo, sem áreas potenciais) ficam de fora.
    """
    import pandas as pd

    partes = dict(partes)
    for chave in ("areas_prioritarias", "areas_potenciais"):
        if partes.get(chave) is not None:
            t = _coordenadas_e_bairro(cfg, partes[chave])
            t["id_candidato"] = t.index
            if "pop_coberta_acumulada" in t:
                t["cobertura_acumulada_pct"] = (100 * t["pop_coberta_acumulada"] / pop_total).round(2)
            partes[chave] = t.sort_values("ordem")
    if partes.get("candidatos") is not None:
        partes["candidatos"] = partes["candidatos"].assign(id_candidato=partes["candidatos"].index)

    camadas = {}
    for nome, (chave, _, colunas, _, _) in CAMADAS.items():
        t = partes.get(chave)
        if t is None:
            continue
        if colunas is not None:
            t = t[[c for c in colunas if c in t.columns] + (["geometry"] if "geometry" in t else [])]
        camadas[nome] = t.reset_index(drop=True)

    gpkg = cfg.caminho(f"refugios_{cfg.slug}", ".gpkg")
    gpkg.unlink(missing_ok=True)
    for nome, t in camadas.items():
        if isinstance(t, gpd.GeoDataFrame):
            t.to_file(gpkg, layer=nome, driver="GPKG")
        else:
            # Tabela sem geometria: o GDAL grava como tabela de atributos do GeoPackage.
            import pyogrio
            pyogrio.write_dataframe(pd.DataFrame(t), gpkg, layer=nome, driver="GPKG")

    _descricoes_no_gpkg(gpkg, _dicionario(cfg, camadas))
    # A lista em CSV saiu na v4: a prefeitura recebe só o GeoPackage e o
    # dicionário, e as colunas de conferência (bairro, link) estão na camada.
    csv = cfg.caminho(f"areas_prioritarias_{cfg.slug}", ".csv")
    csv.unlink(missing_ok=True)
    print(f"  GeoPackage: {gpkg.name} ({len(camadas)} camadas)")
