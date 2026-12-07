"""Casos de teste do Head Ball (requisito R4).
Correr na pasta do projeto:  py -m unittest discover testes -v
Não abrem janela: testam a base de dados, os power-ups e os níveis do bot."""
import os
import random
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import base_dados as bd
import clima as cl
import loja
import powerups as pw


class JogadorFalso:
    """Só o que os power-ups e o clima precisam de um jogador."""
    def __init__(self, x, y):
        self.x, self.y, self.efeitos = x, y, {}
        self.vy, self.on_ground = 0.0, True


class BolaFalsa:
    def __init__(self, x, y):
        self.x, self.y, self.vx, self.vy = x, y, 0.0, 0.0


class TestNomes(unittest.TestCase):
    def test_1_validacao_do_nome(self):
        self.assertEqual(bd.validar_nome("  Tiago   Costa "), (True, "Tiago Costa"))
        self.assertFalse(bd.validar_nome("")[0])                  # vazio
        self.assertFalse(bd.validar_nome("   ")[0])               # só espaços
        self.assertFalse(bd.validar_nome("a" * 13)[0])            # demasiado comprido
        self.assertFalse(bd.validar_nome("Tiago!")[0])            # símbolo proibido
        self.assertFalse(bd.validar_nome("x'; DROP TABLE--")[0])  # tentativa de injeção de SQL


class TestBaseDados(unittest.TestCase):
    def setUp(self):
        self.conn = bd.ligar(":memory:")                         # base de dados temporária, só em memória

    def tearDown(self):
        self.conn.close()

    def test_2_conta_criada_e_reutilizada(self):
        id1, nome1 = bd.entrar(self.conn, "Tiago")
        id2, nome2 = bd.entrar(self.conn, "tiago")               # maiúsculas não contam
        self.assertEqual(id1, id2)
        self.assertEqual(nome2, "Tiago")
        self.assertEqual(bd.ultimo_jogador(self.conn), (id1, "Tiago"))
        with self.assertRaises(ValueError):
            bd.entrar(self.conn, "")

    def test_3_resultado_e_pontos(self):
        jid, _ = bd.entrar(self.conn, "Andre")
        self.assertEqual(bd.guardar_partida(self.conn, jid, "vs Bot", "Bot", 3, 1)["pontos"], 3)
        self.assertEqual(bd.guardar_partida(self.conn, jid, "vs Bot", "Bot", 2, 2)["resultado"], "E")
        self.assertEqual(bd.guardar_partida(self.conn, jid, "vs Bot", "Bot", 0, 4)["texto"], "PERDEU")
        self.assertEqual(bd.guardar_partida(self.conn, jid, "Competitivo", "Bot", 2, 0, nivel=3)["pontos"], 6)

    def test_4_historico_e_estatisticas(self):
        jid, _ = bd.entrar(self.conn, "Guilherme")
        for gm, gs in [(1, 0), (2, 1), (0, 0), (3, 2), (1, 4)]:
            bd.guardar_partida(self.conn, jid, "vs Bot", "Bot", gm, gs)
        est = bd.ler_estatisticas(self.conn, jid)
        self.assertEqual((est["partidas"], est["vitorias"], est["empates"], est["derrotas"]), (5, 3, 1, 1))
        self.assertEqual((est["golos_marcados"], est["golos_sofridos"], est["pontos"]), (7, 7, 10))
        self.assertEqual(est["melhor_sequencia"], 2)
        hist = bd.ler_historico(self.conn, jid, limite=3)
        self.assertEqual(len(hist), 3)
        self.assertEqual(hist[0]["resultado"], "D")             # a mais recente aparece primeiro
        outro, _ = bd.entrar(self.conn, "Tiago")
        self.assertEqual(bd.ranking(self.conn)[0][0], "Guilherme")
        self.assertEqual(bd.ler_estatisticas(self.conn, outro)["partidas"], 0)


class TestPowerUps(unittest.TestCase):
    def test_5_efeitos_e_apanhar(self):
        a, b = JogadorFalso(300, 400), JogadorFalso(800, 400)
        self.assertEqual(pw.aplicar("gelo", a, b), "GELO")
        self.assertIn("gelo", b.efeitos)                        # o gelo congela o adversário
        self.assertNotIn("gelo", a.efeitos)
        efeitos = {"velocidade": 2, "salto": 1}
        self.assertEqual(pw.atualizar_efeitos(efeitos), {"velocidade": 1})
        estado = {"lista": [pw.PowerUp("super_chuto", 300, 400)], "espera": 999}
        quem, texto = pw.passo_powerups(estado, (a, b), 100, 1000, 450, random.Random(1))
        self.assertIs(quem, a)
        self.assertEqual(texto, "SUPER CHUTO")
        self.assertIn("super_chuto", a.efeitos)
        self.assertEqual(estado["lista"], [])

    def test_6_powerup_aparece_e_desaparece(self):
        estado = {"lista": [], "espera": 1}
        longe = (JogadorFalso(-999, -999), JogadorFalso(-999, -999))
        pw.passo_powerups(estado, longe, 100, 1000, 450, random.Random(2))
        self.assertEqual(len(estado["lista"]), 1)
        for _ in range(pw.VIDA):
            pw.passo_powerups(estado, longe, 100, 1000, 450, random.Random(2))
        self.assertEqual(estado["lista"], [])                   # ninguém apanhou: desapareceu


class TestNiveis(unittest.TestCase):
    def test_7_bot_fica_mais_dificil(self):
        import headball_webcam as hb
        velocidades = [hb.nivel_bot(n)["velocidade"] for n in range(1, 10)]
        self.assertEqual(velocidades, sorted(velocidades))      # nunca fica mais fácil
        self.assertLessEqual(max(velocidades), 7.5)             # mas tem um limite
        self.assertEqual(hb.nivel_bot(2)["velocidade"], 4.4)    # nível 2 = bot normal do modo 1


class TestClima(unittest.TestCase):
    def test_8_chuva_faz_pocas_e_neve_escorrega(self):
        rnd = random.Random(4)
        est = cl.novo_estado("chuva", 100, 1000, rnd)
        j, bola = JogadorFalso(-999, 400), BolaFalsa(-999, 0)
        for _ in range(800):
            cl.passo_clima(est, (j, j), bola, 500, rnd)
        x = est["pocas"][0]["x"]
        self.assertTrue(cl.em_poca(est, x))                     # com chuva as poças crescem
        j.x = x
        self.assertLess(cl.velocidade(est, j), cl.params(est)["vel"])   # e quem lá está anda mais devagar
        neve = cl.novo_estado("neve", 100, 1000, rnd)
        self.assertLess(cl.params(neve)["inercia"], 1)           # neve: chão escorregadio
        self.assertGreater(cl.params(neve)["atrito"], cl.params(est)["atrito"])  # e a bola desliza mais

    def test_9_raio_e_fogo(self):
        rnd = random.Random(5)
        est = cl.novo_estado("trovoada", 100, 1000, rnd)
        j, longe, bola = JogadorFalso(500, 400), JogadorFalso(950, 400), BolaFalsa(-999, 0)
        est["raio"] = {"x": 510, "t": 1}                        # um raio prestes a cair ao lado do jogador
        eventos = cl.passo_clima(est, (j, longe), bola, 500, rnd)
        self.assertIn(("raio", 510), eventos)
        self.assertIn("atordoado", j.efeitos)                   # quem estava perto fica atordoado
        self.assertNotIn("atordoado", longe.efeitos)            # quem estava longe não
        calor = cl.novo_estado("calor", 100, 1000, rnd)
        calor["fogos"].append({"x": 300, "aviso": 0, "vida": 100})
        q = JogadorFalso(300, 400)
        cl.passo_clima(calor, (q, longe), bola, 500, rnd)
        self.assertLess(q.vy, 0)                                # pisou o fogo: salta
        self.assertIn("queimado", q.efeitos)


class TestLoja(unittest.TestCase):
    """Moedas, compras e skins (loja.py). Base de dados só em memória."""

    def setUp(self):
        self.conn = bd.ligar(":memory:")
        loja.criar_tabelas(self.conn)
        self.jid, _ = bd.entrar(self.conn, "Tiago")

    def tearDown(self):
        self.conn.close()

    def test_30_moedas_por_partida(self):
        self.assertEqual(loja.calcular_moedas("V", 3, "vs Bot"), 30 + 15)
        self.assertEqual(loja.calcular_moedas("D", 0, "vs Bot"), 5)
        self.assertEqual(loja.calcular_moedas("V", 2, "Competitivo", nivel=3), 30 + 10 + 30)   # bónus de nível
        self.assertEqual(loja.calcular_moedas("V", 4, "2 jogadores"), (30 + 20) // 2)          # vale metade
        self.assertEqual(loja.calcular_moedas("V", 99, "vs Bot"), 30 + 50)                     # goleada: tem teto
        with self.assertRaises(ValueError):
            loja.calcular_moedas("X", 1, "vs Bot")

    def test_31_carteira_comeca_com_os_pontos_antigos(self):
        bd.guardar_partida(self.conn, self.jid, "vs Bot", "Bot", 3, 1)                           # 3 pontos
        self.assertEqual(loja.saldo(self.conn, self.jid), 30)
        novo, _ = bd.entrar(self.conn, "Joao")
        self.assertEqual(loja.saldo(self.conn, novo), 0)                                        # conta nova: 0
        loja.premiar_partida(self.conn, novo, "V", 2, "vs Bot")
        self.assertEqual(loja.saldo(self.conn, novo), 40)

    def test_32_comprar_com_e_sem_dinheiro(self):
        ok, msg = loja.comprar(self.conn, self.jid, "bola", "gelo")                             # custa 60, tem 0
        self.assertFalse(ok)
        self.assertIn("60", msg)
        self.assertEqual(loja.saldo(self.conn, self.jid), 0)                                    # nada foi gasto
        loja.creditar(self.conn, self.jid, 100)
        self.assertTrue(loja.comprar(self.conn, self.jid, "bola", "gelo")[0])
        self.assertEqual(loja.saldo(self.conn, self.jid), 40)
        self.assertFalse(loja.comprar(self.conn, self.jid, "bola", "gelo")[0])                  # já tem
        self.assertEqual(loja.saldo(self.conn, self.jid), 40)                                   # não pagou 2 vezes

    def test_33_itens_inexistentes_e_categorias_invalidas(self):
        loja.creditar(self.conn, self.jid, 1000)
        self.assertFalse(loja.comprar(self.conn, self.jid, "bola", "nao_existe")[0])
        self.assertFalse(loja.comprar(self.conn, self.jid, "chapeu", "gelo")[0])
        self.assertFalse(loja.comprar(self.conn, self.jid, "camisola", "x'; DROP TABLE carteira--")[0])
        self.assertEqual(loja.saldo(self.conn, self.jid), 1000)

    def test_34_equipar_so_o_que_se_tem(self):
        self.assertEqual(loja.equipado(self.conn, self.jid, "camisola"), "classica")           # por omissão
        ok, _ = loja.equipar(self.conn, self.jid, "camisola", "ouro")
        self.assertFalse(ok)                                                                    # não tem
        loja.creditar(self.conn, self.jid, 600)
        loja.comprar(self.conn, self.jid, "camisola", "ouro")
        self.assertTrue(loja.equipar(self.conn, self.jid, "camisola", "ouro")[0])
        self.assertEqual(loja.equipado(self.conn, self.jid, "camisola"), "ouro")
        self.assertTrue(loja.equipar(self.conn, self.jid, "camisola", "classica")[0])          # a grátis volta sempre
        self.assertEqual(loja.equipado(self.conn, self.jid, "camisola"), "classica")

    def test_35_cada_conta_tem_as_suas_coisas(self):
        outro, _ = bd.entrar(self.conn, "Andre")
        loja.creditar(self.conn, self.jid, 100)
        loja.comprar(self.conn, self.jid, "bola", "gelo")
        self.assertFalse(loja.possui(self.conn, outro, "bola", "gelo"))
        self.assertEqual(loja.saldo(self.conn, outro), 0)

    def test_36_listar_e_cores(self):
        loja.creditar(self.conn, self.jid, 80)
        loja.comprar(self.conn, self.jid, "camisola", "listas")
        loja.equipar(self.conn, self.jid, "camisola", "listas")
        estados = {i["id"]: i["estado"] for i in loja.listar(self.conn, self.jid, "camisola")}
        self.assertEqual(estados["listas"], "em uso")
        self.assertEqual(estados["classica"], "teu")
        self.assertEqual(estados["ouro"], "comprar")
        azul = {"shirt": (40, 110, 230), "shorts": (240, 240, 240), "sock": (40, 110, 230)}
        self.assertEqual(loja.cores_camisola("classica", azul)["shirt"], (40, 110, 230))       # usa a cor da equipa
        self.assertEqual(loja.cores_camisola("ponte", azul)["shirt"], (205, 55, 35))           # cor própria
        self.assertEqual(loja.cores_camisola("id_estranho", azul)["padrao"], "liso")           # cai na clássica

    def test_37_catalogo_sem_ids_repetidos_e_com_item_gratis(self):
        for cat in ("camisola", "bola"):
            ids = [i["id"] for i in loja.catalogo(cat)]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual(loja.item(cat, loja.PADRAO)["preco"], 0)
            self.assertTrue(all(i["preco"] >= 0 for i in loja.catalogo(cat)))


class TestCabeca(unittest.TestCase):
    """A cara da webcam vira pixel art com a paleta do jogo (não precisa de câmara: usa uma imagem inventada)."""

    @classmethod
    def setUpClass(cls):
        import pygame
        import headball_webcam as hb
        pygame.init()
        pygame.display.set_mode((10, 10))
        cls.pygame, cls.hb = pygame, hb

    def imagem(self):
        pg = self.pygame
        img = pg.Surface((120, 120), pg.SRCALPHA)
        pg.draw.circle(img, (200, 150, 120, 255), (60, 60), 58)           # cara
        pg.draw.rect(img, (40, 30, 200, 255), (30, 40, 20, 12))            # uma cor fora da paleta de pele
        return img

    def test_40_tamanho_e_so_cores_da_paleta(self):
        hb = self.hb
        saida = hb.pixelate_head(self.imagem(), 92)
        self.assertEqual(saida.get_size(), (92, 92))
        paleta = {tuple(c) for c in hb.PALETA_CABECA}
        for x in range(0, 92, 3):
            for y in range(0, 92, 3):
                r, g, b, a = saida.get_at((x, y))
                self.assertIn(a, (0, 255))                                  # sem meios-tons no bordo
                if a == 255:
                    self.assertIn((r, g, b), paleta)

    def test_41_estilo_foto_continua_a_funcionar(self):
        hb = self.hb
        anterior = hb.HEAD_ESTILO
        try:
            hb.HEAD_ESTILO = "foto"
            self.assertEqual(hb.pixelate_head(self.imagem(), 52).get_size(), (52, 52))
        finally:
            hb.HEAD_ESTILO = anterior


class TestPowerupsOpcional(unittest.TestCase):
    """Modo sem power-ups e escolha guardada em ficheiro."""

    @classmethod
    def setUpClass(cls):
        import pygame
        import headball_webcam as hb
        pygame.init()
        pygame.display.set_mode((10, 10))
        cls.pygame, cls.hb = pygame, hb

    def partida(self, powerups):
        cabeca = self.pygame.Surface((8, 8))
        return self.hb.Match(1, [cabeca, cabeca], powerups=powerups, clima="limpo")

    def test_50_sem_powerups_nunca_aparecem(self):
        m = self.partida(False)
        for _ in range(1500):                                   # 25 segundos de jogo
            m.step((False, False, False, False), (False, False, False, False))
            self.assertEqual(m.pw["lista"], [])

    def test_51_com_powerups_aparecem(self):
        m = self.partida(True)
        apareceu = False
        for _ in range(1500):
            m.step((False, False, False, False), (False, False, False, False))
            apareceu = apareceu or bool(m.pw["lista"])
        self.assertTrue(apareceu)

    def test_52_escolha_fica_guardada(self):
        hb = self.hb
        antigo = hb.POWERUPS_FILE
        hb.POWERUPS_FILE = os.path.join(os.path.dirname(antigo), "powerups_teste.txt")
        try:
            self.assertTrue(hb.load_powerups())                 # sem ficheiro: ligados
            hb.save_powerups(False)
            self.assertFalse(hb.load_powerups())
            hb.save_powerups(True)
            self.assertTrue(hb.load_powerups())
        finally:
            if os.path.exists(hb.POWERUPS_FILE):
                os.remove(hb.POWERUPS_FILE)
            hb.POWERUPS_FILE = antigo

    def test_53_menus_tem_teclas_diferentes(self):
        hb = self.hb
        teclas = [t for _, t in hb.MENU_PRINCIPAL]
        self.assertEqual(len(teclas), len(set(teclas)))
        opcoes = [t for _, t in hb.OPCOES if t is not None]
        self.assertEqual(len(opcoes), len(set(opcoes)))

    @unittest.skipIf(__import__("headball_webcam").cv2 is None, "sem OpenCV")
    def test_54_backends_de_camara(self):
        self.assertTrue(all(isinstance(b, int) for b in self.hb.backends_da_plataforma()))


if __name__ == "__main__":
    unittest.main()
