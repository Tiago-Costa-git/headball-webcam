# ⚽ Head Ball Webcam

> Um jogo de futebol 1 contra 1 em pixel art, em que a cabeça de cada jogador é a **tua cara**, tirada pela webcam.
> *A 1v1 pixel-art football game in Python where each player's head is your own face, captured with the webcam.*

![Gameplay](docs/img/gameplay.gif)

Projeto da unidade curricular **Fundamentos de Programação** do CTeSP em Cibersegurança, no Instituto Piaget de Almada (2026/27). Vai ser apresentado na Retro Exposition, a 15 de dezembro de 2026.

## Funcionalidades

- **Contas de jogador:** escolhes um nome e os teus pontos, partidas e estatísticas ficam guardados numa base de dados (SQLite).
- **3 modos:** contra o computador, **2 jogadores** no mesmo teclado e **competitivo** — bots cada vez mais difíceis (Estreante → Lenda) até perderes.
- **Power-ups** durante a partida: velocidade, super chuto, super salto e gelo (congela o adversário).
- **Histórico** das últimas partidas (ganhou / empate / perdeu) e **estatísticas**: vitórias, golos, média, melhor sequência e **top 5**.
- **Cabeças tiradas pela webcam**, com deteção de cara (OpenCV). A foto é transformada em **pixel art com a paleta do jogo** (pixéis grandes, 28 cores fixas e contornos realçados), por isso a cara combina com o cenário. A foto tira-se **dentro do jogo** (Opções → Tirar foto): contagem 3-2-1, e antes de guardar vês como a cara fica no jogo e podes repetir. Funciona no Windows, Linux e macOS.
- **Modo sem power-ups** (Opções → Power-ups), para jogar só com a física. A escolha fica guardada.
- **Loja e moedas:** cada partida dá moedas (vitória 30, empate 15, derrota 5, mais 5 por golo, e no competitivo mais 10 por nível). Gastam-se na loja (`L` no menu) em **7 camisolas** e **5 bolas**; as bolas especiais deixam rasto. O que compras e o que tens em uso ficam guardados na tua conta.
- **Física com pernas articuladas**: coxa e canela com molas, remate em chicote e colisões que não deixam a bola atravessar os jogadores.
- **5 estádios**: Clássico, Lisboa (Cristo Rei e Ponte 25 de Abril), Piaget, Almada e Noite, alguns com animações (navios, metro de superfície, gaivotas).
- **Comandos PS5, PS4 e Xbox**, por cabo ou Bluetooth, detetados automaticamente.
- Regra **"bola ao ar"**: se a bola ficar presa entre os dois jogadores durante 3 segundos, é lançada ao ar.

## Loja

<p align="center">
  <img src="docs/img/loja_camisolas.png" width="420" alt="Loja: camisolas">
  <img src="docs/img/loja_bolas.png" width="420" alt="Loja: bolas">
</p>

As camisolas aparecem no tronco, nas mangas e nos calções (a cabeça é grande e tapa grande parte do corpo). Quem já tinha partidas guardadas começa com 10 moedas por cada ponto que já ganhou. Os preços e o catálogo estão no código (`loja.py`) e nunca dependem do que aparece no ecrã.

## Estádios

| Lisboa | Almada | Piaget |
|---|---|---|
| ![Lisboa](docs/img/estadio_lisboa.png) | ![Almada](docs/img/estadio_almada.png) | ![Piaget](docs/img/estadio_piaget.png) |
| **Clássico** | **Noite** | **Menu** |
| ![Clássico](docs/img/estadio_classico.png) | ![Noite](docs/img/estadio_noite.png) | ![Menu](docs/img/menu.png) |

| Power-up a meio do jogo | Estatísticas e top 5 | Histórico |
|---|---|---|
| ![Power-up](docs/img/powerup.png) | ![Estatísticas](docs/img/estatisticas.png) | ![Histórico](docs/img/historico.png) |

## Instalação

É preciso ter o **Python 3.10 ou mais recente**.

```bash
py -m pip install -r requirements.txt
py headball_webcam.py
```

No Linux ou no macOS, usa `python3` em vez de `py`.

Sem o OpenCV o jogo funciona na mesma, mas sem as fotos da webcam.

## Controlos

| | Jogador 1 | Jogador 2 | Comando |
|---|---|---|---|
| Mover | A / D | ← / → | Analógico ou setas |
| Saltar | W | ↑ | CRUZ |
| Chutar | ESPAÇO | ENTER | QUADRADO, CÍRCULO, R1 ou R2 |

**No menu:** `↑` / `↓` escolhem e `ENTER` abre. As opções principais são: jogar contra o bot, 2 jogadores, competitivo, loja, histórico, estatísticas, **opções** e sair. Em **Opções** estão o clima, os power-ups (ligados ou desligados), o estádio, tirar a foto de cada jogador, apagar as fotos, mudar de jogador e os controlos.

Atalhos (continuam a funcionar): `1` `2` `3` = modos · `H` `E` `L` = histórico, estatísticas, loja · `O` = opções · `P` = power-ups · `T` = clima · `B` = estádio · `C` / `V` = foto do J1 / J2 · `X` = apagar fotos · `N` = mudar de jogador · `TAB` = controlos · `F11` = ecrã inteiro

**Na loja:** `↑` / `↓` = escolher · `ENTER` = comprar ou usar · `TAB` = camisolas ou bolas · `ESC` = voltar

**No ecrã da webcam:** `ESPAÇO` = começar a contagem e tirar a foto · `ENTER` = guardar · `R` = repetir · `TAB` = trocar de câmara · `ESC` = cancelar

## Privacidade e segurança

- As fotos ficam **só no teu computador**, na pasta `heads/`, e nunca são enviadas para lado nenhum. Apagas com `X` no menu.
- As contas e os resultados ficam **só no teu computador**, em `dados/headball.db` (e uma cópia em texto em `dados/resultados.txt`). Só se guarda o nome que escolheres — nada de emails ou palavras-passe.
- Os nomes são validados (máx. 12 caracteres, só letras, números, espaço, `-` e `_`) e todas as consultas à base de dados usam parâmetros, por isso não há injeção de SQL.
- As pastas `heads/` e `dados/` estão no `.gitignore` e nunca vão parar ao repositório.

## Estrutura

```
headball_webcam.py     jogo: física, bot, partida, estádios, ecrãs
base_dados.py          contas, histórico, estatísticas e ranking (SQLite)
loja.py                moedas, catálogo de skins, compras e skin em uso (SQLite)
powerups.py            lógica dos power-ups
testes/test_jogo.py    24 casos de teste automáticos
requirements.txt       dependências
docs/
  MAPA_FUNCOES.md      todas as funções: o que recebem, o que devolvem e o que fazem
  NOTA_PROGRESSO_SPRINT1.md
  img/                 capturas de ecrã
```

## Testes

```bash
py -m unittest discover testes -v
```

Testam a validação dos nomes (incluindo uma tentativa de injeção de SQL), as contas, os pontos, as estatísticas, o histórico, o ranking, os power-ups, os níveis do bot, a loja (moedas, compras sem dinheiro, itens repetidos, ids inventados) a cara em pixel art, o modo sem power-ups e a escolha das câmaras — sem abrir a janela do jogo nem usar a webcam.

## Estado do projeto

O projeto é desenvolvido em sprints (Scrum).

- [x] Sprint 0: ideia, backlog e primeira versão jogável
- [x] Sprint 1: menu com validação, funções e mapa de funções
- [x] Contas, histórico, estatísticas, top 5, power-ups e modo competitivo (adiantado do Sprint 2)
- [x] 24 casos de teste automáticos
- [ ] Sprint 2: separar o resto do código em módulos; tempo real; consentimento antes da foto
- [ ] Sprint 3: multijogador em rede local (LAN), se houver tempo
- [ ] Retro Exposition: 15/12/2026

## Uso de IA

| Ferramenta | Para que foi usada | Como verificámos |
|---|---|---|
| Claude (Anthropic) | Apoio na escrita de partes do código (incluindo a base de dados, os power-ups e o modo competitivo) | Lemos e percebemos o código antes de o integrar, corremos os testes e testámos a jogar |
| Claude (Anthropic) | Deteção e correção de erros (por exemplo, as animações do cenário passavam por cima das balizas) | Aplicámos as correções e testámos o jogo nos 5 estádios |
| Claude (Anthropic) | Apoio na documentação: mapa de funções, nota de progresso e README, feitos a partir do código | Revimos os textos e comparámos o mapa com o código para garantir que não faltava nenhuma função |

A ideia, as decisões de design, os testes e a integração final foram feitos pela equipa.

## Equipa

- **Tiago Costa**
- **André Filipe**
- **Guilherme Lopes**

## Tecnologias

Python 3 · [pygame-ce](https://pyga.me/) · [OpenCV](https://opencv.org/) · NumPy · SQLite

## Licença

[MIT](LICENSE)
