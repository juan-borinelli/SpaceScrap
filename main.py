from dataclasses import dataclass
import pyxel
import math
import random

#CORES permitidas: 
#COLOR_BLACK
#COLOR_NAVY
#COLOR_PURPLE
#COLOR_GREEN
#COLOR_BROWN
#COLOR_DARK_BLUE
#COLOR_LIGHT_BLUE
#COLOR_WHITE
#COLOR_RED
#COLOR_ORANGE
#COLOR_YELLOW
#COLOR_LIME
#COLOR_CYAN
#COLOR_GRAY
#COLOR_PINK
#COLOR_PEACH

#Classe que define as mercadorias para pontuação
#Devem ser coletadas pelo jogador
@dataclass
class Merch:
    x:int
    y:int
    points:int
    vx:float = 0
    vy:float = 0

    def get_color(self):
        match self.points:
            case 10:
                return pyxel.COLOR_CYAN
            case 20:
                return pyxel.COLOR_LIME
            case 40:
                return pyxel.COLOR_PINK
            case 80:
                return pyxel.COLOR_PEACH
            case -10:
                return pyxel.COLOR_DARK_BLUE
            case -30:
                return pyxel.COLOR_ORANGE
            case -50:
                return pyxel.COLOR_RED
            case _:
                return "Unknown Status"

# Classe para as informações das naves
@dataclass
class Ship:
    x:int
    y:int
    rotation: float = 0 #angulo de rotação (radianos)
    rotation_dir: int = 0 # -1=esquerda, 0=sem rotação, 1=direita
    acceleration: int = 0
    exploded:bool = False
    explosion_timer:int = 0
    points:int = 0
    lives:int = 3
    
##########################
### Definição de constantes para configuração
##########################
#COnstantes para configuração de explosão da nave
EXPLOSION_DURATION = 30
#Constantes para configuração do movimento das naves
SHIP_RADIUS = 7 #alteração do raio da nave para que seja proporcional ao tamanho da imagem
ROTATION_SPEED = 0.2
TOP_SPEED = 10
MAX_ACCELERATION = 3
ACCELERATION_DELTA = 0.2
#Constantes para definição da estrela
STAR_POSITION = { 'x': 150, 'y': 150 }
STAR_SCALE = 5
STAR_RADIUS = 7.5 * STAR_SCALE #alteração do raio da estrela para que seja proporcional ao tamanho da imagem
STAR_COLOR = '#F5A927'
MERCH_RADIUS = 4

# Gravidade
G_MERCH = 0.0009
G_SHIP = 0.1
DAMPING = 0.98
MERCH_MAX_SPEED = 2

# Constantes para desenho da nave em miniatura
LIFE_ICON_SCALE = 0.5
LIFE_ICON_SPACING = 12

#Definições de pontuação para distribuição aleatória
POINTS = [10,20,-10,40,-30,80,-50]
WEIGHTS = [10,11,20,21,40,41,42]
WEIGHT_BUDGET = 1000

#Mercadorias que podem ser coletadas pelo jogador
MERCHS_IN_PLAY = []

auditoria = { 'dv':{},'np':{} }

#################################
### Funções para o controle da movimentação das naves
#################################
def set_rotation(ship, direction) :
    if ship.rotation_dir == direction :
        return
    if ship.rotation_dir == -direction :
        ship.rotation_dir = 0
    else:
        ship.rotation_dir = direction

def unset_rotation(ship, direction) :
    if ship.rotation_dir == direction :
        ship.rotation_dir = 0
    elif ship.rotation_dir == -direction :
        return
    
def rotate_ship(ship):
    if ship.rotation_dir != 0:
        ship.rotation += ship.rotation_dir*ROTATION_SPEED

def move_ship(ship):
    #TO-DO: Implementar gravidade da estrela puxando a nave
    #Propulsores da nave
    # Vetor que determina a direção de movimento da nave
    direction_vec = { 'x': math.cos(ship.rotation), 'y': math.sin(ship.rotation) }

    if ship.acceleration > 0:
        g = gravity_vector(ship.x, ship.y, G_SHIP)
        direction_vec['x'] += g['x']
        direction_vec['y'] += g['y']

    auditoria['dv'] = direction_vec
    ship.x += direction_vec['x'] * ship.acceleration 
    ship.y += direction_vec['y'] * ship.acceleration

# Função que calcula o vetor de gravidade da estrela em relação a um ponto (x,y)
def gravity_vector(x, y, g):
    dx = STAR_POSITION['x'] - x
    dy = STAR_POSITION['y'] - y
    d = math.sqrt(dx**2 + dy**2)
    if d == 0:
        return {'x': 0, 'y': 0}
    return {'x': (dx / d) * g, 'y': (dy / d) * g}

def set_acceleration(ship, magnitude):
    ship.acceleration += magnitude * ACCELERATION_DELTA
    if ship.acceleration > MAX_ACCELERATION :
        ship.acceleration = MAX_ACCELERATION
    elif (ship.acceleration < 0):
        ship.acceleration = 0.5

def draw_lives(ship):
    for i in range(ship.lives):
        x = 10 + i * LIFE_ICON_SPACING
        y = 20
        pyxel.blt(x, y, 0, 8, 8, 16, 16, colkey=0, scale=LIFE_ICON_SCALE)

#####################
#### Funções de inicialização das Mercadorias (pontos)
#####################
# Seleção aleatória com base em pesos
def select_points():
    total = 0
    for w in WEIGHTS:
        total += w
    # Número aleatório [1, total]
    rd = random.randint(1,total)
    cursor = 0
    for i in range(len(WEIGHTS)):
        cursor += WEIGHTS[i]
        if (cursor >= rd):
            return (POINTS[i],WEIGHTS[i])
    return -10
    
def spawn_scrap():
    budget = WEIGHT_BUDGET
    while budget > 0:
        p,w = select_points()
        scrap = Merch(random.randint(0,300),random.randint(0,300),p)
        MERCHS_IN_PLAY.append(scrap)
        budget -= w

#####################
#### Funções de movimentação das Mercadorias
#####################

# Movimentação das mercadorias pós gravidade
def move_scrap(scrap):
    g = gravity_vector(scrap.x, scrap.y, G_MERCH)
    scrap.vx = (scrap.vx + g['x']) * DAMPING
    scrap.vy = (scrap.vy + g['y']) * DAMPING

    speed = math.sqrt(scrap.vx**2 + scrap.vy**2)
    if speed > MERCH_MAX_SPEED:
        scrap.vx = (scrap.vx / speed) * MERCH_MAX_SPEED
        scrap.vy = (scrap.vy / speed) * MERCH_MAX_SPEED

    scrap.x -= scrap.vx
    scrap.y -= scrap.vy

###########################
#### Funções para verificação de colisões
###########################

#Verifica colisões das mercadorias
def check_scrap_collision(ship):
    #TO-DO: Verifica se a nave encostou nas cargas
    #TO-DO: Verifica se as cargas encostaram na estrela
    #RETORNA: Lista de Merchs pegos pela nave, lista de Merchs engolidos pela estrela
    coletados = []
    engolidos = []

    for scrap in MERCHS_IN_PLAY:
        # Distância entre a mercadoria e a nave
        dx_ship = scrap.x - ship.x
        dy_ship = scrap.y - ship.y
        dist_ship = math.sqrt(dx_ship**2 + dy_ship**2)

        # Distância entre a mercadoria e a estrela
        dx_star = scrap.x - STAR_POSITION['x']
        dy_star = scrap.y - STAR_POSITION['y']
        dist_star = math.sqrt(dx_star**2 + dy_star**2)

        # Verifica se a mercadoria está no raio da nave e da um append caso sim
        if dist_ship < (SHIP_RADIUS + MERCH_RADIUS):
            coletados.append(scrap)
        # Verifica se a mercadoria está no raio da estrela e da um append caso sim
        elif dist_star < (STAR_RADIUS + MERCH_RADIUS):
            engolidos.append(scrap)

    # Exclusão das mercadorias coletadas ou engolidas
    for scrap in coletados:
        MERCHS_IN_PLAY.remove(scrap)
    for scrap in engolidos:
        MERCHS_IN_PLAY.remove(scrap)

    return coletados, engolidos
    
# Verifica colisões da nave
def check_collisions(ship):
    #diferença de tamanho entre nave e estrela
    dx = STAR_POSITION['x'] - ship.x
    dy = STAR_POSITION['y'] - ship.y
    distance = math.sqrt(dx**2 + dy**2)

    #verifica se a diferenca de tamanho é menor que a soma dos raios da nave e da estrela
    if distance < (STAR_RADIUS + SHIP_RADIUS):
        return "star"
    
    # 2. Colisão com as bordas da tela
    if ship.x - SHIP_RADIUS < 0 or ship.x + SHIP_RADIUS >= 300:
        return "border"
    if ship.y - SHIP_RADIUS < 0 or ship.y + SHIP_RADIUS >= 300:
        return "border"

    return None


######################
### Classe principal da game engine
######################
class App:
    c_needle = Ship(50,50)
    c_wedge = Ship(250,250)

    def __init__(self):
        pyxel.init(300, 300)
        pyxel.load("my_resource.pyxres")
        self.x = 0
        spawn_scrap()
        pyxel.run(self.update, self.draw)

    def restart_game(self):
        self.c_needle.x = 50
        self.c_needle.y = 50
        self.c_needle.rotation = 0
        self.c_needle.acceleration = 0
        self.c_needle.exploded = False
        self.c_needle.points = 0
        self.c_needle.lives = 3
        MERCHS_IN_PLAY.clear()
        spawn_scrap()

    # Função de desenho da tela de GAME OVER e EXPLOSÃO da nave
    def draw(self):
        pyxel.cls(0)

        # Tela de GAME OVER
        if self.c_needle.lives <= 0:
            pyxel.text(125, 140, "GAME OVER", pyxel.COLOR_RED)
            pyxel.text(105, 150, f"Pontuacao final: {self.c_needle.points}", pyxel.COLOR_WHITE)
            pyxel.text(95, 160, "Pressione R para reiniciar", pyxel.COLOR_YELLOW)
            return

        needle = self.c_needle
        wedge = self.c_wedge
        pyxel.blt(STAR_POSITION['x'] - 8, STAR_POSITION['y'] - 8, 0, 24, 0, 16, 16, scale=STAR_SCALE)
        pyxel.circb(STAR_POSITION['x'], STAR_POSITION['y'], STAR_RADIUS, pyxel.COLOR_LIME)

        if needle.exploded:
            # Desenha partículas que encolhem conforme o timer diminui
            progress = needle.explosion_timer / EXPLOSION_DURATION
            for i in range(8):
                angle = (i / 8) * 2 * math.pi
                offset = (1 - progress) * 15
                px = needle.x + math.cos(angle) * offset
                py = needle.y + math.sin(angle) * offset
                radius = 3 * progress
                pyxel.circ(px, py, radius, pyxel.COLOR_ORANGE)
        else:
            # alteração feita no x, y de needle para que o ponto central da nave seja o ponto de rotação
            pyxel.blt(needle.x - 8, needle.y - 8, 0, 8, 8, 16, 16, rotate=math.degrees(needle.rotation)+90, colkey=0)
            pyxel.circb(needle.x, needle.y, SHIP_RADIUS, pyxel.COLOR_LIME) #circulo verde para teste de centralidade da nave

        for scrap in MERCHS_IN_PLAY:
            pyxel.circ(scrap.x, scrap.y, 2, col=scrap.get_color())

        draw_lives(needle)
        pyxel.text(10, 12, f"Pontos: {needle.points}", pyxel.COLOR_WHITE)
        
    # Processa a entrada de teclado do usuário
    def processa_teclado(self):
        if pyxel.btn(pyxel.KEY_W) or pyxel.btn(pyxel.KEY_UP):
            set_acceleration(self.c_needle, 1)
        elif pyxel.btn(pyxel.KEY_S) or pyxel.btn(pyxel.KEY_DOWN):
            set_acceleration(self.c_needle, -1)
        if pyxel.btn(pyxel.KEY_A) or pyxel.btn(pyxel.KEY_LEFT):
            set_rotation(self.c_needle, -1)
        elif pyxel.btn(pyxel.KEY_D) or pyxel.btn(pyxel.KEY_RIGHT):
            set_rotation(self.c_needle, 1)

        if not pyxel.btn(pyxel.KEY_A) and not pyxel.btn(pyxel.KEY_LEFT):
            unset_rotation(self.c_needle, -1)
        if not pyxel.btn(pyxel.KEY_D) and not pyxel.btn(pyxel.KEY_RIGHT):
            unset_rotation(self.c_needle, 1)

    #Atualiza as informações do jogo ANTES de desenhar cada frame
    def update(self):
        # Se o jogo acabou, só espera o jogador reiniciar
        if self.c_needle.lives <= 0:
            if pyxel.btnp(pyxel.KEY_R):
                self.restart_game()
            return
        
        # Se a nave explodiu, diminui o timer de explosão e reseta a nave quando o timer chega a 0
        if self.c_needle.exploded:
            self.c_needle.explosion_timer -= 1
            if self.c_needle.explosion_timer <= 0:
                self.c_needle.exploded = False
                self.c_needle.x = 50
                self.c_needle.y = 50
                self.c_needle.rotation = 0
                self.c_needle.acceleration = 0
            return
        
        # parte normal de jogo
        self.processa_teclado()
        rotate_ship(self.c_needle)
        move_ship(self.c_needle)

        for scrap in MERCHS_IN_PLAY:
            move_scrap(scrap)
        if MERCHS_IN_PLAY == []:
            spawn_scrap()

        #verifica colisões da nave com a estrela e com as bordas da tela
        resultado = check_collisions(self.c_needle)

        coletados, engolidos = check_scrap_collision(self.c_needle)
        for scrap in coletados:
            self.c_needle.points += scrap.points


        #caso tenha ocorrido colisão, diminui a vida da nave
        if resultado is not None:
            #print("Colidiu", resultado) # teste de recebimento de colisão e tipo de colisão
            self.c_needle.lives -= 1
            self.c_needle.exploded = True
            self.c_needle.explosion_timer = EXPLOSION_DURATION
        # Mover as caixas
        
    
App()
