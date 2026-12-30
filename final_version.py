from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math


width, height = 1000, 800

first_person = False
run_cycle_phase = 0.0
player_pos = [0, 0, -400]
player_size = 20
is_jumping = False
jump_velocity = 0

INITIAL_PLAYER_SPEED = 5.0
player_speed = INITIAL_PLAYER_SPEED
SPEED_INCREMENT = 0.0015

gravity = -1.5
initial_jump_velocity = 22
horizontal_move_speed = 6.0
keys_pressed = {}
key_last_pressed = {}

camera_pos = [0, 200, -700]
game_over = False
distance_traveled = 0
lives = 10
collision_cooldown = {}
fallen_trees = set()

platforms = []
PLATFORM_LENGTH_MIN = 50
PLATFORM_LENGTH_MAX = 3000
PLATFORM_GAP = 120
PLATFORM_SIDE_GAP = 150
PLATFORM_WIDTH = 500
PLATFORM_HEIGHT = 10
LANE_POSITIONS = [0]
PLATFORM_SPAWN_THRESHOLD = 600
furthest_platform_z = 0

bullets = [] 
enemy_bullets = []
bullet_speed = 35.0
enemy_fire_cooldown = {}
ENEMY_FIRE_INTERVAL = 2.0
destroyed_trees = set() 
dead_enemies = set()    

coins = []         
score = 0          
coin_angle = 0.0   

sky_timer = 0.0
cycle_duration = 60.0

powerups = []

score_multiplier = 1
multiplier_end_time = 0

magnet_active = False
magnet_end_time = 0

shield_active = False
shield_animation_angle = 0.0



def draw_day_night_cycle():
    global sky_timer
    
    t = sky_timer / cycle_duration
    
    raw_sin = math.sin(2 * math.pi * t)
    brightness = 0.5 + 0.5 * math.copysign(abs(raw_sin)**0.5, raw_sin)
    
    glClearColor(0.2 * brightness, 0.5 * brightness, 0.9 * brightness, 1.0)
    
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], player_pos[2] + 800)

    if t <= 0.5:
        sun_t = t * 2  
        x = -1200 + (sun_t * 2400)
        y = 600 * math.sin(math.pi * sun_t)
        
        glColor3f(1.0, 0.9, 0.0)
        glPushMatrix()
        glTranslatef(x, y, 0)
        gluSphere(gluNewQuadric(), 50, 20, 20)
        glPopMatrix()
    else:
        moon_t = (t - 0.5) * 2 
        x = -1200 + (moon_t * 2400)
        y = 600 * math.sin(math.pi * moon_t)
        
        glColor3f(0.9, 0.9, 1.0)
        glPushMatrix()
        glTranslatef(x, y, 0)
        gluSphere(gluNewQuadric(), 40, 20, 20)
        glPopMatrix()

    glPopMatrix()

def draw_tree(x, y, z, fallen=False):
    platform_top = y + PLATFORM_HEIGHT/2
    
    if fallen:
        glColor3f(0.4, 0.2, 0.1)
        glPushMatrix()
        glTranslatef(x, platform_top + 10, z)
        glRotatef(90, 0, 0, 1)
        glScalef(20, 72, 20)
        glutSolidCube(1)
        glPopMatrix()
        
        glColor3f(0.2, 0.6, 0.2)
        glPushMatrix()
        glTranslatef(x + 60, platform_top + 10, z)
        gluSphere(gluNewQuadric(), 48, 10, 10)
        glPopMatrix()
        
        for offset in [-32, 32]:
            glPushMatrix()
            glTranslatef(x + 50, platform_top + 10, z + offset)
            gluSphere(gluNewQuadric(), 40, 10, 10)
            glPopMatrix()
        
        for offset in [-32, 32]:
            glPushMatrix()
            glTranslatef(x + 50 + offset, platform_top + 10, z)
            gluSphere(gluNewQuadric(), 40, 10, 10)
            glPopMatrix()
    else:
        glColor3f(0.4, 0.2, 0.1)
        glPushMatrix()
        glTranslatef(x, platform_top + 30, z)
        glScalef(20, 72, 20)
        glutSolidCube(1)
        glPopMatrix()
        
        glColor3f(0.2, 0.6, 0.2)
        glPushMatrix()
        glTranslatef(x, platform_top + 120, z)
        gluSphere(gluNewQuadric(), 48, 10, 10)
        glPopMatrix()
        
        for offset in [-32, 32]:
            glPushMatrix()
            glTranslatef(x + offset, platform_top + 100, z)
            gluSphere(gluNewQuadric(), 40, 10, 10)
            glPopMatrix()
        
        for offset in [-32, 32]:
            glPushMatrix()
            glTranslatef(x, platform_top + 100, z + offset)
            gluSphere(gluNewQuadric(), 40, 10, 10)
            glPopMatrix()

def draw_enemy(x, y, z, exposed=False):
    platform_top = y + PLATFORM_HEIGHT/2
    enemy_y = platform_top + 17
    enemy_center_y = enemy_y + 20
    
    glPushMatrix()
    
    if exposed:
        glTranslatef(x, enemy_center_y, z + 50)
        
        dx = player_pos[0] - x
        dz = player_pos[2] - (z + 50)
        dy = (player_pos[1] + 20) - enemy_center_y
        angle_to_player = math.degrees(math.atan2(dx, dz))
        
        dist_horizontal = math.sqrt(dx*dx + dz*dz)
        
        arm_horizontal_angle = 0
        
        arm_vertical_angle = math.degrees(math.atan2(-dy, dist_horizontal))
        
        glRotatef(angle_to_player, 0, 1, 0)
        glRotatef(-90, 1, 0, 0)
        glScalef(0.7, 0.7, 0.7)
        
        glColor3f(0.8, 0.0, 0.0)
        glPushMatrix()
        glScalef(0.8, 0.4, 1.2)
        glutSolidCube(30)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0, 0, 25)
        glColor3f(0, 0, 0)
        gluSphere(gluNewQuadric(), 8, 20, 20)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(10, 0, -35)
        glColor3f(0, 0, 1)
        glScalef(0.4, 0.4, 1.8)
        glutSolidCube(18)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(-10, 0, -35)
        glColor3f(0, 0, 1)
        glScalef(0.4, 0.4, 1.8)
        glutSolidCube(18)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(14, 0, 18)
        glRotatef(arm_horizontal_angle, 0, 1, 0)
        glRotatef(arm_vertical_angle, 1, 0, 0)
        glRotatef(90, 0, 1, 0)
        glColor3f(1, 0.8, 0.6)
        gluCylinder(gluNewQuadric(), 4, 4, 25, 10, 10)
        
        glPushMatrix()
        glTranslatef(0, 0, 25)
        glColor3f(0.3, 0.3, 0.3)
        gluCylinder(gluNewQuadric(), 2, 2, 20, 8, 8)
        glPopMatrix()
        
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(-14, 0, 18)
        glRotatef(-160, 0, 1, 0)
        glColor3f(1, 0.8, 0.6)
        gluCylinder(gluNewQuadric(), 4, 4, 25, 10, 10)
        glPopMatrix()
        
    else:
        glTranslatef(x, enemy_center_y, z + 30)
        glRotatef(-90, 1, 0, 0)
        
        glPushMatrix()
        glRotatef(45, 0, 1, 0)
        
        glColor3f(0.8, 0.0, 0.0)
        glPushMatrix()
        glTranslatef(0, 0, 7)
        glScalef(0.8, 0.4, 0.6)
        glutSolidCube(30)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0, 0, 25)
        glColor3f(0, 0, 0)
        gluSphere(gluNewQuadric(), 8, 20, 20)
        glPopMatrix()
        
        glPopMatrix()
    
    glPopMatrix()

def draw_coins():
    global coin_angle
    glColor3f(1.0, 0.84, 0.0)
    
    for c in coins:
        glPushMatrix()
        glTranslatef(c[0], c[1] + 35, c[2])
        glRotatef(coin_angle, 0, 1, 0)
        glRotatef(90, 1, 0, 0) 
        gluCylinder(gluNewQuadric(), 12, 12, 5, 12, 1)
        glPopMatrix()

def draw_powerups():
    global coin_angle
    
    for p in powerups:
        ptype, px, py, pz = p
        
        glPushMatrix()
        glTranslatef(px, py + 30, pz)
        glRotatef(coin_angle * 2, 0, 1, 0)
        
        if ptype == "2X":
            glColor3f(0.2, 0.2, 1.0)
            size = 20
            glBegin(GL_TRIANGLES)
            glVertex3f(0, size, 0)
            glVertex3f(-size, 0, 0)
            glVertex3f(0, 0, size)
            
            glVertex3f(0, size, 0)
            glVertex3f(0, 0, size)
            glVertex3f(size, 0, 0)
            
            glVertex3f(0, size, 0)
            glVertex3f(size, 0, 0)
            glVertex3f(0, 0, -size)
            
            glVertex3f(0, size, 0)
            glVertex3f(0, 0, -size)
            glVertex3f(-size, 0, 0)
            
            glVertex3f(0, -size, 0)
            glVertex3f(0, 0, size)
            glVertex3f(-size, 0, 0)
            
            glVertex3f(0, -size, 0)
            glVertex3f(size, 0, 0)
            glVertex3f(0, 0, size)
            
            glVertex3f(0, -size, 0)
            glVertex3f(0, 0, -size)
            glVertex3f(size, 0, 0)
            
            glVertex3f(0, -size, 0)
            glVertex3f(-size, 0, 0)
            glVertex3f(0, 0, -size)
            glEnd()
        elif ptype == "MAGNET":
            glColor3f(1.0, 0.0, 1.0)
            glRotatef(90, 1, 0, 0)
            gluCylinder(gluNewQuadric(), 15, 15, 8, 12, 1)
        elif ptype == "LIFE":
            glColor3f(0.0, 1.0, 0.0)
            gluSphere(gluNewQuadric(), 15, 10, 10)
        elif ptype == "SHIELD":
            glColor3f(0.0, 1.0, 1.0)
            glutSolidCube(30)
        elif ptype == "RESET":
            glColor3f(1.0, 1.0, 1.0)
            glRotatef(-90, 1, 0, 0)
            gluCylinder(gluNewQuadric(), 15, 0, 30, 10, 10)
            
        glPopMatrix()

def draw_platform(platform):
    x_pos, y_pos, z_start, z_end = platform
    platform_length = z_end - z_start
    
    glColor3f(0.6, 0.4, 0.2)
    
    glPushMatrix()
    glTranslatef(x_pos, y_pos, (z_start + z_end) / 2)
    glScalef(PLATFORM_WIDTH, PLATFORM_HEIGHT, platform_length)
    glutSolidCube(1)
    glPopMatrix()
    
    glColor3f(0.4, 0.25, 0.1)
    glLineWidth(2)
    glBegin(GL_LINES)
    glVertex3f(x_pos - PLATFORM_WIDTH/2, y_pos + PLATFORM_HEIGHT/2, z_start)
    glVertex3f(x_pos + PLATFORM_WIDTH/2, y_pos + PLATFORM_HEIGHT/2, z_start)
    glVertex3f(x_pos - PLATFORM_WIDTH/2, y_pos + PLATFORM_HEIGHT/2, z_end)
    glVertex3f(x_pos + PLATFORM_WIDTH/2, y_pos + PLATFORM_HEIGHT/2, z_end)
    glVertex3f(x_pos - PLATFORM_WIDTH/2, y_pos + PLATFORM_HEIGHT/2, z_start)
    glVertex3f(x_pos - PLATFORM_WIDTH/2, y_pos + PLATFORM_HEIGHT/2, z_end)
    glVertex3f(x_pos + PLATFORM_WIDTH/2, y_pos + PLATFORM_HEIGHT/2, z_start)
    glVertex3f(x_pos + PLATFORM_WIDTH/2, y_pos + PLATFORM_HEIGHT/2, z_end)
    glEnd()
    
    seed_value = int(z_start * 100)
    random.seed(seed_value)
    
    num_trees = max(1, int(platform_length / 400))
    
    random_values = []
    for i in range(num_trees * 2):
        random_values.append(random.uniform(-1, 1))
    
    for i in range(num_trees):
        base_z = z_start + (i + 1) * (platform_length / (num_trees + 1))
        z_offset = random_values[i * 2] * 30
        tree_z = base_z + z_offset
        tree_z = max(z_start + 20, min(z_end - 20, tree_z))
        
        x_offset = random_values[i * 2 + 1] * (PLATFORM_WIDTH/2 - 20)
        tree_x = x_pos + x_offset
        
        tree_key = (int(tree_x), int(y_pos), int(tree_z))
        is_fallen = tree_key in fallen_trees
        
        is_destroyed = tree_key in destroyed_trees
        
        has_enemy = (int(tree_x) + int(tree_z)) % 3 == 0 
        is_enemy_dead = tree_key in dead_enemies

        if is_destroyed:
            if has_enemy and not is_enemy_dead:
                draw_enemy(tree_x, y_pos, tree_z, exposed=True)
        else:
            draw_tree(tree_x, y_pos, tree_z, fallen=is_fallen)
            if has_enemy:
                draw_enemy(tree_x, y_pos, tree_z, exposed=False)


def draw_platforms():
    for platform in platforms:
        draw_platform(platform)


def draw_player():
    glPushMatrix()

    if game_over:
        glTranslatef(player_pos[0], player_pos[1], player_pos[2] + 50)
        glRotatef(90, 0, 0, 1)
    else:
        glTranslatef(player_pos[0], player_pos[1] + 20, player_pos[2] + 50)
        glRotatef(-90, 1, 0, 0)

    glScalef(0.7, 0.7, 0.7)

    left_leg_angle = math.sin(run_cycle_phase) * 45
    right_leg_angle = -math.sin(run_cycle_phase) * 45
    
    left_arm_angle = right_leg_angle 
    right_arm_angle = left_leg_angle

    glColor3f(0.5, 0.7, 0.2)
    glPushMatrix()
    glScalef(0.8, 0.4, 1.2)
    glutSolidCube(30)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 0, 25)
    glColor3f(0, 0, 0)
    gluSphere(gluNewQuadric(), 8, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(10, 0, -35)
    glRotatef(left_leg_angle, 1, 0, 0)
    glColor3f(0, 0, 1)
    glScalef(0.4, 0.4, 1.8)
    glutSolidCube(18)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-10, 0, -35)
    glRotatef(right_leg_angle, 1, 0, 0)
    glColor3f(0, 0, 1)
    glScalef(0.4, 0.4, 1.8)
    glutSolidCube(18)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(14, 0, 18)
    glRotatef(right_arm_angle, 1, 0, 0)
    glRotatef(160, 0, 1, 0)
    glColor3f(1, 0.8, 0.6)
    gluCylinder(gluNewQuadric(), 4, 4, 25, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-14, 0, 18)
    glRotatef(left_arm_angle, 1, 0, 0)
    glRotatef(-160, 0, 1, 0)
    glColor3f(1, 0.8, 0.6)
    gluCylinder(gluNewQuadric(), 4, 4, 25, 10, 10)
    glPopMatrix()

    glPopMatrix()
    
    if shield_active and not game_over:
        global shield_animation_angle
        glColor3f(0.0, 1.0, 1.0)
        
        for i in range(3):
            glPushMatrix()
            glTranslatef(player_pos[0], player_pos[1] + 20, player_pos[2] + 50)
            glRotatef(shield_animation_angle + (i * 120), 0, 1, 0)
            glTranslatef(40, 0, 0)
            gluSphere(gluNewQuadric(), 5, 8, 8)
            glPopMatrix()

def draw_fps_hands():
    left_arm_angle = -math.sin(run_cycle_phase) * 35 
    right_arm_angle = math.sin(run_cycle_phase) * 35

    glPushMatrix()
    
    glTranslatef(player_pos[0], player_pos[1] + 35, player_pos[2] + 45)
    glRotatef(-90, 1, 0, 0)

    glPushMatrix()
    glTranslatef(12, 0, 0)
    glRotatef(right_arm_angle, 1, 0, 0)
    glRotatef(10, 0, 1, 0)
    glRotatef(30, 1, 0, 0)
    glColor3f(1, 0.8, 0.6)
    gluCylinder(gluNewQuadric(), 3, 3, 35, 10, 10)
    glTranslatef(0, 0, 35)
    glColor3f(1, 0.8, 0.6)
    gluSphere(gluNewQuadric(), 4, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-12, 0, 0)
    glRotatef(left_arm_angle, 1, 0, 0)
    glRotatef(-10, 0, 1, 0)
    glRotatef(30, 1, 0, 0)
    glColor3f(1, 0.8, 0.6)
    gluCylinder(gluNewQuadric(), 3, 3, 35, 10, 10)
    glTranslatef(0, 0, 35)
    glColor3f(1, 0.8, 0.6)
    gluSphere(gluNewQuadric(), 4, 10, 10)
    glPopMatrix()

    glPopMatrix()

def draw_bullets():
    glColor3f(1.0, 1.0, 0.0) 
    for b in bullets:
        glPushMatrix()
        glTranslatef(b[0], b[1], b[2])
        gluSphere(gluNewQuadric(), 3, 8, 8)
        glPopMatrix()
    
    glColor3f(1.0, 0.0, 0.0)
    for b in enemy_bullets:
        glPushMatrix()
        glTranslatef(b[0], b[1], b[2])
        gluSphere(gluNewQuadric(), 3, 8, 8)
        glPopMatrix()

def draw_ui():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, width, 0, height)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glColor3f(1.0, 1.0, 1.0)
    
    glRasterPos2f(20, height - 40)
    lives_text = f"Lives: {lives}".encode('utf-8')
    for char in lives_text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, char)
    
    glRasterPos2f(20, height - 70)
    score_text = f"Score: {score}".encode('utf-8')
    for char in score_text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, char)

    ui_y = height - 100
    if score_multiplier > 1:
        time_left = int(multiplier_end_time - time.time())
        if time_left > 0:
            glColor3f(0.5, 0.5, 1.0)
            glRasterPos2f(20, ui_y)
            txt = f"2X SCORE: {time_left}s".encode('utf-8')
            for char in txt: glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, char)
            ui_y -= 20
    
    if magnet_active:
        time_left = int(magnet_end_time - time.time())
        if time_left > 0:
            glColor3f(1.0, 0.5, 1.0)
            glRasterPos2f(20, ui_y)
            txt = f"MAGNET: {time_left}s".encode('utf-8')
            for char in txt: glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, char)
            ui_y -= 20
            
    if shield_active:
        glColor3f(0.0, 1.0, 1.0)
        glRasterPos2f(20, ui_y)
        txt = b"SHIELD ACTIVE"
        for char in txt: glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, char)

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)



def spawn_platforms():
    global furthest_platform_z, player_pos
    global coins, powerups
    
    if platforms:
        avg_height = sum(p[1] for p in platforms) / len(platforms)
    else:
        avg_height = 0
    
    height_offsets = [-50, 0, 50]
    y_offset = random.choice(height_offsets)
    new_y = avg_height + y_offset
    
    if new_y < -100: new_y = -100
    if new_y > 200: new_y = 200
    
    speed_ratio = player_speed / INITIAL_PLAYER_SPEED
    dynamic_gap = PLATFORM_GAP * (1.0 + (speed_ratio - 1.0) * 1.5)
    
    if platforms:
        z_start = furthest_platform_z + dynamic_gap
    else:
        z_start = furthest_platform_z
    
    platform_length = random.randint(PLATFORM_LENGTH_MIN, PLATFORM_LENGTH_MAX)
    z_end = z_start + platform_length
    
    new_platform = [LANE_POSITIONS[0], new_y, z_start, z_end]
    platforms.append(new_platform)
    
    if len(platforms) == 1:
        platform_height = new_y + PLATFORM_HEIGHT / 2
        feet_offset = 3
        player_pos[0] = LANE_POSITIONS[0] 
        player_pos[1] = platform_height - feet_offset + 20 
        player_pos[2] = z_start - 50 
    
    furthest_platform_z = z_end

    tree_locs = get_tree_positions(new_platform)
    
    coin_z = z_start + 100
    while coin_z < z_end - 100:
        if random.random() < 0.3: 
            is_overlapping = False
            for tx, ty, tz in tree_locs:
                if abs(tz - coin_z) < 40:
                    is_overlapping = True
                    break
            if not is_overlapping:
                coin_x = random.uniform(-200, 200) 
                coins.append([coin_x, new_y, coin_z])
        coin_z += 60 
        
    if random.random() < 0.6:
        pz = random.uniform(z_start + 100, z_end - 100)
        
        is_overlapping = False
        for tx, ty, tz in tree_locs:
            if abs(tz - pz) < 60:
                is_overlapping = True
                break
        
        if not is_overlapping:
            options = ["2X", "MAGNET", "LIFE", "SHIELD"]
            
            if player_speed > INITIAL_PLAYER_SPEED * 1.5:
                options.append("RESET")
                
            ptype = random.choice(options)
            power_x = random.uniform(-200, 200)
            powerups.append([ptype, power_x, new_y, pz])


def update_platforms():
    global platforms, distance_traveled
    platforms = [p for p in platforms if p[3] > player_pos[2] - 1000]
    if furthest_platform_z - player_pos[2] < PLATFORM_SPAWN_THRESHOLD:
        spawn_platforms()

def check_coin_collision():
    global coins, score, score_multiplier
    global magnet_active
    
    coins_to_remove = []
    
    for c in coins:
        cx, cy, cz = c
        
        if magnet_active:
            dist = math.sqrt((player_pos[0]-cx)**2 + (player_pos[1]-(cy+20))**2 + (player_pos[2]-cz)**2)
            if dist < 300: 
                speed = 40.0
                dx = player_pos[0] - cx
                dy = (player_pos[1] + 20) - cy
                dz = player_pos[2] - cz
                
                mag = math.sqrt(dx*dx + dy*dy + dz*dz)
                if mag > 0:
                    c[0] += (dx/mag) * speed
                    c[1] += (dy/mag) * speed
                    c[2] += (dz/mag) * speed

        dx = abs(player_pos[0] - cx)
        dy = abs(player_pos[1] - (cy + 20)) 
        dz = abs(player_pos[2] - cz)
        
        if dx < 30 and dz < 30 and dy < 50:
            score += (1 * score_multiplier) 
            coins_to_remove.append(c)
    
    for c in coins_to_remove:
        if c in coins:
            coins.remove(c)
            
    coins = [c for c in coins if c[2] > player_pos[2] - 500]

def check_powerup_collision():
    global powerups, lives, score, player_speed
    global score_multiplier, multiplier_end_time
    global magnet_active, magnet_end_time
    global shield_active
    
    ps_to_remove = []
    
    for p in powerups:
        ptype, px, py, pz = p
        
        dx = abs(player_pos[0] - px)
        dy = abs(player_pos[1] - (py + 20))
        dz = abs(player_pos[2] - pz)
        
        if dx < 30 and dz < 30 and dy < 50:
            ps_to_remove.append(p)
            
            current_time = time.time()
            
            if ptype == "2X":
                score_multiplier = 2
                multiplier_end_time = current_time + 10 
            elif ptype == "MAGNET":
                magnet_active = True
                magnet_end_time = current_time + 10 
            elif ptype == "LIFE":
                lives += 1
            elif ptype == "SHIELD":
                shield_active = True
            elif ptype == "RESET":
                player_speed = INITIAL_PLAYER_SPEED
    
    for p in ps_to_remove:
        if p in powerups:
            powerups.remove(p)
            
    powerups = [p for p in powerups if p[3] > player_pos[2] - 500]

def get_platform_height_at_position(x, z):
    for platform in platforms:
        x_pos, y_pos, z_start, z_end = platform
        if (abs(x - x_pos) <= PLATFORM_WIDTH / 2 + 5 and 
            z_start - 5 <= z <= z_end + 5):
            return y_pos + PLATFORM_HEIGHT / 2
    return None


def update_jump():
    global player_pos, jump_velocity, is_jumping
    
    feet_offset = 3 
    
    jump_velocity += gravity
    
    check_z = player_pos[2] + 50
    current_platform_height = get_platform_height_at_position(player_pos[0], check_z)

    if current_platform_height is not None:
        player_pos[1] += jump_velocity
        
        feet_y = player_pos[1] + feet_offset
        platform_surface = current_platform_height + 20

        if feet_y <= platform_surface + 3 and jump_velocity <= 0:
            player_pos[1] = platform_surface - feet_offset
            jump_velocity = 0
            is_jumping = False
        else:
            is_jumping = True
    else:
        player_pos[1] += jump_velocity
        is_jumping = True


def update_player_movement():
    global player_pos, distance_traveled
    player_pos[2] += player_speed
    distance_traveled += player_speed


def get_tree_positions(platform):
    x_pos, y_pos, z_start, z_end = platform
    platform_length = z_end - z_start
    tree_positions = []
    
    seed_value = int(z_start * 100)
    random.seed(seed_value)
    
    num_trees = max(1, int(platform_length / 400))
    random_values = []
    for i in range(num_trees * 2):
        random_values.append(random.uniform(-1, 1))
    
    for i in range(num_trees):
        base_z = z_start + (i + 1) * (platform_length / (num_trees + 1))
        z_offset = random_values[i * 2] * 30
        tree_z = base_z + z_offset
        tree_z = max(z_start + 20, min(z_end - 20, tree_z))
        
        x_offset = random_values[i * 2 + 1] * (PLATFORM_WIDTH/2 - 20)
        tree_x = x_pos + x_offset
        
        tree_positions.append((tree_x, y_pos, tree_z))
    
    return tree_positions

def update_bullets():
    global bullets, destroyed_trees, dead_enemies, score
    
    for b in bullets:
        b[2] += bullet_speed
        
    bullets = [b for b in bullets if b[2] < player_pos[2] + 2000]
    
    bullets_to_remove = []
    
    for b in bullets:
        bx, by, bz = b
        
        for platform in platforms:
            tree_positions = get_tree_positions(platform)
            for tree_x, tree_y, tree_z in tree_positions:
                tree_key = (int(tree_x), int(tree_y), int(tree_z))
                
                if abs(bx - tree_x) < 30 and abs(bz - tree_z) < 30:
                    
                    if tree_key not in destroyed_trees:
                        destroyed_trees.add(tree_key)
                        bullets_to_remove.append(b)
                        break
                    
                    has_enemy = (int(tree_x) + int(tree_z)) % 3 == 0
                    if has_enemy and tree_key not in dead_enemies:
                        dead_enemies.add(tree_key)
                        score += 5 
                        bullets_to_remove.append(b)
                        break
                        
        if b in bullets_to_remove:
            continue
            
    for b in bullets_to_remove:
        if b in bullets:
            bullets.remove(b)

def fire_enemy_bullets():
    """Make exposed enemies fire bullets at the player"""
    global enemy_bullets, enemy_fire_cooldown
    
    current_time = time.time()
    
    for platform in platforms:
        tree_positions = get_tree_positions(platform)
        for tree_x, tree_y, tree_z in tree_positions:
            tree_key = (int(tree_x), int(tree_y), int(tree_z))
            
            is_destroyed = tree_key in destroyed_trees
            has_enemy = (int(tree_x) + int(tree_z)) % 3 == 0
            is_enemy_dead = tree_key in dead_enemies
            
            if is_destroyed and has_enemy and not is_enemy_dead:
                if tree_key not in enemy_fire_cooldown:
                    enemy_fire_cooldown[tree_key] = 0
                
                if current_time - enemy_fire_cooldown[tree_key] >= ENEMY_FIRE_INTERVAL:
                    platform_top = tree_y + PLATFORM_HEIGHT/2
                    enemy_y = platform_top + 17 + 20
                    enemy_z = tree_z + 50
                    
                    dx = player_pos[0] - tree_x
                    dy = (player_pos[1] + 20) - enemy_y
                    dz = player_pos[2] - enemy_z
                    
                    dist = math.sqrt(dx*dx + dy*dy + dz*dz)
                    if dist > 0:
                        enemy_bullets.append([tree_x, enemy_y, enemy_z, dx/dist, dy/dist, dz/dist])
                        enemy_fire_cooldown[tree_key] = current_time

def update_enemy_bullets():
    """Update enemy bullet positions"""
    global enemy_bullets
    
    bullets_to_remove = []
    
    for b in enemy_bullets:
        b[0] += b[3] * bullet_speed
        b[1] += b[4] * bullet_speed
        b[2] += b[5] * bullet_speed
        
        if b[2] < player_pos[2] - 500 or b[2] > player_pos[2] + 1000:
            bullets_to_remove.append(b)
    
    for b in bullets_to_remove:
        if b in enemy_bullets:
            enemy_bullets.remove(b)

def check_enemy_bullet_collision():
    """Check if enemy bullets hit the player"""
    global enemy_bullets, lives, game_over, shield_active
    
    bullets_to_remove = []
    
    for b in enemy_bullets:
        bx, by, bz = b[0], b[1], b[2]
        
        dx = abs(player_pos[0] - bx)
        dy = abs((player_pos[1] + 20) - by)
        dz = abs(player_pos[2] - bz)
        
        if dx < 25 and dy < 30 and dz < 25:
            bullets_to_remove.append(b)
            
            if shield_active:
                shield_active = False
                print("Shield blocked enemy bullet!")
            else:
                lives -= 1
                
                if lives <= 0:
                    game_over = True
                else:
                    print(f"Hit by enemy bullet! Lives remaining: {lives}")
    
    for b in bullets_to_remove:
        if b in enemy_bullets:
            enemy_bullets.remove(b)

def check_tree_collision():
    global game_over, lives, collision_cooldown, fallen_trees
    global shield_active, destroyed_trees, dead_enemies
    
    if game_over:
        return
    
    tree_radius = 25
    tree_height = 120
    
    player_world_z = player_pos[2] + 50
    player_radius = player_size / 2
    
    current_time = time.time()
    
    for platform in platforms:
        tree_positions = get_tree_positions(platform)
        for tree_x, tree_y, tree_z in tree_positions:
            tree_key = (int(tree_x), int(tree_y), int(tree_z))
            
            is_destroyed = tree_key in destroyed_trees
            has_enemy = (int(tree_x) + int(tree_z)) % 3 == 0
            is_enemy_dead = tree_key in dead_enemies
            
            if not is_destroyed:
                if tree_key in fallen_trees:
                    continue
                
                if tree_key in collision_cooldown:
                    if current_time - collision_cooldown[tree_key] < 1.0:
                        continue
                
                x_distance = abs(player_pos[0] - tree_x)
                z_distance = abs(player_world_z - tree_z)
                horizontal_distance = math.sqrt(x_distance**2 + z_distance**2)
                
                platform_top = tree_y + PLATFORM_HEIGHT / 2
                tree_bottom = platform_top
                tree_top = platform_top + tree_height
                
                if (horizontal_distance < (tree_radius + player_radius) and
                    player_pos[1] >= tree_bottom - 10 and
                    player_pos[1] <= tree_top + 10):
                    
                    if shield_active:
                        shield_active = False 
                        fallen_trees.add(tree_key) 
                        collision_cooldown[tree_key] = current_time
                        print("Shield absorbed collision!")
                        return 

                    collision_cooldown[tree_key] = current_time
                    fallen_trees.add(tree_key)
                    lives -= 1
                    
                    if lives <= 0:
                        game_over = True
                    return

            enemy_active = False
            if not is_destroyed and has_enemy:
                enemy_active = True 
            elif is_destroyed and has_enemy and not is_enemy_dead:
                enemy_active = True 
            
            if enemy_active:
                x_dist = abs(player_pos[0] - tree_x)
                z_dist = abs(player_world_z - tree_z)
                dist = math.sqrt(x_dist**2 + z_dist**2)
                
                if dist < 60 and abs(player_pos[1] - (tree_y + 20)) < 30:
                    
                    if shield_active:
                        shield_active = False
                        dead_enemies.add(tree_key)
                        destroyed_trees.add(tree_key)
                        print("Shield absorbed enemy stab! Enemy and Tree destroyed.")
                        return

                    print("Stabbed by enemy!")
                    lives = 0
                    game_over = True
                    return


def check_fall():
    global game_over
    
    if player_pos[1] < -300:
        game_over = True


def keyboardListener(key, x, y):
    global player_pos, is_jumping, jump_velocity
    global first_person, keys_pressed, key_last_pressed

    if not game_over:
        if key == b'a' or key == b'A':
            keys_pressed[b'a'] = True
            keys_pressed[b'A'] = True
            key_last_pressed[b'a'] = time.time()
            key_last_pressed[b'A'] = time.time()
            
        elif key == b'd' or key == b'D':
            keys_pressed[b'd'] = True
            keys_pressed[b'D'] = True
            key_last_pressed[b'd'] = time.time()
            key_last_pressed[b'D'] = time.time()
            
        elif key == b' ' and not is_jumping:
            is_jumping = True
            jump_velocity = initial_jump_velocity
            
        elif key == b'f' or key == b'F':
            first_person = not first_person
    else:
        if key == b'r' or key == b'R':
            restart_game()


def mouseListener(button, state, x, y):
    global bullets, game_over
    if not game_over:
        if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
            bx = player_pos[0] 
            by = player_pos[1] + 35
            bz = player_pos[2] + 45
            bullets.append([bx, by, bz])

def update_horizontal_movement():
    global player_pos
    
    if game_over:
        return
    
    if keys_pressed.get(b'a', False) or keys_pressed.get(b'A', False):
        player_pos[0] += horizontal_move_speed
    
    if keys_pressed.get(b'd', False) or keys_pressed.get(b'D', False):
        player_pos[0] -= horizontal_move_speed


def special_key_handler(key, x, y):
    pass


def update_camera():
    global camera_pos
    if game_over: return
    
    camera_pos[2] = player_pos[2] - 300 
    camera_pos[0] = player_pos[0]
    camera_pos[1] = player_pos[1] + 200


def setup_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(70, width / height, .01, 3000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    update_camera()

    if first_person:
        eye_x = player_pos[0]
        eye_y = player_pos[1] + 50
        eye_z = player_pos[2] + 40
        gluLookAt(eye_x, eye_y, eye_z, eye_x, eye_y, eye_z + 100, 0, 1, 0)
    else:
        cx, cy, cz = camera_pos
        center_x = player_pos[0]
        center_y = player_pos[1] + 20
        center_z = player_pos[2] + 50
        gluLookAt(cx, cy, cz, center_x, center_y, center_z, 0, 1, 0)


def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, width, height)
    setup_camera()

    draw_day_night_cycle()

    draw_platforms()
    draw_coins()
    draw_powerups() 
    draw_bullets() 
    
    if first_person:
        draw_fps_hands()
    else:
        draw_player()
    
    draw_ui()     

    glutSwapBuffers()

def restart_game():
    global player_pos, is_jumping, jump_velocity
    global camera_pos, game_over, distance_traveled
    global platforms, furthest_platform_z, first_person, lives, collision_cooldown, fallen_trees, keys_pressed, run_cycle_phase
    global bullets, destroyed_trees, dead_enemies
    global enemy_bullets, enemy_fire_cooldown
    global player_speed
    global coins, score
    global sky_timer
    global powerups, score_multiplier, magnet_active, shield_active 

    camera_pos = [0, 200, -700]
    game_over = False
    distance_traveled = 0
    lives = 10
    collision_cooldown.clear()
    fallen_trees.clear()
    keys_pressed.clear()
    key_last_pressed.clear()
    platforms.clear()
    furthest_platform_z = 0
    run_cycle_phase = 0.0
    sky_timer = 0.0 
    
    bullets = []
    enemy_bullets = []
    enemy_fire_cooldown.clear()
    destroyed_trees.clear()
    dead_enemies.clear()
    
    coins = []
    powerups = []
    score = 0
    score_multiplier = 1
    magnet_active = False
    shield_active = False
    
    player_speed = INITIAL_PLAYER_SPEED
    
    spawn_platforms()
    
    is_jumping = False
    jump_velocity = 0
    first_person = False


def idle():
    global run_cycle_phase, player_speed
    global coin_angle
    global sky_timer
    global score_multiplier, magnet_active, shield_animation_angle
    global keys_pressed, key_last_pressed
    
    if not game_over:
        time.sleep(0.016)
        
        current_time = time.time()
        key_timeout = 0.1
        
        if b'a' in key_last_pressed:
            if current_time - key_last_pressed[b'a'] > key_timeout:
                keys_pressed[b'a'] = False
                keys_pressed[b'A'] = False
        else:
            keys_pressed[b'a'] = False
            keys_pressed[b'A'] = False
            
        if b'd' in key_last_pressed:
            if current_time - key_last_pressed[b'd'] > key_timeout:
                keys_pressed[b'd'] = False
                keys_pressed[b'D'] = False
        else:
            keys_pressed[b'd'] = False
            keys_pressed[b'D'] = False

        sky_timer += 0.016
        if sky_timer > cycle_duration:
            sky_timer = 0.0
        if score_multiplier > 1 and current_time > multiplier_end_time:
            score_multiplier = 1
        
        if magnet_active and current_time > magnet_end_time:
            magnet_active = False

        update_player_movement()
        update_horizontal_movement()
        update_jump()
        update_platforms()
        update_bullets()
        fire_enemy_bullets()
        update_enemy_bullets()
        check_enemy_bullet_collision()
        check_coin_collision() 
        check_powerup_collision() 
        check_fall()
        check_tree_collision()
        
        player_speed += SPEED_INCREMENT
        coin_angle += 5.0 
        
        if shield_active:
            shield_animation_angle += 8.0
        
        if not is_jumping:
            run_cycle_phase += 0.25
        else:
            run_cycle_phase = 0 

    glutPostRedisplay()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(width, height)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Horizon Dash - Full Features + Powerups")
    glEnable(GL_DEPTH_TEST)
    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboardListener)
    glutMouseFunc(mouseListener) 
    glutSpecialFunc(special_key_handler)
    
    spawn_platforms()
    
    glutMainLoop()


if __name__ == "__main__":
    main()