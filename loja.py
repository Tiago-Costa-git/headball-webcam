"""Loja do Head Ball: moedas, camisolas e bolas (skins), guardadas na base de dados SQLite.

Cada jogador ganha moedas ao acabar uma partida e gasta-as na loja. Os preços e o catálogo vivem aqui, no
código, e nunca vêm do ecrã nem da base de dados: assim não se pode comprar nada mais barato do que custa.
Esta parte não desenha nada e não abre janela, por isso é fácil de testar (ver testes/test_jogo.py).
"""

# ---------------------------------------------------------------- catálogo
# cor None = usa a cor da equipa do jogador (azul para o J1, vermelho para o J2)
CAMISOLAS = [
    {"id": "classica", "nome": "Clássica", "preco": 0, "shirt": None, "shirt2": None,
     "shorts": None, "sock": None, "padrao": "liso"},
    {"id": "listas", "nome": "Listas", "preco": 80, "shirt": None, "shirt2": (245, 245, 245),
     "shorts": (245, 245, 245), "sock": None, "padrao": "listas"},
    {"id": "ponte", "nome": "Ponte", "preco": 150, "shirt": (205, 55, 35), "shirt2": (245, 245, 245),
     "shorts": (40, 40, 50), "sock": (205, 55, 35), "padrao": "faixa"},
    {"id": "cristorei", "nome": "Cristo Rei", "preco": 200, "shirt": (245, 245, 238), "shirt2": (230, 190, 60),
     "shorts": (230, 190, 60), "sock": (245, 245, 238), "padrao": "faixa"},
    {"id": "cacilheiro", "nome": "Cacilheiro", "preco": 250, "shirt": (20, 55, 120), "shirt2": (245, 245, 245),
     "shorts": (245, 245, 245), "sock": (20, 55, 120), "padrao": "listas"},
    {"id": "noite", "nome": "Noite", "preco": 300, "shirt": (50, 30, 95), "shirt2": (110, 255, 195),
     "shorts": (20, 16, 32), "sock": (110, 255, 195), "padrao": "faixa"},
    {"id": "ouro", "nome": "Ouro", "preco": 500, "shirt": (225, 185, 50), "shirt2": (255, 240, 150),
     "shorts": (120, 85, 20), "sock": (225, 185, 50), "padrao": "listas"},
]

BOLAS = [
    {"id": "classica", "nome": "Clássica", "preco": 0, "fill": (250, 250, 250), "spots": (20, 16, 32), "rasto": None},
    {"id": "gelo", "nome": "Gelo", "preco": 60, "fill": (200, 230, 255), "spots": (60, 110, 190), "rasto": None},
    {"id": "fogo", "nome": "Fogo", "preco": 120, "fill": (255, 150, 45), "spots": (150, 40, 20),
     "rasto": [(255, 120, 30), (255, 210, 60), (90, 80, 80)]},
    {"id": "neon", "nome": "Néon", "preco": 180, "fill": (120, 255, 200), "spots": (20, 16, 32),
     "rasto": [(110, 255, 195), (255, 255, 255)]},
    {"id": "ouro", "nome": "Dourada", "preco": 300, "fill": (240, 200, 60), "spots": (120, 80, 20),
     "rasto": [(255, 240, 120), (255, 255, 255)]},
]

CATEGORIAS = {"camisola": CAMISOLAS, "bola": BOLAS}
PADRAO = "classica"                        # o que todos têm de graça

# ---------------------------------------------------------------- moedas por partida
MOEDAS_RESULTADO = {"V": 30, "E": 15, "D": 5}
MOEDAS_POR_GOLO = 5
MAX_GOLOS_PAGOS = 10                       # evita encher a carteira com goleadas absurdas
MOEDAS_POR_PONTO_ANTIGO = 10               # quem já tinha partidas começa com 10 moedas por cada ponto


def calcular_moedas(resultado, golos_marcados, modo, nivel=None):
    """Moedas ganhas numa partida. 2 jogadores vale metade (não há adversário a sério);
    no competitivo a vitória vale mais 10 moedas por nível."""
    if resultado not in MOEDAS_RESULTADO:
        raise ValueError("resultado tem de ser 'V', 'E' ou 'D'")
    moedas = MOEDAS_RESULTADO[resultado] + MOEDAS_POR_GOLO * min(max(int(golos_marcados), 0), MAX_GOLOS_PAGOS)
    if modo == "Competitivo" and nivel and resultado == "V":
        moedas += 10 * int(nivel)
    if modo == "2 jogadores":
        moedas //= 2
    return moedas


# ---------------------------------------------------------------- catálogo: consultas
def catalogo(categoria):
    """Lista de itens de uma categoria ('camisola' ou 'bola')."""
    if categoria not in CATEGORIAS:
        raise ValueError("categoria desconhecida: " + str(categoria))
    return CATEGORIAS[categoria]


def item(categoria, item_id):
    """O item com esse id, ou None se não existir."""
    for it in catalogo(categoria):
        if it["id"] == item_id:
            return it
    return None


def cores_camisola(item_id, cor_equipa):
    """Cores finais de uma camisola: onde o catálogo diz None usa a cor da equipa.
    cor_equipa é o dicionário TEAMS[slot] do jogo. Se o id for desconhecido, usa a clássica."""
    it = item("camisola", item_id) or item("camisola", PADRAO)
    return {
        "shirt": it["shirt"] or cor_equipa["shirt"],
        "shirt2": it["shirt2"] or it["shirt"] or cor_equipa["shirt"],
        "shorts": it["shorts"] or cor_equipa["shorts"],
        "sock": it["sock"] or cor_equipa["sock"],
        "padrao": it["padrao"],
    }


# ---------------------------------------------------------------- base de dados
def criar_tabelas(conn):
    """Cria as tabelas da loja, se ainda não existirem (também funciona em bases de dados antigas)."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS carteira (
            jogador_id INTEGER PRIMARY KEY REFERENCES jogadores(id) ON DELETE CASCADE,
            moedas     INTEGER NOT NULL CHECK (moedas >= 0)
        );
        CREATE TABLE IF NOT EXISTS inventario (
            jogador_id INTEGER NOT NULL REFERENCES jogadores(id) ON DELETE CASCADE,
            categoria  TEXT NOT NULL,
            item_id    TEXT NOT NULL,
            PRIMARY KEY (jogador_id, categoria, item_id)
        );
        CREATE TABLE IF NOT EXISTS equipado (
            jogador_id INTEGER NOT NULL REFERENCES jogadores(id) ON DELETE CASCADE,
            categoria  TEXT NOT NULL,
            item_id    TEXT NOT NULL,
            PRIMARY KEY (jogador_id, categoria)
        );
    """)
    conn.commit()


def saldo(conn, jogador_id):
    """Moedas do jogador. Na primeira vez cria a carteira; quem já tinha partidas começa com moedas
    proporcionais aos pontos que já ganhou."""
    linha = conn.execute("SELECT moedas FROM carteira WHERE jogador_id = ?", (jogador_id,)).fetchone()
    if linha:
        return linha["moedas"]
    pontos = conn.execute("SELECT COALESCE(SUM(pontos), 0) AS p FROM partidas WHERE jogador_id = ?",
                          (jogador_id,)).fetchone()["p"]
    inicial = MOEDAS_POR_PONTO_ANTIGO * pontos
    conn.execute("INSERT INTO carteira (jogador_id, moedas) VALUES (?, ?)", (jogador_id, inicial))
    conn.commit()
    return inicial


def creditar(conn, jogador_id, moedas):
    """Soma moedas à carteira (valor positivo)."""
    if moedas < 0:
        raise ValueError("só se pode creditar um valor positivo")
    atual = saldo(conn, jogador_id)
    conn.execute("UPDATE carteira SET moedas = ? WHERE jogador_id = ?", (atual + int(moedas), jogador_id))
    conn.commit()
    return atual + int(moedas)


def premiar_partida(conn, jogador_id, resultado, golos_marcados, modo, nivel=None):
    """Dá as moedas de uma partida acabada e devolve quantas foram."""
    moedas = calcular_moedas(resultado, golos_marcados, modo, nivel)
    creditar(conn, jogador_id, moedas)
    return moedas


def possui(conn, jogador_id, categoria, item_id):
    """True se o jogador tem o item (os itens grátis são de toda a gente)."""
    it = item(categoria, item_id)
    if it is None:
        return False
    if it["preco"] == 0:
        return True
    linha = conn.execute("SELECT 1 FROM inventario WHERE jogador_id = ? AND categoria = ? AND item_id = ?",
                         (jogador_id, categoria, item_id)).fetchone()
    return linha is not None


def comprar(conn, jogador_id, categoria, item_id):
    """Compra um item. Devolve (True, mensagem) ou (False, motivo). O preço vem sempre do catálogo."""
    it = item(categoria, item_id) if categoria in CATEGORIAS else None
    if it is None:
        return False, "Esse item não existe."
    if possui(conn, jogador_id, categoria, item_id):
        return False, "Já tens este item."
    moedas = saldo(conn, jogador_id)
    if moedas < it["preco"]:
        return False, f"Faltam {it['preco'] - moedas} moedas."
    try:
        conn.execute("UPDATE carteira SET moedas = moedas - ? WHERE jogador_id = ?", (it["preco"], jogador_id))
        conn.execute("INSERT INTO inventario (jogador_id, categoria, item_id) VALUES (?, ?, ?)",
                     (jogador_id, categoria, item_id))
        conn.commit()
    except Exception:
        conn.rollback()                    # ou compra tudo ou não compra nada
        raise
    return True, f"Compraste: {it['nome']}!"


def equipar(conn, jogador_id, categoria, item_id):
    """Põe um item que o jogador tem em uso. Devolve (True, mensagem) ou (False, motivo)."""
    it = item(categoria, item_id) if categoria in CATEGORIAS else None
    if it is None:
        return False, "Esse item não existe."
    if not possui(conn, jogador_id, categoria, item_id):
        return False, "Ainda não tens este item."
    conn.execute("""INSERT INTO equipado (jogador_id, categoria, item_id) VALUES (?, ?, ?)
                    ON CONFLICT(jogador_id, categoria) DO UPDATE SET item_id = excluded.item_id""",
                 (jogador_id, categoria, item_id))
    conn.commit()
    return True, f"Equipado: {it['nome']}"


def equipado(conn, jogador_id, categoria):
    """Id do item em uso (ou o clássico, se nunca escolheu nada ou se já não o pode usar)."""
    linha = conn.execute("SELECT item_id FROM equipado WHERE jogador_id = ? AND categoria = ?",
                         (jogador_id, categoria)).fetchone()
    if linha and possui(conn, jogador_id, categoria, linha["item_id"]):
        return linha["item_id"]
    return PADRAO


def listar(conn, jogador_id, categoria):
    """Itens da categoria com o estado para este jogador: 'em uso', 'teu' ou 'comprar'."""
    ativo = equipado(conn, jogador_id, categoria)
    saida = []
    for it in catalogo(categoria):
        tem = possui(conn, jogador_id, categoria, it["id"])
        estado = "em uso" if it["id"] == ativo else ("teu" if tem else "comprar")
        saida.append({**it, "estado": estado})
    return saida


def distancia_cor(a, b):
    """Distância simples entre duas cores RGB (0 = iguais; ~440 = preto contra branco)."""
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


KITS_ADVERSARIO = ["classica", "cristorei", "cacilheiro", "listas", "noite"]


def kit_adversario(cores_j1, cor_equipa2, minimo=110):
    """Escolhe a camisola do adversário para não ser parecida com a do J1 (senão não se distinguem em campo).
    Experimenta a clássica primeiro. cores_j1 vem de cores_camisola(); cor_equipa2 é o TEAMS[1] do jogo."""
    for kid in KITS_ADVERSARIO:
        if distancia_cor(cores_j1["shirt"], cores_camisola(kid, cor_equipa2)["shirt"]) >= minimo:
            return kid
    return PADRAO
