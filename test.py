import pygame as pg
import math
import random

# inicio

pg.init()

try:
    pg.mixer.music.load("musica/minero.mp3") 
    pg.mixer.music.set_volume(0.5) 
    pg.mixer.music.play(-1) 
except pg.error as e:
    print(f"No se pudo cargar el audio: {e}")

ANCHO, ALTO = 800, 600
ventana = pg.display.set_mode((ANCHO, ALTO))
pg.display.set_caption("Batalla Final - Modo Difícil")
reloj = pg.time.Clock()
FPS = 60

COLOR_BLANCO = (255, 255, 255)
COLOR_NEGRO = (0, 0, 0)
COLOR_ROJO = (255, 50, 50) 

fuente_UI = pg.font.SysFont("Arial", 24, bold=True)
fuente_GameOver = pg.font.SysFont("Arial", 64, bold=True)

try:
    mi_imagen = pg.image.load("images/doggy.jpg").convert_alpha()
    mi_imagen = pg.transform.scale(mi_imagen, (ANCHO, ALTO))

    cursor_img = pg.image.load("images/cursor.png").convert_alpha()
    cursor_img = pg.transform.scale(cursor_img, (40, 40)) 

    papa_img = pg.image.load("images/papas.png").convert_alpha()
    papa_img = pg.transform.scale(papa_img, (15, 20)) 

    enemigo_img = pg.image.load("images/enemigopurpura.png").convert_alpha()
    enemigo_img = pg.transform.scale(enemigo_img, (120, 120)) 

    diamante_img = pg.image.load("images/diamantes.png").convert_alpha()
    diamante_img = pg.transform.scale(diamante_img, (20, 20))
except FileNotFoundError as e:
    print(f"Error cargando imágenes.\nError: {e}")
    pg.quit()
    exit()

cursor_x, cursor_y = ANCHO // 2 - 20, ALTO - 100
velocidad_jugador = 6 

jugador_vidas_max = 3
jugador_vidas = jugador_vidas_max
invencible_timer = 0 
invencible_duracion = 90 

proyectiles = [] 
velocidad_papa = 12
cooldown_disparo_max = 6 
cooldown_disparo = 0

enemigo_x, enemigo_y = ANCHO // 2 - 60, 50
enemigo_ancho, enemigo_alto = 120, 120
enemigo_vel_base = 3 
enemigo_direccion = 1 

enemigo_vida_max = 3000 
enemigo_vida = enemigo_vida_max

balas_jefe = []
timer_ataque = 0
ESTADO_NORMAL = 0
ESTADO_HELICE = 1
ESTADO_DESESPERACION = 2
ia_estado = ESTADO_NORMAL

running = True
game_over = False
victoria = False

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False
        
    if not game_over and not victoria:
        if cooldown_disparo > 0: cooldown_disparo -= 1
        if invencible_timer > 0: invencible_timer -= 1
        timer_ataque += 1

        vida_porcentaje = enemigo_vida / enemigo_vida_max
        if vida_porcentaje > 0.6:
            ia_estado = ESTADO_NORMAL
        elif vida_porcentaje > 0.3:
            ia_estado = ESTADO_HELICE
        else:
            ia_estado = ESTADO_DESESPERACION

        teclas = pg.key.get_pressed()
        if teclas[pg.K_LEFT]: cursor_x -= velocidad_jugador
        if teclas[pg.K_RIGHT]: cursor_x += velocidad_jugador
        if teclas[pg.K_UP]: cursor_y -= velocidad_jugador
        if teclas[pg.K_DOWN]: cursor_y += velocidad_jugador

        cursor_x = max(0, min(cursor_x, ANCHO - 40))
        cursor_y = max(0, min(cursor_y, ALTO - 40))
        player_rect = pg.Rect(cursor_x, cursor_y, 40, 40)

        if cooldown_disparo == 0:
            proyectiles.append({'x': cursor_x + 12, 'y': cursor_y - 20})
            cooldown_disparo = cooldown_disparo_max

        if enemigo_vida > 0:
            centro_jefe_x = enemigo_x + enemigo_ancho // 2
            centro_jefe_y = enemigo_y + enemigo_alto // 2

            vel_actual = enemigo_vel_base
            if ia_estado == ESTADO_HELICE: vel_actual = enemigo_vel_base * 1.5
            if ia_estado == ESTADO_DESESPERACION: vel_actual = enemigo_vel_base * 2.2

            enemigo_x += vel_actual * enemigo_direccion
            if enemigo_x <= 0 or enemigo_x >= ANCHO - enemigo_ancho:
                enemigo_direccion *= -1
                if ia_estado == ESTADO_DESESPERACION and random.random() < 0.3:
                    enemigo_y = min(200, enemigo_y + 20)
                elif ia_estado == ESTADO_DESESPERACION and enemigo_y > 50:
                     enemigo_y -= 10 

            dx = cursor_x - centro_jefe_x
            dy = cursor_y - centro_jefe_y
            distancia = math.hypot(dx, dy)

            if ia_estado == ESTADO_NORMAL:
                if timer_ataque % 60 == 0: 
                    if distancia != 0:
                        base_vel = 6
                        ang_central = math.atan2(dy, dx)
                        for spread in [-0.2, 0, 0.2]: 
                            vx = math.cos(ang_central + spread) * base_vel
                            vy = math.sin(ang_central + spread) * base_vel
                            balas_jefe.append({'x': centro_jefe_x, 'y': centro_jefe_y, 'vx': vx, 'vy': vy, 'tipo': 'std'})

            elif ia_estado == ESTADO_HELICE:
                if timer_ataque % 10 == 0:
                    fase = timer_ataque * 0.1
                    balas_jefe.append({'x': centro_jefe_x, 'y': centro_jefe_y, 'vx': -2, 'vy': 4, 'tipo': 'sine', 'fase': fase, 'amp': 4})
                    balas_jefe.append({'x': centro_jefe_x, 'y': centro_jefe_y, 'vx': 2, 'vy': 4, 'tipo': 'sine', 'fase': fase + math.pi, 'amp': 4})

                if timer_ataque % 120 == 0 and distancia != 0:
                     balas_jefe.append({'x': centro_jefe_x, 'y': centro_jefe_y, 'vx': (dx/distancia)*9, 'vy': (dy/distancia)*9, 'tipo': 'std'})

            elif ia_estado == ESTADO_DESESPERACION:
                if timer_ataque % 25 == 0 and distancia != 0:
                    vel_tiro = 10 + random.uniform(-1, 1)
                    balas_jefe.append({'x': centro_jefe_x, 'y': centro_jefe_y, 'vx': (dx/distancia)*vel_tiro, 'vy': (dy/distancia)*vel_tiro, 'tipo': 'std'})

                if timer_ataque % 80 == 0:
                    num_balas = 16 
                    for i in range(num_balas):
                        angulo = math.radians(i * (360/num_balas) + (timer_ataque % 30)) 
                        vel_radial = 5
                        balas_jefe.append({'x': centro_jefe_x, 'y': centro_jefe_y, 'vx': math.cos(angulo)*vel_radial, 'vy': math.sin(angulo)*vel_radial, 'tipo': 'std'})

        papas_activas = []
        enemigo_rect = pg.Rect(enemigo_x, enemigo_y, enemigo_ancho, enemigo_alto)

        for papa in proyectiles:
            papa['y'] -= velocidad_papa
            papa_rect = pg.Rect(papa['x'], papa['y'], 15, 20)
            
            if enemigo_vida > 0 and papa_rect.colliderect(enemigo_rect):
                enemigo_vida -= 15 
                if enemigo_vida <= 0:
                    victoria = True
            elif papa['y'] > -20:
                papas_activas.append(papa)
        proyectiles = papas_activas

        diamantes_activos = []
        for diamante in balas_jefe:
            if diamante['tipo'] == 'std':
                diamante['x'] += diamante['vx']
                diamante['y'] += diamante['vy']
            elif diamante['tipo'] == 'sine':
                diamante['y'] += diamante['vy']
                diamante['fase'] += 0.1 
                offset_x = math.sin(diamante['fase']) * diamante['amp']
                diamante['actual_x'] = diamante['x'] + (diamante['vy'] * (diamante['fase'] - diamante['fase']) ) 
                trayectoria_base_x = diamante['x'] + (diamante['vx'] * (diamante['y'] - enemigo_y)/diamante['vy']) if diamante['vy'] != 0 else diamante['x']
                final_draw_x = trayectoria_base_x + offset_x
                
                col_x = final_draw_x
            else:
                col_x = diamante['x']

            if diamante['tipo'] != 'sine': col_x = diamante['x']

            diamante_rect = pg.Rect(col_x, diamante['y'], 20, 20)

            hit_player = False
            if invencible_timer == 0 and diamante_rect.colliderect(player_rect):
                jugador_vidas -= 1
                invencible_timer = invencible_duracion 
                hit_player = True
                
                if jugador_vidas <= 0:
                    game_over = True

            if 0 <= diamante['x'] <= ANCHO and -50 <= diamante['y'] <= ALTO and not hit_player:
                if diamante['tipo'] == 'sine': diamante['render_x'] = col_x
                else: diamante['render_x'] = diamante['x']
                diamantes_activos.append(diamante)

        balas_jefe = diamantes_activos

    ventana.blit(mi_imagen, (0, 0)) 
    
    if enemigo_vida > 0:
        ventana.blit(enemigo_img, (enemigo_x, enemigo_y))

    for diamante in balas_jefe:
        ventana.blit(diamante_img, (diamante['render_x'], diamante['y']))

    for papa in proyectiles:
        ventana.blit(papa_img, (papa['x'], papa['y']))
    
    dibujar_jugador = True
    if invencible_timer > 0:
        if (invencible_timer // 5) % 2 == 0:
            dibujar_jugador = False

    if dibujar_jugador:
        ventana.blit(cursor_img, (cursor_x, cursor_y)) 

    if invencible_timer > invencible_duracion - 10: 
        overlay = pg.Surface((ANCHO, ALTO))
        overlay.fill(COLOR_ROJO)
        overlay.set_alpha(100)
        ventana.blit(overlay, (0,0))

    if game_over:
        overlay = pg.Surface((ANCHO, ALTO))
        overlay.fill(COLOR_NEGRO)
        overlay.set_alpha(200)
        ventana.blit(overlay, (0,0))
        
        texto_go = fuente_GameOver.render("GAME OVER", True, COLOR_ROJO)
        rect_go = texto_go.get_rect(center=(ANCHO//2, ALTO//2))
        ventana.blit(texto_go, rect_go)
        
        texto_inst = fuente_UI.render("Presiona ESC para salir", True, COLOR_BLANCO)
        rect_inst = texto_inst.get_rect(center=(ANCHO//2, ALTO//2 + 60))
        ventana.blit(texto_inst, rect_inst)
        
        teclas = pg.key.get_pressed()
        if teclas[pg.K_ESCAPE]: running = False

    elif victoria:
        overlay = pg.Surface((ANCHO, ALTO))
        overlay.fill(COLOR_BLANCO)
        overlay.set_alpha(180)
        ventana.blit(overlay, (0,0))
        
        texto_vic = fuente_GameOver.render("¡VICTORIA!", True, (0, 200, 0))
        rect_vic = texto_vic.get_rect(center=(ANCHO//2, ALTO//2))
        ventana.blit(texto_vic, rect_vic)

        texto_inst = fuente_UI.render("Presiona ESC para salir", True, COLOR_NEGRO)
        rect_inst = texto_inst.get_rect(center=(ANCHO//2, ALTO//2 + 60))
        ventana.blit(texto_inst, rect_inst)

        teclas = pg.key.get_pressed()
        if teclas[pg.K_ESCAPE]: running = False
    
    pg.display.flip()
    reloj.tick(FPS)

pg.quit()