from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math

game_over=False
score=0
coins=0
level=1
lives=3
life_message_timer=0
life_message_text=""
ball_pos=[0, 30, 0]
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

lane_offset=road_width/5.0
lanes=[-lane_offset, 0.0, lane_offset]
current_lane=1
slide_timer=0
speed_z=0.0
max_speed=12.0
lane_step_max=0.8
safe_zone_z=1200
next_segment_index=0

def lose_life():
    global lives, game_over, ball_pos, ball_velocity, speed_z, current_lane, slide_timer
    global life_message_timer, life_message_text
    lives-=1
    if lives<=0:
        game_over=True
        return
    ball_pos=[0, 30, 0]
    ball_velocity=[0, 0, 0]
    speed_z=0.0
    current_lane=1
    slide_timer=0
    life_message_text=f"Life lost! Lives remaining: {lives}"
    life_message_timer=120

def init_game():
    global road_segments, obstacles, clouds, coins_list, balloons, next_segment_index

    road_segments.clear()
    obstacles.clear()
    coins_list.clear()
    clouds.clear()
    balloons.clear()
    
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
    for i in range(min(300, num_segments*2)):
        segment_idx=random.randint(5, max(6, num_segments-10))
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
            'color': random.choice(['red', 'blue', 'green', 'yellow', 'purple'])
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
    glColor3f(1, 0.2, 0.2)  # Red ball like in the images
    glTranslatef(ball_pos[0], ball_pos[1], ball_pos[2])
    glutSolidSphere(12, 20, 20)  # Slightly larger ball
    glPopMatrix()

def draw_road():
    # Wooden road like in the images
    glColor3f(0.6, 0.4, 0.2)  # Brown wooden color
    
    for i in range(len(road_segments) - 1):
        seg1 = road_segments[i]
        seg2 = road_segments[i + 1]
        
        # Calculate road width at each segment
        width1 = road_width + abs(seg1['curve']) * 10
        width2 = road_width + abs(seg2['curve']) * 10
        
        # Only draw road if there's no gap
        if not seg1['has_gap'] and not seg2['has_gap']:
            glBegin(GL_QUADS)
            # Road surface
            glVertex3f(seg1['x_offset'] - width1/2, 0, seg1['z'])
            glVertex3f(seg1['x_offset'] + width1/2, 0, seg1['z'])
            glVertex3f(seg2['x_offset'] + width2/2, 0, seg2['z'])
            glVertex3f(seg2['x_offset'] - width2/2, 0, seg2['z'])
            glEnd()
            
            # Road railings (red and white stripes)
            glColor3f(1, 0, 0)  # Red
            glBegin(GL_QUADS)
            # Left railing
            glVertex3f(seg1['x_offset'] - width1/2 - 5, 0, seg1['z'])
            glVertex3f(seg1['x_offset'] - width1/2 - 2, 0, seg1['z'])
            glVertex3f(seg2['x_offset'] - width2/2 - 2, 0, seg2['z'])
            glVertex3f(seg2['x_offset'] - width2/2 - 5, 0, seg2['z'])
            
            # Right railing
            glVertex3f(seg1['x_offset'] + width1/2 + 2, 0, seg1['z'])
            glVertex3f(seg1['x_offset'] + width1/2 + 5, 0, seg1['z'])
            glVertex3f(seg2['x_offset'] + width2/2 + 5, 0, seg2['z'])
            glVertex3f(seg2['x_offset'] + width2/2 + 2, 0, seg2['z'])
            glEnd()
            
            # White stripes on railings
            glColor3f(1, 1, 1)
            for j in range(3):
                stripe_z = seg1['z'] + j * (seg2['z'] - seg1['z']) / 3
                glBegin(GL_QUADS)
                # Left railing stripe
                glVertex3f(seg1['x_offset'] - width1/2 - 5, 0, stripe_z)
                glVertex3f(seg1['x_offset'] - width1/2 - 2, 0, stripe_z)
                glVertex3f(seg1['x_offset'] - width1/2 - 2, 0, stripe_z + 5)
                glVertex3f(seg1['x_offset'] - width1/2 - 5, 0, stripe_z + 5)
                
                # Right railing stripe
                glVertex3f(seg1['x_offset'] + width1/2 + 2, 0, stripe_z)
                glVertex3f(seg1['x_offset'] + width1/2 + 5, 0, stripe_z)
                glVertex3f(seg1['x_offset'] + width1/2 + 5, 0, stripe_z + 5)
                glVertex3f(seg1['x_offset'] + width1/2 + 2, 0, stripe_z + 5)
                glEnd()
            
            glColor3f(0.6, 0.4, 0.2)
        
        # Draw gap warning signs (red markers) if there's a gap
        if seg1['has_gap'] or seg2['has_gap']:
            glColor3f(1, 0, 0)  # Red warning color
            glBegin(GL_QUADS)
            # Warning markers at the gap
            gap_z = seg1['z'] + (seg2['z'] - seg1['z']) / 2
            marker_width = 10
            marker_height = 15
            
            # Left warning marker
            glVertex3f(seg1['x_offset'] - width1/2 - marker_width, 0, gap_z - 5)
            glVertex3f(seg1['x_offset'] - width1/2, 0, gap_z - 5)
            glVertex3f(seg1['x_offset'] - width1/2, marker_height, gap_z + 5)
            glVertex3f(seg1['x_offset'] - width1/2 - marker_width, marker_height, gap_z + 5)
            
            # Right warning marker
            glVertex3f(seg1['x_offset'] + width1/2, 0, gap_z - 5)
            glVertex3f(seg1['x_offset'] + width1/2 + marker_width, 0, gap_z - 5)
            glVertex3f(seg1['x_offset'] + width1/2 + marker_width, marker_height, gap_z + 5)
            glVertex3f(seg1['x_offset'] + width1/2, marker_height, gap_z + 5)
            glEnd()
            
            glColor3f(0.6, 0.4, 0.2)  # Reset to road color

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
        else:  # purple
            glColor3f(1, 0, 1)
        
        # Draw balloon
        glutSolidSphere(balloon['size'], 12, 12)
        
        # Draw balloon basket
        glColor3f(0.4, 0.2, 0.1)
        glTranslatef(0, -balloon['size'] - 5, 0)
        glutSolidCube(8)
        
        glPopMatrix()

def draw_sky():
    # Clear sky background first
    glClearColor(0.5, 0.8, 1.0, 1.0)  # Light blue background
    
    # Sky gradient with green landscape below
    glBegin(GL_QUADS)
    # Sky - much larger area
    glColor3f(0.5, 0.8, 1.0)  # Light blue at top
    glVertex3f(-1000, 500, -1000)
    glVertex3f(1000, 500, -1000)
    glVertex3f(1000, 500, road_length + 1000)
    glVertex3f(-1000, 500, road_length + 1000)
    
    glColor3f(0.7, 0.9, 1.0)  # Lighter blue at bottom
    glVertex3f(-1000, 0, -1000)
    glVertex3f(1000, 0, -1000)
    glVertex3f(1000, 500, -1000)
    glVertex3f(-1000, 500, -1000)
    
    glVertex3f(-1000, 0, road_length + 1000)
    glVertex3f(1000, 0, road_length + 1000)
    glVertex3f(1000, 500, road_length + 1000)
    glVertex3f(-1000, 500, road_length + 1000)
    
    # Green landscape below
    glColor3f(0.2, 0.8, 0.2)  # Green
    glVertex3f(-1000, -200, -1000)
    glVertex3f(1000, -200, -1000)
    glVertex3f(1000, 0, -1000)
    glVertex3f(-1000, 0, -1000)
    
    glVertex3f(-1000, -200, road_length + 1000)
    glVertex3f(1000, -200, road_length + 1000)
    glVertex3f(1000, 0, road_length + 1000)
    glVertex3f(-1000, 0, road_length + 1000)
    glEnd()

def check_collision():
    global game_over, coins, score
    
    # Check if ball fell off the road or through a gap
    current_segment = None
    for segment in road_segments:
        if segment['z'] <= ball_pos[2] < segment['z'] + segment_length:
            current_segment = segment
            break
    
    # Safety: disable collisions in the first stretch so the player can start moving
    if ball_pos[2] < safe_zone_z:
        return

    if current_segment:
        road_width_at_pos = road_width + abs(current_segment['curve']) * 10
        
        # Check if ball is within road boundaries - let it fall off the sides
        if abs(ball_pos[0] - current_segment['x_offset']) > road_width_at_pos/2:
            # Ball is off the road, let it fall with gravity
            # Game over when it falls too far down
            if ball_pos[1] < -30:  # Ball fell too far down
                lose_life()
                return
        
        # Check if ball fell through a gap
        if current_segment['has_gap']:
            # Calculate gap position (center of the segment)
            gap_center_z = current_segment['z'] + segment_length / 2
            gap_start_z = gap_center_z - current_segment['gap_width'] / 2
            gap_end_z = gap_center_z + current_segment['gap_width'] / 2
            
            # If ball is within the gap area and below a certain height, it falls through
            if gap_start_z <= ball_pos[2] <= gap_end_z and ball_pos[1] < 15:
                # Ball fell through gap - lose a life
                lose_life()
                return
    
    # Check collision with obstacles
    for obstacle in obstacles:
        distance = math.sqrt((ball_pos[0] - obstacle['x'])**2 + 
                           (ball_pos[2] - obstacle['z'])**2)
        if distance < 25:  # Increased collision distance for better gameplay
            lose_life()
            return
    
    for coin in coins_list:
        if not coin['collected']:
            if abs(ball_pos[2]-coin['z'])<20:
                x_distance=abs(ball_pos[0]-coin['x'])
                y_distance=abs(ball_pos[1]-coin['y'])
                if x_distance<50 and y_distance<50:
                    coin['collected']=True
                    coins+=1
                    score+=10
                    print(f"Coin collected! Total coins: {coins}")

def update_ball():
    global ball_pos, ball_velocity, score, level
    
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
    level=max(1, int(ball_pos[2]/200)+1)
    
    check_collision()

def keyboardListener(key, x, y):
    global ball_velocity, game_over, ball_pos, score, coins, level, road_segments, obstacles, clouds, game_start_time
    global lives
    global current_lane, speed_z, slide_timer
    
    if game_over:
        if key==b'r':
            game_over=False
            ball_pos=[0, 30, 0]
            ball_velocity=[0, 0, 0]
            score=0
            coins=0
            level=1
            lives=3
            game_start_time=0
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
        speed_z=min(max_speed, max(2.0, speed_z+2.0))
    elif key==b'b':
        speed_z=max(4.0, speed_z-1.0)
    elif key==b' ':
        speed_z=0.0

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
    gluPerspective(60, 1.25, 0.1, 2000)  # Increased far plane
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

   
    cam_x = ball_pos[0]  # Centered on ball
    cam_y = ball_pos[1] + 40  # Lower height to see ball better
    cam_z = ball_pos[2] - 50  # Close behind the ball

    target_x = ball_pos[0]  # Look straight ahead
    target_y = ball_pos[1] + 5
    target_z = ball_pos[2] + 80  # Look ahead but not too far

    gluLookAt(cam_x, cam_y, cam_z, target_x, target_y, target_z, 0, 1, 0)

def idle():
    global life_message_timer
    update_ball()
    if life_message_timer>0:
        life_message_timer-=1
    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    
    setupCamera()
    
    # Enable depth testing
    glEnable(GL_DEPTH_TEST)
    
    # Draw sky first (background)
    draw_sky()
    
    # Draw clouds
    draw_clouds()
    
    # Draw balloons
    draw_balloons()
    
    # Draw road
    draw_road()
    
    # Draw coins
    draw_coins()
    
    # Draw obstacles
    draw_obstacles()
    
    # Draw ball last (on top)
    draw_ball()
    
    # Draw UI
    if game_over:
        draw_text(400, 400, "GAME OVER! Press 'R' to restart")
    else:
        # Top bar UI like in endless runners
        draw_text(10, 770, f"Score: {score}")
        draw_text(200, 770, f"Coins: {coins}")
        draw_text(400, 770, f"Level: {level}")
        draw_text(600, 770, f"Lives: {lives}")
        draw_text(10, 740, "Controls: A/D=lane left/right, W=jump, S=slide, F=start/speed up, B=slow down, Space=stop")
        draw_text(10, 710, "Arrow keys for camera")
        if life_message_timer > 0:
            draw_text(350, 600, life_message_text)
        
        # Show current speed status
        if speed_z == 0:
            draw_text(10, 680, "PRESS 'F' TO START MOVING!")
        else:
            draw_text(10, 680, f"Speed: {speed_z:.1f} - Press SPACE to stop")
        
        nearest_coin_distance=999
        for coin in coins_list:
            if not coin['collected']:
                distance=math.sqrt((ball_pos[0]-coin['x'])**2+(ball_pos[1]-coin['y'])**2+(ball_pos[2]-coin['z'])**2)
                if distance<nearest_coin_distance:
                    nearest_coin_distance=distance
        if nearest_coin_distance<999:
            draw_text(10, 650, f"Nearest coin distance: {nearest_coin_distance:.1f}")
        
        current_segment=None
        for segment in road_segments:
            if segment['z']<=ball_pos[2]<segment['z']+segment_length:
                current_segment=segment
                break
        
        if current_segment and current_segment['has_gap']:
            gap_center_z=current_segment['z']+segment_length/2
            distance_to_gap=gap_center_z-ball_pos[2]
            if 0<=distance_to_gap<=100:
                draw_text(400, 680, "GAP AHEAD! JUMP TO CLEAR!", GLUT_BITMAP_HELVETICA_18)
    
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
