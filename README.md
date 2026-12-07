
# Sky Ball | 3D Arcade Runner

Sky Ball is an interactive 3D arcade game developed using Python and PyOpenGL. Players navigate a ball along a floating road, avoid obstacles, jump over gaps, collect coins, and survive progressively longer levels in a dynamic day-night environment.

The project explores real-time computer graphics, procedural environment generation, game physics, collision detection, and interactive 3D rendering without relying on a dedicated game engine.

## Features

- Interactive 3D gameplay
- Randomized road and obstacle generation
- Dynamic day-night cycle
- Animated stars, clouds, and balloons
- Three-lane movement system
- Gravity-based jumping mechanics
- Acceleration and deceleration controls
- Collision detection and obstacle avoidance
- Coin collection system
- Progressive level system
- Life management and respawning
- Persistent local leaderboard
- Third-person ball-following camera
- Real-time heads-up display (HUD)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core game development |
| PyOpenGL | 3D graphics rendering |
| OpenGL | Computer graphics and transformations |
| GLUT | Window management and user input |
| GLU | Camera and perspective projection |
| Math | Physics and collision calculations |
| Random | Procedural environment generation |
| File Handling | Persistent score storage |

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Taznia/Sky-Ball-Game.git
cd Sky-Ball-Game
```

### 2. Install Dependencies

```bash
pip install PyOpenGL
```

Optional performance acceleration:

```bash
pip install PyOpenGL_accelerate
```

### 3. Run the Game

```bash
python skyball.py
```

Replace `skyball.py` with the actual name of the main Python file.

A compatible OpenGL and GLUT runtime is required.

## Game Controls

| Key | Action |
|---|---|
| Enter | Start the game |
| A | Move left |
| D | Move right |
| W | Jump |
| F | Start moving / Increase speed |
| B | Decrease speed |
| Space | Stop movement |
| R | Restart the game |
| S | Reserved for sliding |
| Arrow Keys | Reserved for manual camera adjustment |

## Gameplay Mechanics

### 3D Environment

The game generates a floating road consisting of multiple segments with varying horizontal offsets, randomized gaps, and geometric obstacles.

Environmental elements include:

- Floating roads
- Cube, sphere, and cylindrical obstacles
- Collectible golden coins
- Clouds
- Colorful balloons
- Twinkling stars
- Dynamic sky colors

### Ball Physics

The movement system incorporates:

- Gravity-based vertical acceleration
- Jump velocity
- Smooth lane transitions
- Forward velocity control
- Road boundary detection
- Obstacle collision detection

The ball's position and velocity are represented in three-dimensional coordinate space.

### Dynamic Day-Night Cycle

The environment alternates between daytime and nighttime.

**Daytime**

- Bright blue sky
- White clouds
- Colorful balloons
- Bright environmental colors

**Nighttime**

- Dark blue sky
- Animated twinkling stars
- Dark environmental colors

### Level Progression

The intended survival duration gradually increases with each level.

| Level | Target Duration |
|---|---|
| Level 1 | 30 seconds |
| Level 2 | 60 seconds |
| Level 3 | 90 seconds |
| Level 4 | 120 seconds |
| Level 5 | 150 seconds |
| Subsequent Levels | +30 seconds per level |

The current implementation uses frame-based timing, assuming 60 updates per second.

### Life Management

Players begin with three lives.

A life can be lost by:

- Colliding with an obstacle
- Falling through a road gap
- Falling outside the road boundary

When all lives are exhausted, the game displays the game-over screen and leaderboard.

### Leaderboard System

The game stores each player's highest score in a local text file:

```text
global_scores.txt
```

The five highest scores are displayed on the leaderboard after the game ends.

## System Architecture

```mermaid
flowchart TD
    A[Welcome Screen] --> B[Player Name Input]
    B --> C[Game Initialization]
    C --> D[Procedural Environment Generation]
    D --> E[Game Loop]
    E --> F[Keyboard Input]
    F --> G[Ball Physics and Movement]
    G --> H[Collision Detection]
    H --> I[Score and Level Updates]
    I --> J{Lives Remaining?}
    J -->|Yes| K[3D Rendering]
    K --> L[HUD Update]
    L --> E
    J -->|No| M[Save Player Score]
    M --> N[Game Over Screen]
    N --> O[Leaderboard]
    O -->|Restart| C
```

## Core Functions

| Function | Description |
|---|---|
| `init_game()` | Initializes and generates the game environment |
| `draw_ball()` | Renders the player-controlled ball |
| `draw_road()` | Renders floating road segments |
| `draw_coins()` | Renders collectible coins |
| `draw_obstacles()` | Renders geometric obstacles |
| `draw_sky()` | Manages the day-night environment |
| `draw_clouds()` | Renders clouds |
| `draw_balloons()` | Renders colorful balloons |
| `update_ball()` | Updates movement and physics |
| `check_collision()` | Detects obstacles, gaps, and collectibles |
| `lose_life()` | Handles life loss and respawning |
| `setupCamera()` | Configures the third-person camera |
| `keyboardListener()` | Processes keyboard input |
| `save_score()` | Saves player scores |
| `load_global_scores()` | Loads stored scores |
| `draw_global_scores()` | Displays the leaderboard |
| `showScreen()` | Manages scene rendering |
| `main()` | Initializes OpenGL and launches the game |

## Computer Graphics Concepts

This project demonstrates the practical implementation of several fundamental computer graphics concepts:

- 3D coordinate systems
- Geometric transformations
- Translation and rotation
- Perspective projection
- Camera positioning
- Depth testing
- Double buffering
- Polygon rendering
- Primitive-based object modeling
- Real-time animation
- Event-driven rendering
- Procedural environment generation
- Collision detection

## Current Limitations

- Sliding input is registered, but the sliding mechanic is not fully implemented.
- Manual camera inputs are not connected to the active follow camera.
- Game timing currently depends on update iterations.
- The generated road has a finite length.
- Coin score bonuses are overwritten by distance-based score updates.
- The leaderboard uses local file storage rather than an online database.

## Future Improvements

- Endless procedural road generation
- Delta-time-based physics
- Improved collision detection
- Advanced lighting and shadows
- Texture mapping
- Sound effects and background music
- Character and ball customization
- Enhanced particle effects
- Online multiplayer leaderboard
- Improved rendering performance
- Complete sliding mechanics
- Multiple camera perspectives
- Advanced obstacle patterns

## Learning Outcomes

Through this project, I gained practical experience in:

- Computer Graphics
- OpenGL Programming
- Python Development
- 3D Game Development
- Game Physics
- Algorithm Design
- Real-Time Rendering
- Event-Driven Programming
- Procedural Generation
- Software Development

## Author

**Taznia Tabassum Onon**

Computer Science and Engineering

BRAC University

- GitHub: [Taznia](https://github.com/Taznia)
- Portfolio: [Research Portfolio](https://researchportfoliotaznia.vercel.app/)
- LinkedIn: [Taznia Tabassum Onon](https://www.linkedin.com/in/taznia-tabassum-onon-b26436261/)

---

Developed as an exploration of computer graphics, interactive systems, and real-time 3D game development.
