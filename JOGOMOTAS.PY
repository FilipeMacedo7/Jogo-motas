import pygame
import random
import os
import sys
from datetime import datetime, timedelta

# 1. Inicialização do Pygame
pygame.init()

# 2. Configurações da Janela
LARGURA = 600
ALTURA = 700
janela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Corridas de Mota")

# 3. Cores (RGB)
VERDE_RELVA = (34, 139, 34)
AMARELO_AREIA = (210, 180, 140)
CINZENTO_ASFALTO = (50, 50, 50)
BRANCO = (255, 255, 255)
VERMELHO = (220, 20, 60)
AMARELO = (255, 215, 0)
AMARELO_OURO = (255, 191, 0)
PRETO = (0, 0, 0)
CINZENTO_PEDRA = (120, 120, 120)

# 4. Configurações Globais
relogio = pygame.time.Clock()
fonte_p = pygame.font.SysFont("arial", 20)
fonte_m = pygame.font.SysFont("arial", 28, bold=True)
fonte_g = pygame.font.SysFont("arial", 42, bold=True)

MOTO_W_PISTA, MOTO_H_PISTA = 45, 95
MOTO_W_GARAGEM, MOTO_H_GARAGEM = 110, 220

# LIMITES DA ESTRADA (Asfalto puro)
ESTRADA_ESQ = 100
ESTRADA_LARGURA = LARGURA - 200  # A estrada vai de 100 até 500

# LOCALIZADOR DE PASTAS
PASTA_PROJETO = r"C:\Users\LEGION\OneDrive\Talento exs\Jogo carros obstaculos etc"

FICHEIRO_SAVE = os.path.join(PASTA_PROJETO, "save_jogo.txt")
PASTA_CARROS = os.path.join(PASTA_PROJETO, "carros aleatorios e obstaculos")
PASTA_MOTAS = os.path.join(PASTA_PROJETO, "motas garagem")

# ESTRUTURA DO JOGO
GARAGEM = [
    {"nome": "Honda PCX 125",    "ficheiro": "moto_pcx_branca", "vel": 6,  "vel_pista": 5,  "preco": 0,   "comprado": True,  "consumo": 0.03},
    {"nome": "Yamaha YZ 450F",    "ficheiro": "moto_yz450f_v2",  "vel": 9,  "vel_pista": 7,  "preco": 20,  "comprado": False, "consumo": 0.05},
    {"nome": "Honda CBR 600 F4",  "ficheiro": "moto_cbr600f4",   "vel": 10, "vel_pista": 9,  "preco": 45,  "comprado": False, "consumo": 0.07},
    {"nome": "Triumph Thruxton",  "ficheiro": "moto_thruxton",   "vel": 11, "vel_pista": 10, "preco": 70,  "comprado": False, "consumo": 0.08},
    {"nome": "Kawasaki Z900",     "ficheiro": "moto_z900",       "vel": 12, "vel_pista": 12, "preco": 105, "comprado": False, "consumo": 0.10},
    {"nome": "Harley Fat Boy",    "ficheiro": "moto_fatboy",     "vel": 8,  "vel_pista": 13, "preco": 140, "comprado": False, "consumo": 0.09},
    {"nome": "BMW S1000 RR",      "ficheiro": "moto_s1000rr",    "vel": 14, "vel_pista": 15, "preco": 200, "comprado": False, "consumo": 0.13},
]

BANCO_MISSOES = [
    {"titulo": "Primeira Viagem", "desc": "Apanha um total de 5 moedas em jogo", "tipo": "moedas", "meta": 5, "recompensa": 15},
    {"titulo": "Desafiador de Asfalto", "desc": "Ultrapassa 20 obstáculos/carros", "tipo": "pontos", "meta": 20, "recompensa": 30},
    {"titulo": "Acelerado", "desc": "Usa o item Nitro (Boost) 3 vezes", "tipo": "boosts", "meta": 3, "recompensa": 40},
    {"titulo": "Rico da Estrada", "desc": "Acumula 25 moedas numa só corrida", "tipo": "moedas_corrida", "meta": 25, "recompensa": 60},
    {"titulo": "Piloto de Elite", "desc": "Ultrapassa 50 obstáculos no total", "tipo": "pontos", "meta": 50, "recompensa": 100},
    {"titulo": "Velocidade Noturna", "desc": "Apanha 10 moedas no total", "tipo": "moedas", "meta": 10, "recompensa": 35},
    {"titulo": "Mestre dos Desvios", "desc": "Ultrapassa 35 obstáculos/carros", "tipo": "pontos", "meta": 35, "recompensa": 50},
    {"titulo": "Turbo Humano", "desc": "Usa o item Nitro (Boost) 5 vezes", "tipo": "boosts", "meta": 5, "recompensa": 75},
]

MISSOES_ATIVAS = []
tempo_ultima_rotacao = None
moedas_totais = 0
recorde_metros = 0

progresso_missoes = {
    "boosts_usados": 0,
    "pontos_totais_acumulados": 0
}

def gerar_novas_missoes():
    global MISSOES_ATIVAS, tempo_ultima_rotacao
    selecionadas = random.sample(BANCO_MISSOES, min(4, len(BANCO_MISSOES)))
    MISSOES_ATIVAS = []
    for i, m in enumerate(selecionadas):
        MISSOES_ATIVAS.append({
            "id": f"m_{i}",
            "titulo": m["titulo"],
            "desc": m["desc"],
            "tipo": m["tipo"],
            "meta": m["meta"],
            "recompensa": m["recompensa"],
            "concluida": False,
            "progresso_atual": 0
        })
    tempo_ultima_rotacao = datetime.now()

def verificar_rotacao_missoes():
    global tempo_ultima_rotacao
    if tempo_ultima_rotacao is None:
        gerar_novas_missoes()
    else:
        if datetime.now() - tempo_ultima_rotacao >= timedelta(hours=12):
            gerar_novas_missoes()
            guardar_progresso()

def carregar_progresso():
    global moedas_totais, recorde_metros, progresso_missoes, MISSOES_ATIVAS, tempo_ultima_rotacao
    if os.path.exists(FICHEIRO_SAVE):
        try:
            with open(FICHEIRO_SAVE, "r") as f:
                linhas = [linha.strip() for linha in f.readlines()]
                if len(linhas) > 0:
                    moedas_totais = int(linhas[0])
                
                idx = 1
                for i in range(len(GARAGEM)):
                    if idx < len(linhas):
                        GARAGEM[i]["comprado"] = linhas[idx] == "True"
                        idx += 1

                if idx < len(linhas):
                    try:
                        recorde_metros = int(linhas[idx])
                        idx += 1
                    except Exception:
                        pass

                if idx < len(linhas) and linhas[idx] != "None":
                    try:
                        tempo_ultima_rotacao = datetime.fromisoformat(linhas[idx])
                    except Exception:
                        tempo_ultima_rotacao = None
                    idx += 1
                else:
                    idx += 1

                if idx < len(linhas):
                    try:
                        num_missoes = int(linhas[idx])
                        idx += 1
                        MISSOES_ATIVAS = []
                        for _ in range(num_missoes):
                            if idx + 6 < len(linhas):
                                titulo = linhas[idx]
                                desc = linhas[idx+1]
                                tipo = linhas[idx+2]
                                meta = int(linhas[idx+3])
                                recompensa = int(linhas[idx+4])
                                concluida = linhas[idx+5] == "True"
                                progresso_atual = int(linhas[idx+6])
                                MISSOES_ATIVAS.append({
                                    "titulo": titulo, "desc": desc, "tipo": tipo,
                                    "meta": meta, "recompensa": recompensa, 
                                    "concluida": concluida, "progresso_atual": progresso_atual
                                })
                                idx += 7
                    except Exception:
                        pass
                        
                if idx < len(linhas):
                    try:
                        progresso_missoes["boosts_usados"] = int(linhas[idx])
                        idx += 1
                    except Exception:
                        pass
                if idx < len(linhas):
                    try:
                        progresso_missoes["pontos_totais_acumulados"] = int(linhas[idx])
                        idx += 1
                    except Exception:
                        pass
        except Exception:
            pass

    if not MISSOES_ATIVAS:
        gerar_novas_missoes()
    else:
        verificar_rotacao_missoes()

def guardar_progresso():
    try:
        with open(FICHEIRO_SAVE, "w") as f:
            f.write(f"{moedas_totais}\n")
            for mota in GARAGEM:
                f.write(f"{mota['comprado']}\n")
            
            f.write(f"{recorde_metros}\n")
            
            tempo_str = tempo_ultima_rotacao.isoformat() if tempo_ultima_rotacao else "None"
            f.write(f"{tempo_str}\n")

            f.write(f"{len(MISSOES_ATIVAS)}\n")
            for missao in MISSOES_ATIVAS:
                f.write(f"{missao['titulo']}\n")
                f.write(f"{missao['desc']}\n")
                f.write(f"{missao['tipo']}\n")
                f.write(f"{missao['meta']}\n")
                f.write(f"{missao['recompensa']}\n")
                f.write(f"{missao['concluida']}\n")
                f.write(f"{missao['progresso_atual']}\n")

            f.write(f"{progresso_missoes['boosts_usados']}\n")
            f.write(f"{progresso_missoes['pontos_totais_acumulados']}\n")
    except Exception:
        pass

carregar_progresso()

def atualizar_progresso_missoes(tipo_evento, valor=1):
    global moedas_totais
    alterou = False
    for missao in MISSOES_ATIVAS:
        if not missao["concluida"]:
            if missao["tipo"] == tipo_evento:
                if tipo_evento == "moedas":
                    missao["progresso_atual"] += valor
                    if missao["progresso_atual"] >= missao["meta"]:
                        missao["concluida"] = True
                        moedas_totais += missao["recompensa"]
                        alterou = True
                elif tipo_evento == "pontos":
                    missao["progresso_atual"] = progresso_missoes["pontos_totais_acumulados"]
                    if missao["progresso_atual"] >= missao["meta"]:
                        missao["concluida"] = True
                        moedas_totais += missao["recompensa"]
                        alterou = True
                elif tipo_evento == "boosts":
                    missao["progresso_atual"] = progresso_missoes["boosts_usados"]
                    if missao["progresso_atual"] >= missao["meta"]:
                        missao["concluida"] = True
                        moedas_totais += missao["recompensa"]
                        alterou = True
                elif tipo_evento == "moedas_corrida":
                    if valor >= missao["meta"]:
                        missao["progresso_atual"] = valor
                        missao["concluida"] = True
                        moedas_totais += missao["recompensa"]
                        alterou = True
    if alterou:
        guardar_progresso()

def listar_imagens(pasta):
    if not os.path.exists(pasta):
        return []
    extensoes_validas = ('.png', '.jpg', '.jpeg', '.bmp', '.webp')
    ficheiros = [f for f in os.listdir(pasta) if f.lower().endswith(extensoes_validas)]
    ficheiros.sort()
    return ficheiros

def processar_imagem_mota(caminho):
    try:
        img = pygame.image.load(caminho).convert_alpha()
        rect_mota = img.get_bounding_rect()
        img_recortada = img.subsurface(rect_mota)
        proporcao = img_recortada.get_width() / img_recortada.get_height()

        h_garagem = 210
        w_garagem = max(70, int(h_garagem * proporcao))
        img_garagem = pygame.transform.smoothscale(img_recortada, (w_garagem, h_garagem))

        h_pista = 95
        w_pista = max(35, int(h_pista * proporcao))
        img_pista = pygame.transform.smoothscale(img_recortada, (w_pista, h_pista))
        return {"pista": img_pista, "garagem": img_garagem}
    except Exception:
        return None

def processar_imagem_obstaculo(caminho, larg, alt):
    try:
        img = pygame.image.load(caminho).convert_alpha()
        rect = img.get_bounding_rect()
        img_corte = img.subsurface(rect)
        return pygame.transform.smoothscale(img_corte, (larg, alt))
    except Exception:
        return None

IMAGENS_MOTAS = {}
for mota in GARAGEM:
    nome_ficheiro = mota["ficheiro"] + ".png"
    caminho_completo = os.path.join(PASTA_MOTAS, nome_ficheiro)
    if not os.path.exists(caminho_completo):
        for f in os.listdir(PASTA_MOTAS) if os.path.exists(PASTA_MOTAS) else []:
            if mota["ficheiro"] in f.lower():
                caminho_completo = os.path.join(PASTA_MOTAS, f)
                break
    if os.path.exists(caminho_completo):
        IMAGENS_MOTAS[mota["ficheiro"]] = processar_imagem_mota(caminho_completo)
    else:
        res_p = pygame.Surface((MOTO_W_PISTA, MOTO_H_PISTA), pygame.SRCALPHA)
        res_p.fill((0, 150, 255))
        res_g = pygame.Surface((MOTO_W_GARAGEM, MOTO_H_GARAGEM), pygame.SRCALPHA)
        res_g.fill((0, 150, 255))
        IMAGENS_MOTAS[mota["ficheiro"]] = {"pista": res_p, "garagem": res_g}

ficheiros_carros = listar_imagens(PASTA_CARROS)
IMAGENS_CARROS = []
IMG_PEDRA = None
IMG_OLEO = None
IMG_MOEDA = None
IMG_NITRO = None
IMG_BOMBA_GALP = None

for f in ficheiros_carros:
    caminho = os.path.join(PASTA_CARROS, f)
    nome_lower = f.lower()
    if "pedra" in nome_lower:
        IMG_PEDRA = processar_imagem_obstaculo(caminho, 45, 35)
    elif "oleo" in nome_lower or "óleo" in nome_lower or "barril" in nome_lower:
        IMG_OLEO = processar_imagem_obstaculo(caminho, 45, 55)
    elif "moeda" in nome_lower:
        IMG_MOEDA = processar_imagem_obstaculo(caminho, 34, 34)
    elif "nitro" in nome_lower:
        IMG_NITRO = processar_imagem_obstaculo(caminho, 40, 60)
    elif "bomba" in nome_lower or "galp" in nome_lower:
        IMG_BOMBA_GALP = processar_imagem_obstaculo(caminho, 90, 120)
    else:
        carro_img = processar_imagem_obstaculo(caminho, 50, 95)
        if carro_img:
            IMAGENS_CARROS.append(carro_img)

if not IMAGENS_CARROS:
    surf = pygame.Surface((50, 95), pygame.SRCALPHA)
    surf.fill((180, 40, 40))
    IMAGENS_CARROS.append(surf)

if not IMG_PEDRA:
    IMG_PEDRA = pygame.Surface((45, 35), pygame.SRCALPHA)
    pygame.draw.ellipse(IMG_PEDRA, CINZENTO_PEDRA, (0, 0, 45, 35))

if not IMG_OLEO:
    IMG_OLEO = pygame.Surface((45, 55), pygame.SRCALPHA)
    pygame.draw.rect(IMG_OLEO, (220, 160, 0), (0, 0, 45, 55), border_radius=8)

if not IMG_MOEDA:
    IMG_MOEDA = pygame.Surface((34, 34), pygame.SRCALPHA)
    pygame.draw.circle(IMG_MOEDA, AMARELO_OURO, (17, 17), 17)

if not IMG_NITRO:
    IMG_NITRO = pygame.Surface((34, 34), pygame.SRCALPHA)
    pygame.draw.circle(IMG_NITRO, VERMELHO, (17, 17), 17)

NIVEIS = [
    {"num": 1, "nome": "Autoestrada da Cidade", "piso": CINZENTO_ASFALTO, "borda": VERDE_RELVA, "meta": 15, "bônus_vel": 0},
    {"num": 2, "nome": "Rota do Deserto", "piso": (70, 60, 50), "borda": AMARELO_AREIA, "meta": 35, "bônus_vel": 3},
    {"num": 3, "nome": "Circuito Noturno", "piso": (20, 20, 35), "borda": (10, 10, 20), "meta": 70, "bônus_vel": 6},
]

carro_selecionado = 0

def desenhar_texto(texto, fonte, cor, x, y, centro=False):
    img = fonte.render(texto, True, cor)
    if centro:
        rect = img.get_rect(center=(x, y))
        janela.blit(img, rect)
    else:
        janela.blit(img, (x, y))

def menu_missoes():
    executando_missoes = True
    while executando_missoes:
        relogio.tick(60)
        verificar_rotacao_missoes()
        janela.fill((30, 30, 40))

        desenhar_texto("MISSÕES", fonte_g, AMARELO, LARGURA // 2, 40, centro=True)
        desenhar_texto("Novas missões a cada 12 horas", fonte_p, BRANCO, LARGURA // 2, 85, centro=True)

        y_pos = 135
        for missao in MISSOES_ATIVAS:
            cor_caixa = (45, 60, 45) if missao["concluida"] else (40, 40, 55)
            pygame.draw.rect(janela, cor_caixa, (40, y_pos, LARGURA - 80, 75), border_radius=8)
            
            cor_titulo = VERDE_RELVA if missao["concluida"] else AMARELO
            desenhar_texto(missao["titulo"], fonte_p, cor_titulo, 55, y_pos + 10)
            desenhar_texto(missao["desc"], fonte_p, BRANCO, 55, y_pos + 38)
            
            status_txt = f"CONCLUÍDA (+{missao['recompensa']}m)" if missao["concluida"] else f"Prémio: {missao['recompensa']} Moedas"
            cor_status = VERDE_RELVA if missao["concluida"] else AMARELO_OURO
            img_status = fonte_p.render(status_txt, True, cor_status)
            janela.blit(img_status, (LARGURA - 60 - img_status.get_width(), y_pos + 25))

            y_pos += 85

        desenhar_texto("Pressiona [ESC] para voltar à Garagem", fonte_p, BRANCO, LARGURA // 2, 630, centro=True)
        pygame.display.flip()

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                guardar_progresso()
                pygame.quit()
                sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    executando_missoes = False

def menu_garagem():
    global carro_selecionado, moedas_totais
    verificar_rotacao_missoes()
    em_garagem = True
    mensagem_alerta = ""
    tempo_alerta = 0

    while em_garagem:
        relogio.tick(60)
        janela.fill((30, 30, 40))

        desenhar_texto("GARAGEM DE MOTAS", fonte_g, AMARELO, LARGURA // 2, 40, centro=True)
        desenhar_texto(f"Moedas Disponíveis: {moedas_totais}", fonte_m, BRANCO, LARGURA // 2, 85, centro=True)

        mota_dados = GARAGEM[carro_selecionado]
        chave = mota_dados["ficheiro"]
        imagem_garagem = IMAGENS_MOTAS[chave]["garagem"]

        rect_mota = imagem_garagem.get_rect()
        rect_mota.center = (LARGURA // 2, 230)

        OFFSETS_X = {
            "moto_pcx_branca": -35,  
            "moto_yz450f_v2": 0,    
            "moto_cbr600f4": -35,    
            "moto_thruxton": 0,
            "moto_z900": 0,
            "moto_fatboy": 0,
            "moto_s1000rr": 0
        }
        rect_mota.x += OFFSETS_X.get(chave, 0)
        janela.blit(imagem_garagem, rect_mota)

        desenhar_texto(mota_dados["nome"], fonte_m, BRANCO, LARGURA // 2, 360, centro=True)
        desenhar_texto(f"Velocidade de Ponta: {mota_dados['vel_pista'] * 20} km/h", fonte_p, AMARELO, LARGURA // 2, 395, centro=True)
        desenhar_texto(f"Agilidade / Curva: {mota_dados['vel']}", fonte_p, BRANCO, LARGURA // 2, 420, centro=True)

        if mota_dados["comprado"]:
            desenhar_texto("[ EQUIPADA / SELECIONADA ]", fonte_p, VERDE_RELVA, LARGURA // 2, 460, centro=True)
        else:
            desenhar_texto(f"Preço: {mota_dados['preco']} Moedas", fonte_m, AMARELO, LARGURA // 2, 460, centro=True)
            desenhar_texto("Pressiona [ENTER] para Comprar", fonte_p, BRANCO, LARGURA // 2, 495, centro=True)

        desenhar_texto(f"Recorde de Distância: {recorde_metros} m", fonte_p, AMARELO_OURO, LARGURA // 2, 530, centro=True)
        desenhar_texto("Setas [<] e [>] Mudar Mota | [M] Missões", fonte_p, BRANCO, LARGURA // 2, 565, centro=True)

        if tempo_alerta > 0:
            desenhar_texto(mensagem_alerta, fonte_p, VERMELHO, LARGURA // 2, 600, centro=True)
            tempo_alerta -= 1
        else:
            desenhar_texto("Pressiona [ESPAÇO] para Iniciar a Viagem!", fonte_m, VERDE_RELVA, LARGURA // 2, 625, centro=True)

        pygame.display.flip()

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                guardar_progresso()
                pygame.quit()
                sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_RIGHT:
                    carro_selecionado = (carro_selecionado + 1) % len(GARAGEM)
                elif ev.key == pygame.K_LEFT:
                    carro_selecionado = (carro_selecionado - 1) % len(GARAGEM)
                elif ev.key == pygame.K_m:
                    menu_missoes()
                elif ev.key == pygame.K_RETURN and not mota_dados["comprado"]:
                    if moedas_totais >= mota_dados["preco"]:
                        moedas_totais -= mota_dados["preco"]
                        mota_dados["comprado"] = True
                        guardar_progresso()
                    else:
                        mensagem_alerta = "Moedas insuficientes!"
                        tempo_alerta = 90
                elif ev.key == pygame.K_SPACE:
                    if mota_dados["comprado"]:
                        em_garagem = False
                    else:
                        mensagem_alerta = "Precisas de comprar esta mota primeiro!"
                        tempo_alerta = 90

def jogar():
    global moedas_totais, recorde_metros

    mota_dados = GARAGEM[carro_selecionado]
    chave = mota_dados["ficheiro"]
    imagem_pista = IMAGENS_MOTAS[chave]["pista"]

    mota_w = imagem_pista.get_width()
    mota_h = imagem_pista.get_height()
    
    jogador_x = LARGURA // 2 - mota_w // 2
    jogador_y = ALTURA - mota_h - 30
    vel_agilidade = mota_dados["vel"]
    vel_pista_base = mota_dados["vel_pista"]
    deslizamento = 0

    boost_ativo = False
    tempo_boost = 0

    combustivel = 100.0
    taxa_consumo_base = mota_dados["consumo"]
    abastecendo = False

    nivel_atual_idx = 0
    pontos = 0
    moedas_corrida = 0
    
    metros_percorridos = 0.0
    bateu_recorde_nesta_corrida = False

    obstaculos = []
    moedas_pista = []
    nitros_pista = []
    postos_gasolina = []
    
    tempo_spawns = 0
    tempo_posto_spawn = 0

    estrada_y = 0
    game_over = False
    executando = True

    def menu_pausa():
        global moedas_totais
        pausado = True
        while pausado:
            relogio.tick(60)
            
            s = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            s.fill((0, 0, 0, 180))
            janela.blit(s, (0, 0))

            pygame.draw.rect(janela, PRETO, (LARGURA // 2 - 160, ALTURA // 2 - 110, 320, 220), border_radius=15)
            pygame.draw.rect(janela, AMARELO, (LARGURA // 2 - 160, ALTURA // 2 - 110, 320, 220), width=3, border_radius=15)

            desenhar_texto("JOGO EM PAUSA", fonte_m, AMARELO, LARGURA // 2, ALTURA // 2 - 70, centro=True)
            desenhar_texto("[C] Continuar", fonte_p, BRANCO, LARGURA // 2, ALTURA // 2 - 15, centro=True)
            desenhar_texto("[G] Ir para Garagem", fonte_p, BRANCO, LARGURA // 2, ALTURA // 2 + 25, centro=True)
            desenhar_texto("[S] Sair do Jogo", fonte_p, VERMELHO, LARGURA // 2, ALTURA // 2 + 65, centro=True)

            pygame.display.flip()

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    moedas_totais += moedas_corrida
                    atualizar_progresso_missoes("moedas_corrida", moedas_corrida)
                    guardar_progresso()
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_c:
                        pausado = False
                    elif ev.key == pygame.K_g:
                        moedas_totais += moedas_corrida
                        atualizar_progresso_missoes("moedas_corrida", moedas_corrida)
                        guardar_progresso()
                        return "garagem"
                    elif ev.key == pygame.K_s:
                        moedas_totais += moedas_corrida
                        atualizar_progresso_missoes("moedas_corrida", moedas_corrida)
                        guardar_progresso()
                        pygame.quit()
                        sys.exit()
        return "continuar"

    while executando:
        relogio.tick(60)
        dados_nivel = NIVEIS[nivel_atual_idx]

        bonus_velocidade_atual = dados_nivel["bônus_vel"] + (5 if boost_ativo else 0)
        vel_pista_efetiva = 0 if abastecendo else (vel_pista_base + bonus_velocidade_atual)

        if boost_ativo:
            tempo_boost -= 1
            if tempo_boost <= 0:
                boost_ativo = False

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                moedas_totais += moedas_corrida
                atualizar_progresso_missoes("moedas_corrida", moedas_corrida)
                guardar_progresso()
                pygame.quit()
                sys.exit()
            if ev.type == pygame.KEYDOWN:
                if game_over:
                    if ev.key == pygame.K_r:
                        moedas_totais += moedas_corrida
                        atualizar_progresso_missoes("moedas_corrida", moedas_corrida)
                        guardar_progresso()
                        return jogar()
                    elif ev.key == pygame.K_g:
                        moedas_totais += moedas_corrida
                        atualizar_progresso_missoes("moedas_corrida", moedas_corrida)
                        guardar_progresso()
                        return "garagem"
                else:
                    if ev.key == pygame.K_p:
                        resultado_pausa = menu_pausa()
                        if resultado_pausa == "garagem":
                            return "garagem"

        if not game_over:
            teclas = pygame.key.get_pressed()

            if abastecendo:
                combustivel += 0.8
                if combustivel >= 100.0:
                    combustivel = 100.0
                    abastecendo = False
            else:
                if vel_pista_efetiva > 0:
                    metros_percorridos += vel_pista_efetiva * 0.35

                    fator_boost = 1.8 if boost_ativo else 1.0
                    gasto_atual = taxa_consumo_base * fator_boost
                    
                    combustivel -= gasto_atual
                    if combustivel <= 0:
                        combustivel = 0
                        game_over = True
                        if int(metros_percorridos) > recorde_metros:
                            recorde_metros = int(metros_percorridos)
                            bateu_recorde_nesta_corrida = True
                        moedas_totais += moedas_corrida
                        atualizar_progresso_missoes("moedas_corrida", moedas_corrida)
                        guardar_progresso()

            permite_berma_esq = False
            permite_berma_dir = False
            rect_jogador_temporario = pygame.Rect(jogador_x, jogador_y, mota_w, mota_h)
            
            for posto in postos_gasolina:
                if abs(posto.centery - rect_jogador_temporario.centery) < 250:
                    if posto.x < LARGURA // 2:
                        permite_berma_esq = True
                    else:
                        permite_berma_dir = True

            limite_esq = ESTRADA_ESQ if not permite_berma_esq else (ESTRADA_ESQ - 25)
            limite_dir = (ESTRADA_ESQ + ESTRADA_LARGURA - mota_w) if not permite_berma_dir else (ESTRADA_ESQ + ESTRADA_LARGURA + 25 - mota_w)

            if deslizamento > 0:
                jogador_x += random.choice([-5, 5])
                deslizamento -= 1
            else:
                if not abastecendo:
                    if teclas[pygame.K_LEFT] and jogador_x > limite_esq:
                        jogador_x -= vel_agilidade
                    if teclas[pygame.K_RIGHT] and jogador_x < limite_dir:
                        jogador_x += vel_agilidade

            # Só gera novos itens e postos se NÃO estiver a abastecer
            if not abastecendo:
                tempo_posto_spawn += 1
                if tempo_posto_spawn > 450:
                    lado_escolhido = random.choice(["esq", "dir"])
                    if lado_escolhido == "esq":
                        posto_rect = pygame.Rect(30, -150, 90, 120)
                    else:
                        posto_rect = pygame.Rect(LARGURA - 120, -150, 90, 120)
                    postos_gasolina.append(posto_rect)
                    tempo_posto_spawn = 0

                tempo_spawns += 1
                if tempo_spawns > max(28, 55 - vel_pista_efetiva * 2):
                    tempo_spawns = 0
                    chance = random.random()

                    if chance < 0.12 and len(nitros_pista) == 0:
                        nitro_x = random.randint(ESTRADA_ESQ, ESTRADA_ESQ + ESTRADA_LARGURA - 34)
                        novo_nitro = pygame.Rect(nitro_x, -35, 34, 34)
                        pode_spawnar = True
                        for obs in obstaculos:
                            if novo_nitro.colliderect(obs["rect"].inflate(10, 20)):
                                pode_spawnar = False
                                break
                        for moeda in moedas_pista:
                            if novo_nitro.colliderect(moeda.inflate(10, 20)):
                                pode_spawnar = False
                                break
                        if pode_spawnar:
                            nitros_pista.append(novo_nitro)

                    elif chance < 0.45:
                        moeda_x = random.randint(ESTRADA_ESQ, ESTRADA_ESQ + ESTRADA_LARGURA - 34)
                        nova_moeda = pygame.Rect(moeda_x, -35, 34, 34)
                        pode_spawnar = True
                        for obs in obstaculos:
                            if nova_moeda.colliderect(obs["rect"].inflate(10, 20)):
                                pode_spawnar = False
                                break
                        for nitro in nitros_pista:
                            if nova_moeda.colliderect(nitro.inflate(10, 20)):
                                pode_spawnar = False
                                break
                        if pode_spawnar:
                            moedas_pista.append(nova_moeda)

                    else:
                        tipo = random.choice(["carro", "carro", "carro", "oleo", "pedra"])
                        obs_x = random.randint(ESTRADA_ESQ, ESTRADA_ESQ + ESTRADA_LARGURA - 50)

                        if tipo == "carro":
                            novo_rect = pygame.Rect(obs_x, -120, 50, 95)
                            img_carro = random.choice(IMAGENS_CARROS)
                            novo_obs = {"rect": novo_rect, "tipo": "carro", "img": img_carro, "vel_extra": random.randint(1, 3)}
                        elif tipo == "oleo":
                            novo_rect = pygame.Rect(obs_x, -80, 45, 55)
                            novo_obs = {"rect": novo_rect, "tipo": "oleo", "img": IMG_OLEO, "vel_extra": 0}
                        else:
                            novo_rect = pygame.Rect(obs_x, -70, 45, 35)
                            novo_obs = {"rect": novo_rect, "tipo": "pedra", "img": IMG_PEDRA, "vel_extra": 0}

                        pode_spawnar = True
                        for obs in obstaculos:
                            if novo_obs["rect"].colliderect(obs["rect"].inflate(15, 40)):
                                pode_spawnar = False
                                break
                        for moeda in moedas_pista:
                            if novo_obs["rect"].colliderect(moeda.inflate(15, 40)):
                                pode_spawnar = False
                                break
                        for nitro in nitros_pista:
                            if novo_obs["rect"].colliderect(nitro.inflate(15, 40)):
                                pode_spawnar = False
                                break
                        
                        if pode_spawnar:
                            obstaculos.append(novo_obs)

            # Só move as faixas centrais da estrada se NÃO estiver a abastecer
            if not abastecendo:
                estrada_y = (estrada_y + vel_pista_efetiva) % 40
            
            rect_jogador = pygame.Rect(jogador_x + 12, jogador_y + 12, mota_w - 24, mota_h - 24)

            for posto in postos_gasolina[:]:
                posto.y += vel_pista_efetiva
                if rect_jogador.colliderect(posto):
                    abastecendo = True
                if posto.y > ALTURA:
                    postos_gasolina.remove(posto)

            for moeda in moedas_pista[:]:
                moeda.y += vel_pista_efetiva
                if rect_jogador.colliderect(moeda):
                    moedas_corrida += 1
                    atualizar_progresso_missoes("moedas", 1)
                    moedas_pista.remove(moeda)
                elif moeda.y > ALTURA:
                    moedas_pista.remove(moeda)

            for nitro in nitros_pista[:]:
                nitro.y += vel_pista_efetiva
                if rect_jogador.colliderect(nitro):
                    boost_ativo = True
                    tempo_boost = 300  
                    progresso_missoes["boosts_usados"] += 1
                    atualizar_progresso_missoes("boosts")
                    nitros_pista.remove(nitro)
                elif nitro.y > ALTURA:
                    nitros_pista.remove(nitro)

            # LÓGICA DE MOVIMENTO DOS CARROS E OBSTÁCULOS
            for i, obs in enumerate(obstaculos):
                if abastecendo:
                    # Durante o abastecimento, a velocidade de todos os obstáculos fica completamente a 0
                    vel_atual_obs = 0
                else:
                    vel_atual_obs = vel_pista_efetiva - obs["vel_extra"]
                    
                    if obs["tipo"] == "carro":
                        for j, outro_obs in enumerate(obstaculos):
                            if i != j and outro_obs["tipo"] == "carro":
                                if abs(obs["rect"].centerx - outro_obs["rect"].centerx) < 45:
                                    if outro_obs["rect"].y < obs["rect"].y and (obs["rect"].y - outro_obs["rect"].y) < 110:
                                        vel_atual_obs = min(vel_atual_obs, vel_pista_efetiva - outro_obs["vel_extra"])

                        for outro_obs in obstaculos:
                            if outro_obs["tipo"] in ["pedra", "oleo"]:
                                if abs(obs["rect"].centerx - outro_obs["rect"].centerx) < 40:
                                    if outro_obs["rect"].y > obs["rect"].y and (outro_obs["rect"].y - obs["rect"].y) < 110:
                                        vel_atual_obs = min(vel_atual_obs, vel_pista_efetiva)

                obs["rect"].y += vel_atual_obs

            for obs in obstaculos[:]:
                if obs["rect"].y > ALTURA:
                    obstaculos.remove(obs)
                    pontos += 1
                    progresso_missoes["pontos_totais_acumulados"] += 1
                    atualizar_progresso_missoes("pontos")

                    if pontos >= dados_nivel["meta"] and nivel_atual_idx < len(NIVEIS) - 1:
                        nivel_atual_idx += 1

                if obs["tipo"] == "carro":
                    rect_obs_real = pygame.Rect(obs["rect"].x + 8, obs["rect"].y + 8, obs["rect"].width - 16, obs["rect"].height - 16)
                else:
                    rect_obs_real = obs["rect"]

                if rect_jogador.colliderect(rect_obs_real):
                    if obs["tipo"] in ["carro", "pedra"]:
                        game_over = True
                        dist_atual_int = int(metros_percorridos)
                        if dist_atual_int > recorde_metros:
                            recorde_metros = dist_atual_int
                            bateu_recorde_nesta_corrida = True
                        moedas_totais += moedas_corrida
                        atualizar_progresso_missoes("moedas_corrida", moedas_corrida)
                        guardar_progresso()
                    elif obs["tipo"] == "oleo":
                        deslizamento = 25
                        obstaculos.remove(obs)

        janela.fill(dados_nivel["borda"])

        pygame.draw.rect(janela, dados_nivel["piso"], (ESTRADA_ESQ, 0, ESTRADA_LARGURA, ALTURA))
        
        for i in range(-40, ALTURA + 40, 40):
            pygame.draw.rect(janela, BRANCO, (LARGURA // 2 - 5, i + estrada_y, 10, 20))

        for posto in postos_gasolina:
            if IMG_BOMBA_GALP:
                janela.blit(IMG_BOMBA_GALP, posto.topleft)
            else:
                pygame.draw.rect(janela, AMARELO, posto, border_radius=8)
                pygame.draw.rect(janela, PRETO, posto, 3, border_radius=8)
                desenhar_texto("POSTO", fonte_p, PRETO, posto.centerx, posto.centery - 10, centro=True)
                desenhar_texto("GALP", fonte_p, PRETO, posto.centerx, posto.centery + 10, centro=True)

        for moeda in moedas_pista:
            janela.blit(IMG_MOEDA, moeda.topleft)

        for nitro in nitros_pista:
            janela.blit(IMG_NITRO, nitro.topleft)

        for obs in obstaculos:
            janela.blit(obs["img"], obs["rect"].topleft)

        janela.blit(imagem_pista, (jogador_x, jogador_y))

        desenhar_texto(f"Nível: {dados_nivel['nome']}", fonte_p, BRANCO, 15, 15)
        desenhar_texto(f"Distância: {int(metros_percorridos)} m", fonte_p, BRANCO, 15, 45)
        desenhar_texto(f"Moedas: {moedas_corrida}", fonte_p, AMARELO_OURO, 15, 75)

        desenhar_texto("Combustível:", fonte_p, BRANCO, 350, 15)
        pygame.draw.rect(janela, PRETO, (350, 45, 150, 20), border_radius=5)
        cor_combustivel = VERDE_RELVA if combustivel > 30 else VERMELHO
        pygame.draw.rect(janela, cor_combustivel, (350, 45, int(150 * (combustivel / 100)), 20), border_radius=5)

        if abastecendo:
            desenhar_texto("A ENCHER O BICHO...", fonte_m, AMARELO, LARGURA // 2, 160, centro=True)

        if game_over:
            s = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            s.fill((0, 0, 0, 200))
            janela.blit(s, (0, 0))
            
            desenhar_texto("JÁ FOSTE ZÉ", fonte_g, VERMELHO, LARGURA // 2, ALTURA // 2 - 110, centro=True)
            
            if bateu_recorde_nesta_corrida:
                desenhar_texto("NOVO RECORDE DE DISTÂNCIA!", fonte_m, AMARELO, LARGURA // 2, ALTURA // 2 - 55, centro=True)
            
            desenhar_texto(f"Metros percorridos: {int(metros_percorridos)} m", fonte_m, BRANCO, LARGURA // 2, ALTURA // 2 - 15, centro=True)
            desenhar_texto(f"Moedas ganhas: {moedas_corrida}", fonte_p, AMARELO_OURO, LARGURA // 2, ALTURA // 2 + 30, centro=True)
            
            desenhar_texto("Pressiona [R] para Recomeçar", fonte_p, BRANCO, LARGURA // 2, ALTURA // 2 + 80, centro=True)
            desenhar_texto("Pressiona [G] para ir à Garagem", fonte_p, BRANCO, LARGURA // 2, ALTURA // 2 + 115, centro=True)

        pygame.display.flip()

while True:
    menu_garagem()
    resultado = jogar()
    if resultado == "garagem":
        continue