from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math
import time

game_over=False
score=0
coins=0
level=1
lives=3
life_message_timer=0
life_message_text=""
ball_pos=[0, 12, 20]  
ball_velocity=[0, 0, 0]
road_segments=[]
obstacles=[]
coins_list=[]
clouds=[]
balloons=[]
camera_pos=(0, 80, -200)
road_width=120
road_length=50000
segment_length=50
game_start_time=0


game_time=0
day_duration=1200 
stars=[]  


level_start_time=0  
level_duration=60
current_level_time = 0  
level_message_timer=0
level_message_text=""

lane_offset=road_width/5.0
lanes=[-lane_offset, 0.0, lane_offset]
current_lane=1
slide_timer=0
speed_z=0.0
max_speed=18.0
lane_step_max=0.8
safe_zone_z=1200
next_segment_index=0


#fireballs
fireballs = []
last_fireball_spawn = 0
fireball_spawn_gap = 120  
landing_y = 10  
cheat_mode = False


def lose_life():
    global lives, game_over, ball_pos, ball_velocity, speed_z, current_lane, slide_timer
    global life_message_timer, life_message_text, game_time, level_start_time, current_level_time
    lives-=1
    if lives<=0:
        game_over=True
        return
    ball_pos=[0, 12, 20]
    ball_velocity=[0, 0, 0]
    speed_z=0.0
    current_lane=1
    slide_timer=0
    level_start_time = game_time  
    current_level_time = 0
    life_message_text=f"Life lost! Lives remaining: {lives}"
    life_message_timer=120
    print(f"Life lost at position: x={ball_pos[0]:.1f}, y={ball_pos[1]:.1f}, z={ball_pos[2]:.1f}")

def init_game():
    global road_segments, obstacles, clouds, coins_list, balloons, next_segment_index, stars

    road_segments.clear()
    obstacles.clear()
    coins_list.clear()
    clouds.clear()
    balloons.clear()
    stars.clear()
    
    fireballs.clear() 
    
    for i in range(800):
        stars.append({
            'x': random.uniform(-800, 800),
            'y': random.uniform(100, 400),
            'z': random.uniform(-500, road_length + 500),
            'brightness': random.uniform(0.3, 1.0),
            'twinkle_speed': random.uniform(0.02, 0.08)
        })
    
    num_segments=int(road_length/segment_length)+2
    for i in range(num_segments):
        if i<10:
            x_offset=0
        elif i<30:
            x_offset=(i-10)*2
        elif i<50:
            x_offset=40-(i-30)*2
        elif i<70:
            x_offset=-(i-50)*1.5
        else:
            x_offset=-30+(i-70)*1
        
        has_gap=random.random()<0.08 and i>30
        
        road_segments.append({
            'z': i*segment_length,
            'x_offset': x_offset,
            'curve': 0, 
            'has_gap': has_gap,
            'gap_width': random.uniform(20, 40) if has_gap else 0
        })

    next_segment_index=num_segments
    
    start_coin_idx=int(max( safe_zone_z/segment_length + 2, 8 ))
    for i in range(min(300, num_segments*2)):
        segment_idx=random.randint(start_coin_idx, max(start_coin_idx+1, num_segments-10))
        segment=road_segments[segment_idx]
        coins_list.append({
            'x': segment['x_offset']+random.uniform(-road_width/2+12, road_width/2-12),
            'y': 20,
            'z': segment['z']+random.uniform(10, segment_length-10),
            'collected': False
        })
    
    num_obs=max(20, num_segments//20)
    start_idx=int(safe_zone_z/segment_length)+5
    for i in range(num_obs):
        segment_idx=random.randint(start_idx, max(start_idx+1, num_segments-10))
        segment=road_segments[segment_idx]
        obstacles.append({
            'x': segment['x_offset']+random.uniform(-road_width/2+30, road_width/2-30),
            'z': segment['z']+random.uniform(20, segment_length-20),
            'type': random.choice(['cube', 'sphere', 'cylinder'])
        })
    
    for i in range(15):
        clouds.append({
            'x': random.uniform(-400, 400),
            'y': random.uniform(80, 180),
            'z': random.uniform(-300, road_length+300),
            'size': random.uniform(25, 45)
        })
    
    for i in range(5):
        balloons.append({
            'x': random.uniform(-200, 200),
            'y': random.uniform(150, 250),
            'z': random.uniform(-100, road_length+100),
            'size': random.uniform(15, 25),
            'color': random.choice(['red', 'blue', 'green', 'yellow', 'orange'])
        })

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_ball():
    glPushMatrix()
    glColor3f(1, 0.2, 0.2)
    glTranslatef(ball_pos[0], ball_pos[1], ball_pos[2])
    glutSolidSphere(12, 20, 20)
    glPopMatrix()

def draw_road():
    
    
    road_r, road_g, road_b=0.60, 0.40, 0.20
    glColor3f(road_r, road_g, road_b)

    
    y0=3.0

    
    glEnable(GL_POLYGON_OFFSET_FILL)
    glPolygonOffset(8.0, 8.0)

    for i in range(len(road_segments) - 1):
        seg1=road_segments[i]
        seg2=road_segments[i + 1]
        
        
        width1=road_width + abs(seg1['curve']) * 10
        width2=road_width + abs(seg2['curve']) * 10
        
        
        if not seg1['has_gap'] and not seg2['has_gap']:
            glBegin(GL_QUADS)
            # Road surface
            glColor3f(road_r, road_g, road_b)
            glVertex3f(seg1['x_offset'] - width1/2, y0, seg1['z'])
            glVertex3f(seg1['x_offset'] + width1/2, y0, seg1['z'])
            glVertex3f(seg2['x_offset'] + width2/2, y0, seg2['z'])
            glVertex3f(seg2['x_offset'] - width2/2, y0, seg2['z'])
            glEnd()

            
            glColor3f(0.10, 0.06, 0.03)
            glBegin(GL_QUADS)
            # Left inner edge strip
            glVertex3f(seg1['x_offset'] - width1/2 + 0.5, y0, seg1['z'])
            glVertex3f(seg1['x_offset'] - width1/2 + 1.5, y0, seg1['z'])
            glVertex3f(seg2['x_offset'] - width2/2 + 1.5, y0, seg2['z'])
            glVertex3f(seg2['x_offset'] - width2/2 + 0.5, y0, seg2['z'])
            # Right inner edge strip
            glVertex3f(seg1['x_offset'] + width1/2 - 1.5, y0, seg1['z'])
            glVertex3f(seg1['x_offset'] + width1/2 - 0.5, y0, seg1['z'])
            glVertex3f(seg2['x_offset'] + width2/2 - 0.5, y0, seg2['z'])
            glVertex3f(seg2['x_offset'] + width2/2 - 1.5, y0, seg2['z'])
            glEnd()
            
            # Road railings (red and white stripes)
            glColor3f(1, 0, 0)  # Red
            glBegin(GL_QUADS)
            # Left railing
            glVertex3f(seg1['x_offset'] - width1/2 - 5, y0, seg1['z'])
            glVertex3f(seg1['x_offset'] - width1/2 - 2, y0, seg1['z'])
            glVertex3f(seg2['x_offset'] - width2/2 - 2, y0, seg2['z'])
            glVertex3f(seg2['x_offset'] - width2/2 - 5, y0, seg2['z'])
            
            # Right railing
            glVertex3f(seg1['x_offset'] + width1/2 + 2, y0, seg1['z'])
            glVertex3f(seg1['x_offset'] + width1/2 + 5, y0, seg1['z'])
            glVertex3f(seg2['x_offset'] + width2/2 + 5, y0, seg2['z'])
            glVertex3f(seg2['x_offset'] + width2/2 + 2, y0, seg2['z'])
            glEnd()
            
            # White stripes on railings
            glColor3f(1, 1, 1)
            for j in range(3):
                stripe_z=seg1['z'] + j * (seg2['z'] - seg1['z']) / 3
                glBegin(GL_QUADS)
                # Left railing stripe
                glVertex3f(seg1['x_offset'] - width1/2 - 5, y0, stripe_z)
                glVertex3f(seg1['x_offset'] - width1/2 - 2, y0, stripe_z)
                glVertex3f(seg1['x_offset'] - width1/2 - 2, y0, stripe_z + 5)
                glVertex3f(seg1['x_offset'] - width1/2 - 5, y0, stripe_z + 5)
                
                # Right railing stripe
                glVertex3f(seg1['x_offset'] + width1/2 + 2, y0, stripe_z)
                glVertex3f(seg1['x_offset'] + width1/2 + 5, y0, stripe_z)
                glVertex3f(seg1['x_offset'] + width1/2 + 5, y0, stripe_z + 5)
                glVertex3f(seg1['x_offset'] + width1/2 + 2, y0, stripe_z + 5)
                glEnd()
            
            glColor3f(road_r, road_g, road_b)
        
        # Draw gap warning signs (red markers) if there's a gap
        if seg1['has_gap'] or seg2['has_gap']:
            glColor3f(1, 0, 0)  # Red warning color
            glBegin(GL_QUADS)
            # Warning markers at the gap
            gap_z=seg1['z'] + (seg2['z'] - seg1['z']) / 2
            marker_width=10
            marker_height=15
            
            # Left warning marker
            glVertex3f(seg1['x_offset'] - width1/2 - marker_width, y0, gap_z - 5)
            glVertex3f(seg1['x_offset'] - width1/2, y0, gap_z - 5)
            glVertex3f(seg1['x_offset'] - width1/2, y0 + marker_height, gap_z + 5)
            glVertex3f(seg1['x_offset'] - width1/2 - marker_width, y0 + marker_height, gap_z + 5)
            
            # Right warning marker
            glVertex3f(seg1['x_offset'] + width1/2, y0, gap_z - 5)
            glVertex3f(seg1['x_offset'] + width1/2 + marker_width, y0, gap_z - 5)
            glVertex3f(seg1['x_offset'] + width1/2 + marker_width, y0 + marker_height, gap_z + 5)
            glVertex3f(seg1['x_offset'] + width1/2, y0 + marker_height, gap_z + 5)
            glEnd()
            
            glColor3f(road_r, road_g, road_b)  # Reset to road color

    glDisable(GL_POLYGON_OFFSET_FILL)

def draw_coins():
    glColor3f(1, 0.8, 0)  # Gold color
    for coin in coins_list:
        if not coin['collected']:
            glPushMatrix()
            glTranslatef(coin['x'], coin['y'], coin['z'])
            glRotatef(90, 1, 0, 0)  # Rotate to face the player
            glutSolidTorus(2, 6, 8, 8)  # Draw as a ring/torus
            glPopMatrix()

def draw_obstacles():
    for obstacle in obstacles:
        glPushMatrix()
        glTranslatef(obstacle['x'], 15, obstacle['z'])
        
        if obstacle['type'] == 'cube':
            glColor3f(1, 0, 0)  # Red cube
            glutSolidCube(15)
        elif obstacle['type'] == 'sphere':
            glColor3f(0, 0, 1)  # Blue sphere
            glutSolidSphere(8, 16, 16)
        else:  # cylinder
            glColor3f(0, 1, 0)  # Green cylinder
            glRotatef(90, 1, 0, 0)
            gluCylinder(gluNewQuadric(), 6, 6, 15, 16, 1)
        
        glPopMatrix()

def draw_fireballs():
    for fb in fireballs:
        if not fb['alive']:
            continue

        glPushMatrix()
        glTranslatef(fb['x'], fb['y'], fb['z'])

        # pulse a little
        flicker = 1.0 + 0.05 * math.sin(game_time * 0.3)
        glScalef(flicker, flicker, flicker)

        # main body
        R = 8.0
        glColor3f(1.0, 0.55, 0.05)
        glutSolidSphere(R, 16, 16)

        # BIG spikes (1–2), straight UP
        glColor3f(1.0, 0.45, 0.00)
        big_count = 2 if random.random() < 0.5 else 3
        for _ in range(big_count):
            glPushMatrix()
            ox = random.uniform(-2.0, 2.0)
            oz = random.uniform(-2.0, 2.0)
            glTranslatef(ox, R + 0.2, oz)          # just above top
            glRotatef(-90, 1, 0, 0)                # +Z -> +Y (UP)
            base = random.uniform(2.2, 3.2)
            h    = random.uniform(10.0, 14.0)
            gluCylinder(gluNewQuadric(), base, 0.0, h, 10, 1)
            glPopMatrix()

        # SMALL spikes (5–6), straight UP (no yaw/pitch at all)
        glColor3f(1.0, 0.60, 0.05)
        small_count = random.randint(9, 10)
        for _ in range(small_count):
            # keep them near the top cap so they read as 'upward fire'
            ring_r = random.uniform(0.0, 5.0)        # tighter ring than before
            ang    = random.uniform(0.0, 360.0)
            x = ring_r * math.cos(math.radians(ang))
            z = ring_r * math.sin(math.radians(ang))
            y_surface = math.sqrt(max(0.0, R*R - (x*x + z*z)))

            glPushMatrix()
            glTranslatef(x, y_surface + 0.15, z)     # sit on/just above surface
            glRotatef(-90, 1, 0, 0)                  # point straight UP
            base = random.uniform(0.9, 1.6)
            h    = random.uniform(4.0, 7.0)
            gluCylinder(gluNewQuadric(), base, 0.0, h, 8, 1)
            glPopMatrix()

        glPopMatrix()




def draw_clouds():
    glColor3f(1, 1, 1)  # White clouds
    for cloud in clouds:
        glPushMatrix()
        glTranslatef(cloud['x'], cloud['y'], cloud['z'])
        
        # Draw multiple spheres to form a cloud
        for i in range(5):
            offset_x = random.uniform(-cloud['size']/2, cloud['size']/2)
            offset_y = random.uniform(-cloud['size']/4, cloud['size']/4)
            offset_z = random.uniform(-cloud['size']/2, cloud['size']/2)
            
            glPushMatrix()
            glTranslatef(offset_x, offset_y, offset_z)
            glutSolidSphere(cloud['size']/3, 8, 8)
            glPopMatrix()
        
        glPopMatrix()

def draw_balloons():
    for balloon in balloons:
        glPushMatrix()
        glTranslatef(balloon['x'], balloon['y'], balloon['z'])
        
        # Set balloon color
        if balloon['color'] == 'red':
            glColor3f(1, 0, 0)
        elif balloon['color'] == 'blue':
            glColor3f(0, 0, 1)
        elif balloon['color'] == 'green':
            glColor3f(0, 1, 0)
        elif balloon['color'] == 'yellow':
            glColor3f(1, 1, 0)
        else: 
            glColor3f(1, 0.5, 0)
        
        # Draw balloon
        glutSolidSphere(balloon['size'], 12, 12)
        
        # Draw balloon basket
        glColor3f(0.4, 0.2, 0.1)
        glTranslatef(0, -balloon['size'] - 5, 0)
        glutSolidCube(8)
        
        glPopMatrix()

def draw_sky():
    global game_time
    
    
    cycle_progress = (game_time % day_duration) / day_duration
    t=cycle_progress  # 0..1
    
    if t < 0.5:
        glClearColor(0.05, 0.05, 0.2, 1.0)
        glBegin(GL_QUADS)
        glColor3f(0.05, 0.05, 0.2)
        glVertex3f(-1000, 500, -1000)
        glVertex3f(1000, 500, -1000)
        glVertex3f(1000, 500, road_length + 1000)
        glVertex3f(-1000, 500, road_length + 1000)
        
        glColor3f(0.02, 0.02, 0.1)
        glVertex3f(-1000, 0, -1000)
        glVertex3f(1000, 0, -1000)
        glVertex3f(1000, 500, -1000)
        glVertex3f(-1000, 500, -1000)
        
        glVertex3f(-1000, 0, road_length + 1000)
        glVertex3f(1000, 0, road_length + 1000)
        glVertex3f(1000, 500, road_length + 1000)
        glVertex3f(-1000, 500, road_length + 1000)
        glEnd()
        
        
        glPointSize(2.0)
        glBegin(GL_POINTS)
        for star in stars:
            twinkle=0.5 + 0.5 * math.sin(game_time * star['twinkle_speed'])
            b=star['brightness'] * twinkle
            # Skip stars near gameplay corridor (center lane area and near ground)
            near_ground=star['y'] < 60
            near_corridor=(abs(star['x'] - 0) < road_width * 1.2) and (ball_pos[2] - 200 < star['z'] < ball_pos[2] + 1200)
            if near_ground or near_corridor:
                continue
            if star['z'] > ball_pos[2] - 400:
                glColor3f(b, b, b)
                glVertex3f(star['x'], star['y'], star['z'])
        glEnd()
        glPointSize(1.0)
    else:
        # Day sky - bright blue with clouds
        glClearColor(0.5, 0.8, 1.0, 1.0)
        glBegin(GL_QUADS)
        glColor3f(0.5, 0.8, 1.0)  # Top
        glVertex3f(-1000, 500, -1000)
        glVertex3f(1000, 500, -1000)
        glVertex3f(1000, 500, road_length + 1000)
        glVertex3f(-1000, 500, road_length + 1000)
        
        glColor3f(0.7, 0.9, 1.0)  # Bottom
        glVertex3f(-1000, 0, -1000)
        glVertex3f(1000, 0, -1000)
        glVertex3f(1000, 500, -1000)
        glVertex3f(-1000, 500, -1000)
        
        glVertex3f(-1000, 0, road_length + 1000)
        glVertex3f(1000, 0, road_length + 1000)
        glVertex3f(1000, 500, road_length + 1000)
        glVertex3f(-1000, 500, road_length + 1000)
        glEnd()
        
        # Clouds during day
        glColor3f(1, 1, 1)
        for cloud in clouds:
            glPushMatrix()
            glTranslatef(cloud['x'], cloud['y'], cloud['z'])
            for i in range(5):
                offset_x = random.uniform(-cloud['size']/2, cloud['size']/2)
                offset_y = random.uniform(-cloud['size']/4, cloud['size']/4)
                offset_z = random.uniform(-cloud['size']/2, cloud['size']/2)
                glPushMatrix()
                glTranslatef(offset_x, offset_y, offset_z)
                glutSolidSphere(cloud['size']/3, 8, 8)
                glPopMatrix()
            glPopMatrix()
    
   
    glBegin(GL_QUADS)
    if t < 0.5:  # night
        glColor3f(0.10, 0.35, 0.10)  # dark green
    else:  # day
        glColor3f(0.20, 0.80, 0.20)  # bright green
    
   
    glVertex3f(-1000, -200, -1000)
    glVertex3f(1000, -200, -1000)
    glVertex3f(1000, -2, -1000)
    glVertex3f(-1000, -2, -1000)
    
    glVertex3f(-1000, -200, road_length + 1000)
    glVertex3f(1000, -200, road_length + 1000)
    glVertex3f(1000, -2, road_length + 1000)
    glVertex3f(-1000, -2, road_length + 1000)
    glEnd()



def spawn_fireball():

    ahead_min = ball_pos[2] + 500
    ahead_max = ball_pos[2] + 900
    candidates = [seg for seg in road_segments
                  if ahead_min <= seg['z'] <= ahead_max and not seg['has_gap']]
    if not candidates:
        return
    seg = random.choice(candidates)
    width = road_width + abs(seg['curve']) * 10

    x = seg['x_offset'] + random.uniform(-width/2 + 8, width/2 - 8)
    z = seg['z'] + segment_length * 0.5
    y = random.uniform(140, 220)


    toward_speed = max(8.0, speed_z * 0.8)  
    fireballs.append({
        'x': x, 'y': y, 'z': z,
        'vx': 0.0,
        'vy': -2.0,              
        'vz': -toward_speed,     
        'alive': True,
        'state': 'fall',         
        'ttl': 0,                
        'radius': 13.0           
    })

def update_fireballs():
    GRAV = -0.35
    for fb in fireballs:
        if not fb['alive']:
            continue

        if fb['state'] == 'fall':
            fb['vy'] += GRAV
            fb['x']  += fb['vx']
            fb['y']  += fb['vy']
            fb['z']  += fb['vz']   # toward player
            if fb['y'] <= landing_y:
                fb['y'] = landing_y
                fb['vy'] = 0.0
                fb['vx'] = 0.0
                fb['vz'] = 0.0
                fb['state'] = 'landed'
                fb['ttl'] = 150     # ~2.5s @60fps
        else:
            fb['ttl'] -= 1
            if fb['ttl'] <= 0:
                fb['alive'] = False

    # cull far-off
    fireballs[:] = [fb for fb in fireballs
                    if fb['alive'] and (ball_pos[2] - 150) <= fb['z'] <= (ball_pos[2] + 2000)]



def check_collision():
    global game_over, coins, score
    
   
    current_segment=None
    for segment in road_segments:
        if segment['z'] <= ball_pos[2] < segment['z'] + segment_length:
            current_segment=segment
            break
    
   
    if ball_pos[2] < safe_zone_z:
        return  
    
    if life_message_timer > 80:  # shorter wait after respawn
        return
    

    if current_segment:
        road_width_at_pos=road_width + abs(current_segment['curve']) * 10
        
      
        if abs(ball_pos[0] - current_segment['x_offset']) > road_width_at_pos/2:
           
            if ball_pos[1] < -30:  # Ball fell too far down
                lose_life()
                return
        
        # Check if ball fell through a gap
        if current_segment['has_gap']:
           
            gap_center_z=current_segment['z'] + segment_length / 2
            gap_start_z=gap_center_z - current_segment['gap_width'] / 2
            gap_end_z=gap_center_z + current_segment['gap_width'] / 2
            
            
            if gap_start_z <= ball_pos[2] <= gap_end_z and ball_pos[1] <= 12:
                # Ball fell through gap - lose a life
                lose_life()
                return
    
   
    for obstacle in obstacles:
        distance = math.sqrt((ball_pos[0] - obstacle['x'])**2 + 
                           (ball_pos[2] - obstacle['z'])**2)
        
        if distance < 15 and ball_pos[1] < 25:  
            lose_life()
            return
        
    # fireball collisions
    for fb in fireballs:
        if not fb['alive']:
            continue
        dx = ball_pos[0] - fb['x']
        dy = ball_pos[1] - fb['y']
        dz = ball_pos[2] - fb['z']
        if math.sqrt(dx*dx + dy*dy + dz*dz) < (12 + fb['radius']):
            fb['alive'] = False
            lose_life()
            return
    
    for coin in coins_list:
        if not coin['collected']:
            
            if ball_pos[2] < 50:
                continue
            if abs(ball_pos[2]-coin['z'])<30:  
                x_distance=abs(ball_pos[0]-coin['x'])
                y_distance=abs(ball_pos[1]-coin['y'])
                if x_distance<60 and y_distance<60:  # Much larger collection area for coins
                    coin['collected']=True
                    coins+=1
                    score+=10
                    print(f"Coin collected! Total coins: {coins}")

def update_ball():
    global ball_pos, ball_velocity, score, level, level_start_time, current_level_time, level_message_timer, level_message_text
    global last_fireball_spawn
    
    if game_over:
        return
    
    ball_velocity[1]-=0.6
    
    target_x=lanes[current_lane]
    dx=target_x-ball_pos[0]
    step=max(-lane_step_max, min(lane_step_max, dx))
    ball_pos[0]+=step

    ball_pos[1]+=ball_velocity[1]
    ball_velocity[2]=speed_z
    ball_pos[2]+=ball_velocity[2]
    
    # Safety check: prevent ball from going too far back
    if ball_pos[2] < -100:
        ball_pos[2] = -100
        ball_velocity[2] = 0
    
    current_segment=None
    for segment in road_segments:
        if segment['z']<=ball_pos[2]<segment['z']+segment_length:
            current_segment=segment
            break
    
    if current_segment:
        road_width_at_pos=road_width+abs(current_segment['curve'])*10
        is_on_road=abs(ball_pos[0]-current_segment['x_offset'])<=road_width_at_pos/2
        
        if is_on_road:
            if current_segment['has_gap']:
                gap_center_z=current_segment['z']+segment_length/2
                gap_start_z=gap_center_z-current_segment['gap_width']/2
                gap_end_z=gap_center_z+current_segment['gap_width']/2
                
                if gap_start_z<=ball_pos[2]<=gap_end_z:
                    pass
                else:
                    if ball_pos[1]<10:
                        ball_pos[1]=10
                        ball_velocity[1]=0
            else:
                if ball_pos[1]<10:
                    ball_pos[1]=10
                    ball_velocity[1]=0
    
    score=int(ball_pos[2])
    
    # Time-based level progression (Level1=30s, Level2=60s, then +30s each)
    current_level_time = game_time - level_start_time
    base_seconds = 30 + (level-1)*30  # 30, 60, 90, ...
    required_time = base_seconds * 60  # frames
    if current_level_time >= required_time:
        level_message_text = f"Level {level} cleared!"
        level_message_timer = 60  # show 1s
        level += 1
        level_start_time = game_time
        current_level_time = 0

        if level == 2:
            spawn_fireball()
            last_fireball_spawn = game_time
    if cheat_mode:
        for coin in coins_list:
            if coin['collected']:
                continue
            dx = ball_pos[0] - coin['x']
            dy = ball_pos[1] - coin['y']
            dz = ball_pos[2] - coin['z']
            dist = math.sqrt(dx*dx + dy*dy + dz*dz)
            if dist < 300:  # only pull if within 300 units
                pull = 0.15  # adjust speed of attraction
                coin['x'] += dx * pull
                coin['y'] += dy * pull
                coin['z'] += dz * pull

    check_collision()

def keyboardListener(key, x, y):
    global ball_velocity, game_over, ball_pos, score, coins, level, road_segments, obstacles, clouds, game_start_time
    global lives
    global current_lane, speed_z, slide_timer
    
    if game_over:
        if key==b'r':
            game_over=False
            ball_pos=[0, 12, 20]
            ball_velocity=[0, 0, 0]
            score=0
            coins=0
            level=1
            lives=3
            game_start_time=0
            game_time=0
            level_start_time=0
            current_level_time=0
            init_game()
        return
    
    if key==b'a':
        current_lane=max(0, current_lane-1)
    elif key==b'd':
        current_lane=min(2, current_lane+1)
    elif key==b'w':
        if ball_pos[1]<=10:
            ball_velocity[1]=10
    elif key==b's':
        slide_timer=30
    elif key==b'f':
        speed_z=min(max_speed, max(3.0, speed_z+3.0))
    elif key==b'b':
        speed_z=max(4.0, speed_z-1.0)
    elif key==b' ':
        speed_z=0.0
    elif key == b'c':   # press C to toggle coin magnet cheat
        global cheat_mode
        cheat_mode = not cheat_mode
        print("Cheat mode:", cheat_mode)

def specialKeyListener(key, x, y):
    global camera_pos
    x, y, z=camera_pos
    
    if key==GLUT_KEY_LEFT:
        x-=5
    elif key==GLUT_KEY_RIGHT:
        x+=5
    elif key==GLUT_KEY_UP:
        y+=5
    elif key==GLUT_KEY_DOWN:
        y-=5
    
    camera_pos=(x, y, z)

def mouseListener(button, state, x, y):
    pass

def windowFocusFunc(state):
    print(f"Window focus state: {state}")

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
   
    gluPerspective(60, 1.25, 1.0, 3000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

   
    cam_x = ball_pos[0]  # Centered on ball
  
    cam_y = ball_pos[1] + 65
    cam_z = ball_pos[2] - 120

    target_x = ball_pos[0]  # Look straight ahead
    target_y = ball_pos[1] + 10
    target_z = ball_pos[2] + 180  

    gluLookAt(cam_x, cam_y, cam_z, target_x, target_y, target_z, 0, 1, 0)

def idle():
    global life_message_timer, game_time, level_message_timer
    global last_fireball_spawn
    update_ball()

    if level >= 2 and (game_time - last_fireball_spawn) >= fireball_spawn_gap:
        spawn_fireball()
        last_fireball_spawn = game_time

    update_fireballs()
    if life_message_timer>0:
        life_message_timer-=1
    if level_message_timer>0:
        level_message_timer-=1
    
    
    game_time += 1
    
    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    
    setupCamera()
    
    # Enable depth testing and draw sky first
    glEnable(GL_DEPTH_TEST)
    draw_sky()
    
    # Only draw balloons during day phase of our cycle
    cycle_progress = (game_time % day_duration) / day_duration
    t = cycle_progress
    if t >= 0.7:  # Day in draw_sky
        draw_balloons()
    
    # Draw road
    draw_road()
    
    # Draw coins
    draw_coins()
    
    # Draw obstacles
    draw_obstacles()

    #fireball drawn only if level 2
    if level >= 2:
        draw_fireballs()
    
    # Draw ball last (on top)
    draw_ball()
    
    # Draw UI
    if game_over:
        draw_text(400, 400, "GAME OVER! Press 'R' to restart")
    else:
       
        cycle_progress = (game_time % day_duration) / day_duration
        t = cycle_progress
        if t < 0.5:
            time_text = "Night"
        else:
            time_text = "Day"
        
        # Calculate time remaining for current level (30s, 60s, 90s, ...)
        base_seconds = 30 + (level-1)*30
        time_remaining = (base_seconds * 60) - current_level_time
        seconds_remaining = max(0, time_remaining // 60)
        
        draw_text(10, 770, f"Score: {score}")
        draw_text(200, 770, f"Coins: {coins}")
        draw_text(400, 770, f"Level: {level}")
        draw_text(600, 770, f"Lives: {lives}")
        draw_text(800, 770, f"Time: {time_text}")
        draw_text(10, 740, f"Level Time: {seconds_remaining}s remaining")
        draw_text(10, 710, "Controls: A/D=lane left/right, W=jump, S=slide, F=start/speed up, B=slow down, Space=stop")
        draw_text(10, 680, "Arrow keys for camera")
        
        if level_message_timer > 0:
            # Center of window (1000x800) is approximately (500, 400)
            draw_text(500, 400, level_message_text)
        if life_message_timer > 0:
            draw_text(350, 600, life_message_text)
        
        # Show current speed status
        if speed_z == 0:
            draw_text(10, 650, "PRESS 'F' TO START MOVING!")
        else:
            draw_text(10, 650, f"Speed: {speed_z:.1f} - Press SPACE to stop")
        
        nearest_coin_distance=999
        for coin in coins_list:
            if not coin['collected']:
                distance=math.sqrt((ball_pos[0]-coin['x'])**2+(ball_pos[1]-coin['y'])**2+(ball_pos[2]-coin['z'])**2)
                if distance<nearest_coin_distance:
                    nearest_coin_distance=distance
        if nearest_coin_distance<999:
            draw_text(10, 620, f"Nearest coin distance: {nearest_coin_distance:.1f}")
        
        current_segment=None
        for segment in road_segments:
            if segment['z']<=ball_pos[2]<segment['z']+segment_length:
                current_segment=segment
                break
        
        if current_segment and current_segment['has_gap']:
            gap_center_z=current_segment['z']+segment_length/2
            distance_to_gap=gap_center_z-ball_pos[2]
            if 0<=distance_to_gap<=100:
                draw_text(400, 650, "GAP AHEAD! JUMP TO CLEAR!", GLUT_BITMAP_HELVETICA_18)
    
    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Sky Road Game")
    
    # Initialize game
    init_game()
    
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutWindowStatusFunc(windowFocusFunc)
    
    glutMainLoop()

if __name__ == "__main__":
    main()
