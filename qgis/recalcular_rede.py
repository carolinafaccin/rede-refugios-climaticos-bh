# -*- coding: utf-8 -*-
"""
Recalcula a rede de refúgios climáticos de Belo Horizonte dentro do QGIS.

COMO USAR
1. Abra o projeto "refugios_bh" que está dentro do GeoPackage
   (Projeto > Abrir de > GeoPackage, ou dois cliques nele no Navegador).
2. Abra o console Python (Complementos > Console Python) e clique em
   "Mostrar editor". No editor, abra este arquivo.
3. Se quiser, mude os PARÂMETROS logo abaixo. Para tirar um local da disputa,
   mude a coluna "excluir" para 1 na camada 3_candidatos e salve a edição.
4. Clique em "Executar script" (o triângulo verde do editor).

O script cria duas camadas temporárias no projeto: "rede recalculada", com os
refúgios escolhidos na ordem de seleção, e "hexágonos cobertos", com os
hexágonos atendidos. Elas somem ao fechar o QGIS; para guardar, clique com o
botão direito > Exportar > Salvar feições como.

Com os parâmetros atuais e nenhum local excluído, o resultado é a rede entregue:
90 urbanos e os verdes e institucionais até 80% dos moradores cobertos.

O QUE ELE FAZ (o mesmo método do cálculo entregue)
A seleção é gulosa: a cada passo entra o local que acrescenta mais demanda
ainda não atendida a até RAIO_M de caminhada. Demanda são os moradores
multiplicados por 1 + PESO_EXPOSICAO × exposição do hexágono. Nenhum refúgio
fica a menos de ESPACAMENTO_M de caminhada de outro já escolhido.
  Fase 1: os mínimos por regional e depois os urbanos, até N_URBANOS.
  Fase 2: verdes e institucionais, até META_COBERTURA dos moradores.
  Fase 3: urbanos complementares, se a fase 2 não chegar à meta.
  Fase 4 (potencial, fora da rede): verdes e institucionais que ainda caberiam.
As distâncias de caminhada já estão calculadas nas tabelas 3_cobertura e
3_vizinhos, então o script não precisa da rede de ruas.
"""

# ============================================================ PARÂMETROS
# Valores atuais. Mude só os números.

RAIO_M = 800              # raio de alcance: caminhada até onde um refúgio atende (no máximo 1000)
N_URBANOS = 90            # refúgios urbanos da meta
META_COBERTURA = 0.80     # fração dos moradores a cobrir na fase 2 (0.80 = 80%)
ESPACAMENTO_M = 600       # distância mínima de caminhada entre dois refúgios (no máximo 800)
PESO_EXPOSICAO = 1.0      # 0 conta só os moradores; 1 dobra o peso onde a exposição é máxima

# Regras de uma regional, entre chaves: {"NOME DA REGIONAL": valor}.
# Para não usar, deixe as chaves vazias: {}
ESPACAMENTO_POR_REGIONAL = {"HIPERCENTRO": 400}     # distância mínima entre urbanos ali
MINIMO_URBANOS_POR_REGIONAL = {"HIPERCENTRO": 9}    # urbanos novos ali, dentro dos 90

INCLUIR_POTENCIAL = True  # True também calcula a fase 4, fora da rede proposta

# Caminho do GeoPackage. Vazio: o script acha o arquivo pelas camadas abertas.
GPKG = ""

# ======================================================================
# Daqui para baixo não é preciso mudar nada.

import sqlite3

FASES = {
    1: "1_urbano_meta",
    2: "2_verde_institucional",
    3: "3_urbano_complementar",
    4: "4_potencial_verde_institucional",
}


def ler_dados(gpkg):
    """Lê do GeoPackage as tabelas que a seleção usa."""
    con = sqlite3.connect(gpkg)
    try:
        cand = {}
        # A ordem de leitura é a do cálculo entregue (maior índice primeiro). Ela
        # decide os empates exatos, que acontecem entre um verde e um
        # institucional do mesmo hexágono.
        for i, tipo, reg, ipr, excluir in con.execute(
                'SELECT id_candidato, tipologia, regional, ipr, excluir FROM "3_candidatos" '
                'WHERE disputa_selecao = 1 ORDER BY ordem_disputa'):
            if not excluir:
                cand[i] = {"tipologia": tipo, "regional": reg, "ipr": ipr}
        hexes = {h: (m or 0.0, e or 0.0) for h, m, e in
                 con.execute('SELECT h3_id, moradores, exposicao FROM "3_demanda_h3"')}
        cobertura = {}
        for i, h, d in con.execute('SELECT id_candidato, h3_id, caminhada_m FROM "3_cobertura"'):
            cobertura.setdefault(i, []).append((h, d))
        vizinhos = {}
        for i, j, d in con.execute('SELECT id_candidato, id_vizinho, caminhada_m FROM "3_vizinhos"'):
            vizinhos.setdefault(i, []).append((j, d))
    finally:
        con.close()
    return cand, hexes, cobertura, vizinhos


def selecionar(cand, hexes, cobertura, vizinhos, raio=RAIO_M, n_urbanos=N_URBANOS,
               meta=META_COBERTURA, espacamento=ESPACAMENTO_M, peso_exposicao=PESO_EXPOSICAO,
               espacamento_por_regional=ESPACAMENTO_POR_REGIONAL,
               minimo_por_regional=MINIMO_URBANOS_POR_REGIONAL, potencial=INCLUIR_POTENCIAL):
    """A seleção da rede. Devolve a lista de (id_candidato, fase, cobertura acumulada)."""
    if raio > 1000 or espacamento > 800 or max(espacamento_por_regional.values(), default=0) > 800:
        raise ValueError("As tabelas do GeoPackage vão até 1000 m de raio e 800 m de espaçamento.")

    moradores = {h: m for h, (m, e) in hexes.items()}
    demanda = {h: m * (1 + peso_exposicao * e) for h, (m, e) in hexes.items()}
    total = sum(moradores.values())
    alcance = {i: {h for h, d in cobertura.get(i, []) if d <= raio and h in hexes} for i in cand}

    def espac(i):
        c = cand[i]
        if c["tipologia"] == "Urbano":
            return espacamento_por_regional.get(c["regional"], espacamento)
        return espacamento

    escolhidos, cobertos, bloqueado = [], set(), set()
    estado = {"moradores": 0.0}

    def tomar(i, fase):
        novos = alcance[i] - cobertos
        cobertos.update(novos)
        estado["moradores"] += sum(moradores[h] for h in novos)
        escolhidos.append((i, fase, estado["moradores"] / total))
        bloqueado.add(i)
        # O espaçamento de cada vizinho é o dele: um urbano do Hipercentro
        # aceita ficar a 400 m, um verde ao lado exige 600 m.
        for j, d in vizinhos.get(i, []):
            if j in cand and d <= espac(j):
                bloqueado.add(j)

    def guloso(fase, tipos, parar, aceita_ganho_zero, regional=None):
        # Conjuntos e max() como no cálculo entregue, para que os empates exatos
        # se resolvam do mesmo jeito e o resultado seja idêntico.
        livres = set(i for i in cand if cand[i]["tipologia"] in tipos
                     and (regional is None or cand[i]["regional"] == regional))
        while not parar():
            livres = {i for i in livres if i not in bloqueado}
            if not livres:
                return
            ganhos = {i: sum(demanda[h] for h in alcance[i] - cobertos) for i in livres}
            melhor = max(ganhos, key=lambda i: (ganhos[i], cand[i]["ipr"]))
            if ganhos[melhor] <= 0 and not aceita_ganho_zero:
                return
            tomar(melhor, fase)
            livres.discard(melhor)

    def cobertura_atual():
        return estado["moradores"] / total

    for reg, minimo in minimo_por_regional.items():
        guloso(FASES[1], ["Urbano"],
               lambda: sum(cand[i]["regional"] == reg for i, _, _ in escolhidos) >= minimo,
               aceita_ganho_zero=True, regional=reg)
    guloso(FASES[1], ["Urbano"], lambda: len(escolhidos) >= n_urbanos, aceita_ganho_zero=True)
    guloso(FASES[2], ["Verde", "Institucional"], lambda: cobertura_atual() >= meta, aceita_ganho_zero=False)
    guloso(FASES[3], ["Urbano"], lambda: cobertura_atual() >= meta, aceita_ganho_zero=False)
    if potencial:
        guloso(FASES[4], ["Verde", "Institucional"], lambda: False, aceita_ganho_zero=True)
    return escolhidos, alcance


def _achar_gpkg():
    from qgis.core import QgsProject
    for camada in QgsProject.instance().mapLayers().values():
        fonte = camada.source().split("|")[0]
        if fonte.lower().endswith(".gpkg") and "refugios_" in fonte:
            return fonte
    raise FileNotFoundError("Abra o projeto do GeoPackage ou preencha GPKG no topo do script.")


def _camadas_no_qgis(gpkg, escolhidos, alcance, cand):
    """Cria as duas camadas temporárias e as põe no topo do projeto."""
    from qgis.core import QgsFeature, QgsProject, QgsVectorLayer

    origem = QgsVectorLayer(f"{gpkg}|layername=3_candidatos", "c", "ogr")
    crs = origem.crs().authid()
    ids = {i: k for k, (i, _, _) in enumerate(escolhidos)}
    pontos = QgsVectorLayer(
        f"Point?crs={crs}&field=ordem:integer&field=fase:string&field=tipologia:string"
        f"&field=regional:string&field=cobertura_acumulada_pct:double&field=id_candidato:integer",
        "rede recalculada", "memory")
    feicoes = []
    filtro = f"id_candidato IN ({','.join(str(i) for i in ids) or '-1'})"
    for f in origem.getFeatures(filtro):
        i = f["id_candidato"]
        k = ids[i]
        _, fase, cob = escolhidos[k]
        nova = QgsFeature(pontos.fields())
        nova.setGeometry(f.geometry())
        nova.setAttributes([k + 1, fase, cand[i]["tipologia"], cand[i]["regional"], round(100 * cob, 2), i])
        feicoes.append(nova)
    pontos.dataProvider().addFeatures(sorted(feicoes, key=lambda f: f["ordem"]))

    hexagonos = QgsVectorLayer(f"{gpkg}|layername=3_demanda_h3", "h", "ogr")
    cobertos = QgsVectorLayer(
        f"Polygon?crs={hexagonos.crs().authid()}&field=h3_id:string&field=moradores:double&field=primeira_ordem:integer",
        "hexágonos cobertos", "memory")
    primeira = {}
    for k, (i, fase, _) in enumerate(escolhidos):
        if fase == FASES[4]:
            continue
        for h in alcance[i]:
            primeira.setdefault(h, k + 1)
    feicoes = []
    for f in hexagonos.getFeatures():
        if f["h3_id"] in primeira:
            nova = QgsFeature(cobertos.fields())
            nova.setGeometry(f.geometry())
            nova.setAttributes([f["h3_id"], f["moradores"], primeira[f["h3_id"]]])
            feicoes.append(nova)
    cobertos.dataProvider().addFeatures(feicoes)

    projeto = QgsProject.instance()
    for nome in ("rede recalculada", "hexágonos cobertos"):
        for antiga in projeto.mapLayersByName(nome):
            projeto.removeMapLayer(antiga.id())
    for camada in (cobertos, pontos):
        projeto.addMapLayer(camada, False)
        projeto.layerTreeRoot().insertLayer(0, camada)
    _estilo(pontos, cobertos)


def _estilo(pontos, cobertos):
    """As cores da apresentação: urbano terracota, verde verde-mata, institucional grafite."""
    from qgis.core import QgsCategorizedSymbolRenderer, QgsFillSymbol, QgsMarkerSymbol, QgsRendererCategory
    tipos = {"Urbano": ("#C1552F", "circle"), "Verde": ("#4C7A4F", "triangle"), "Institucional": ("#3A3A3C", "square")}
    categorias = [QgsRendererCategory(t, QgsMarkerSymbol.createSimple(
        {"name": forma, "color": cor, "outline_color": "#FFFFFF", "outline_width": "0.3", "size": "3.2"}), t)
        for t, (cor, forma) in tipos.items()]
    pontos.setRenderer(QgsCategorizedSymbolRenderer("tipologia", categorias))
    cobertos.renderer().setSymbol(QgsFillSymbol.createSimple({"color": "158,216,227,160", "outline_style": "no"}))
    pontos.triggerRepaint()
    cobertos.triggerRepaint()


def resumo(escolhidos, cand):
    rede = [(i, f, c) for i, f, c in escolhidos if f != FASES[4]]
    pot = [(i, f, c) for i, f, c in escolhidos if f == FASES[4]]
    por_tipo = {}
    for i, _, _ in rede:
        por_tipo[cand[i]["tipologia"]] = por_tipo.get(cand[i]["tipologia"], 0) + 1
    linhas = [f"Rede recalculada: {len(rede)} refúgios ({', '.join(f'{v} {k.lower()}' for k, v in por_tipo.items())})"]
    if rede:
        linhas.append(f"Moradores cobertos: {100 * rede[-1][2]:.1f}%")
    urbanos = [c for i, f, c in rede if f == FASES[1]]
    if urbanos:
        linhas.append(f"Só os urbanos da fase 1: {100 * urbanos[-1]:.1f}%")
    if pot:
        linhas.append(f"Potencial (fora da rede): mais {len(pot)} locais, até {100 * pot[-1][2]:.1f}%")
    return "\n".join(linhas)


def rodar(gpkg=GPKG):
    gpkg = gpkg or _achar_gpkg()
    cand, hexes, cobertura, vizinhos = ler_dados(gpkg)
    escolhidos, alcance = selecionar(cand, hexes, cobertura, vizinhos)
    _camadas_no_qgis(gpkg, escolhidos, alcance, cand)
    print(resumo(escolhidos, cand))


# No console do QGIS o script roda direto; fora dele, só define as funções.
try:
    import qgis.utils  # noqa: F401
    if __name__ in ("__main__", "__console__"):
        rodar()
except ImportError:
    pass
