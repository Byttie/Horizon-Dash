from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math

sky_timer = 0.0
cycle_duration = 40.0

first_person = False
run_cycle_phase = 0.0

width, height = 1280, 720

player_pos = [0, 0, -400]
player_size = 20
is_jumping = False
jump_velocity = 0

INITIAL_PLAYER_SPEED = 3.0
player_speed = INITIAL_PLAYER_SPEED
gravity = -0.8
initial_jump_velocity = 22

horizontal_move_speed = 2.5
keys_pressed = {}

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
        
        draw_tree(tree_x, y_pos, tree_z, fallen=is_fallen)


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


def spawn_platforms():
    global furthest_platform_z, player_pos
    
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
    
    platforms.append([LANE_POSITIONS[0], new_y, z_start, z_end])
    
    if len(platforms) == 1:
        platform_height = new_y + PLATFORM_HEIGHT / 2
        feet_offset = 3
        player_pos[0] = LANE_POSITIONS[0] 
        player_pos[1] = platform_height - feet_offset + 20 
        player_pos[2] = z_start - 50 
    
    furthest_platform_z = z_end


def update_platforms():
    global platforms, distance_traveled
    platforms = [p for p in platforms if p[3] > player_pos[2] - 1000]
    if furthest_platform_z - player_pos[2] < PLATFORM_SPAWN_THRESHOLD:
        spawn_platforms()


def get_platform_height_at_position(x, z):
    for platform in platforms:
        x_pos, y_pos, z_start, z_end = platform
        if (abs(x - x_pos) <= PLATFORM_WIDTH / 2 and 
            z_start <= z <= z_end):
            return y_pos + PLATFORM_HEIGHT / 2
    return None


def update_jump():
    global player_pos, jump_velocity, is_jumping
    
    feet_offset = 3 
    
    jump_velocity += gravity
    player_pos[1] += jump_velocity
    
    check_z = player_pos[2] + 50
    current_platform_height = get_platform_height_at_position(player_pos[0], check_z)

    if current_platform_height is not None:
        feet_y = player_pos[1] + feet_offset
        platform_surface = current_platform_height + 20

        if feet_y <= platform_surface + 10 and jump_velocity <= 0:
            player_pos[1] = platform_surface - feet_offset
            jump_velocity = 0
            is_jumping = False
        else:
            is_jumping = True
    else:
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


def check_tree_collision():
    global game_over, lives, collision_cooldown, fallen_trees
    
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
                collision_cooldown[tree_key] = current_time
                fallen_trees.add(tree_key)
                lives -= 1
                
                if lives <= 0:
                    game_over = True
                return


def check_fall():
    global game_over
    
    if player_pos[1] < -300:
        game_over = True


def keyboardListener(key, x, y):
    global player_pos, is_jumping, jump_velocity
    global first_person, keys_pressed

    if not game_over:
        if key == b'a' or key == b'A':
            keys_pressed[b'a'] = not keys_pressed.get(b'a', False)
            keys_pressed[b'A'] = keys_pressed[b'a']
            
        elif key == b'd' or key == b'D':
            keys_pressed[b'd'] = not keys_pressed.get(b'd', False)
            keys_pressed[b'D'] = keys_pressed[b'd']
            
        elif key == b' ' and not is_jumping:
            is_jumping = True
            jump_velocity = initial_jump_velocity
            
        elif key == b'f' or key == b'F':
            first_person = not first_person
    else:
        if key == b'r' or key == b'R':
            restart_game()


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


def draw_lives():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, width, 0, height)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glColor3f(1.0, 1.0, 1.0)
    
    text_x = 20
    text_y = height - 40
    
    glRasterPos2f(text_x, text_y)
    lives_text = f"Lives: {lives}".encode('utf-8')
    for char in lives_text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, char)
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, width, height)
    setup_camera()

    draw_day_night_cycle()

    draw_platforms()
    
    if first_person:
        draw_fps_hands()
    else:
        draw_player()
    
    draw_lives()

    glutSwapBuffers()

def restart_game():
    global player_pos, is_jumping, jump_velocity
    global camera_pos, game_over, distance_traveled
    global platforms, furthest_platform_z, first_person, lives, collision_cooldown, fallen_trees, keys_pressed, run_cycle_phase, sky_timer

    camera_pos = [0, 200, -700]
    game_over = False
    distance_traveled = 0
    lives = 10
    collision_cooldown.clear()
    fallen_trees.clear()
    keys_pressed.clear()
    platforms.clear()
    furthest_platform_z = 0
    run_cycle_phase = 0.0
    sky_timer = 0.0
    
    spawn_platforms()
    
    is_jumping = False
    jump_velocity = 0
    first_person = False


def idle():
    global run_cycle_phase, sky_timer
    
    if not game_over:
        sky_timer += 0.016
        if sky_timer > cycle_duration:
            sky_timer = 0.0

        update_player_movement()
        update_horizontal_movement()
        update_jump()
        update_platforms()
        check_fall()
        check_tree_collision()
        
        if not is_jumping:
            run_cycle_phase += 0.1
        else:
            run_cycle_phase = 0 

    glutPostRedisplay()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(width, height)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Horizon Dash - Sequential Day/Night")
    glEnable(GL_DEPTH_TEST)
    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(special_key_handler)
    
    spawn_platforms()
    
    glutMainLoop()


if __name__ == "__main__":
    main()
