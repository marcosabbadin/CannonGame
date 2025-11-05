from kivy.app import App
from kivy.uix.widget import Widget
from kivy.graphics import Rectangle, Line, Color, Ellipse, PushMatrix, PopMatrix, Rotate, Translate, RoundedRectangle
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.core.text import LabelBase
from kivy.uix.slider import Slider
from kivy.uix.scatter import Scatter
from kivy.properties import NumericProperty
from kivy.core.image import Image as CoreImage
from kivy.config import Config
from kivy.vector import Vector
import math
import random
import os
import json
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.core.audio import SoundLoader


# Set the window size to 1920x1080 and make it full-screen
Config.set('graphics', 'width', '1920')
Config.set('graphics', 'height', '1080')
Config.set('graphics', 'fullscreen', '1')  # Set fullscreen to 1 for fullscreen mode

def distance_between_points(point1, point2):
    dx = point2[0] - point1[0]
    dy = point2[1] - point1[1]
    return math.sqrt(dx**2 + dy**2)


class Rock(Widget):
    def __init__(self, pos, size, **kwargs):
        super().__init__(**kwargs)
        self.pos = pos
        self.size = size
        with self.canvas:
            self.obstacle_image = Image(source='assets/rock.png', pos=self.pos, size=self.size)

    def on_pos(self, *args):
        if hasattr(self, 'obstacle_image'):
            self.obstacle_image.pos = self.pos
        
class BulletproofMirror(Widget):
    def __init__(self, pos, size, angle, **kwargs):
        super().__init__(**kwargs)
        self.pos = pos
        self.size = size
        self.angle = angle
        with self.canvas:
            PushMatrix()
            Translate(pos[0] + size[0]/2, pos[1] + size[1]/2)
            Rotate(angle=self.angle, axis=(0, 0, 1))
            Color(0.5, 0.8, 1, 1)  # Light blue color
            self.mirror_line = Line(points=[-size[0]/2, 0, size[0]/2, 0], width=2)
            PopMatrix()
        self.bind(pos=self.update_mirror, size=self.update_mirror)
    
    def update_mirror(self, *args):
        self.canvas.clear()
        with self.canvas:
            PushMatrix()
            Translate(self.pos[0] + self.size[0]/2, self.pos[1] + self.size[1]/2)
            Rotate(angle=self.angle, axis=(0, 0, 1))
            Color(0.5, 0.8, 1, 1)  # Light blue color
            self.mirror_line = Line(points=[-self.size[0]/2, 0, self.size[0]/2, 0], width=2)
            PopMatrix()
    
    def reflect_laser(self, laser):
        # Calculate the reflection of the laser direction on the mirror
        mirror_normal = Vector(math.cos(math.radians(self.angle + 90)), math.sin(math.radians(self.angle + 90)))
        laser_direction = Vector(math.cos(math.radians(laser.angle)), math.sin(math.radians(laser.angle)))
        
        # Reflect laser direction
        dot_product = laser_direction.dot(mirror_normal)
        reflection = laser_direction - 2 * dot_product * mirror_normal
        reflection_angle = math.degrees(math.atan2(reflection.y, reflection.x))
        
        laser.direction = reflection.normalize()
        laser.angle = reflection_angle
        laser.distance_traveled = 0  # Reset distance traveled
        laser.start_pos = Vector(*laser.pos)
        laser.end_pos = laser.start_pos + laser.direction * Laser.LASER_DIST
        
class Perpetio(Widget):
    def __init__(self, pos, size, **kwargs):
        # Increase the size of Perpetio
        bigger_size = (size[0] * 1.5, size[1] * 1.5)  # Increase size by 50%
        
        super().__init__(pos=pos, size=bigger_size, **kwargs)
        
        with self.canvas:
            self.obstacle_image = Image(source='assets/perpetio.png', 
                                        pos=self.pos, 
                                        size=self.size)

    def on_pos(self, *args):
        if hasattr(self, 'obstacle_image'):
            self.obstacle_image.pos = self.pos

    def apply_damage_to_obstacle(self, damage):
        # Perpetio cannot be destroyed, so we override this method to do nothing
        pass
            
class Cannon(Widget):
    angle = NumericProperty(0)  # 0 degrees points to the right

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size = (150, 70)  # Adjust size as needed
        self.power = 200
        
        # Load the cannon barrel and wheel images
        self.barrel_texture = CoreImage('assets/player.png').texture
        self.wheel_texture = CoreImage('assets/wheels.png').texture

        # Move the cannon by both x and y values
        self.pos = (180, 225)

        # Bind the angle property to trigger a redraw
        self.bind(angle=self.update_cannon, pos=self.update_cannon, size=self.update_cannon)

    def update_cannon(self, *args):
        self.canvas.clear()
        with self.canvas:
            PushMatrix()

            # Move the cannon barrel up and to the right a bit and rotate it
            Translate(self.x + 40, self.y + 40)  # Adjusted x-value to move cannon to the right
            Rotate(origin=(0, 0), angle=self.angle)

            # Draw the barrel (behind the wheel)
            barrel_size = (150, 50)  # Adjust size of the barrel
            Rectangle(texture=self.barrel_texture, pos=(-barrel_size[0] / 2, -barrel_size[1] / 2), size=barrel_size)

            PopMatrix()

            # Draw the left wheel (in front of the cannon)
            wheel_size = (50, 50)  # Adjust size of the wheel
            wheel_pos_left = (self.x + 15, self.y)  # Position for the single wheel

            # Draw the left wheel only
            Rectangle(texture=self.wheel_texture, pos=wheel_pos_left, size=wheel_size)

    def get_muzzle_pos(self):
        # Calculate the position of the muzzle (right end of the barrel)
        wheel_radius = 25  # Half of the wheel size
        barrel_length = 65  # Length of the barrel
        barrel_height_offset = 25  # This value moves the muzzle point higher
        angle_rad = math.radians(self.angle)

        # Adjusted muzzle position to be higher
        muzzle_x = self.x + 40 + barrel_length * math.cos(angle_rad)
        muzzle_y = self.y + 40 + barrel_length * math.sin(angle_rad) + barrel_height_offset
        return muzzle_x, muzzle_y
        
class Target(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size = (50, 50)  # Adjust size as needed
        with self.canvas:
            self.target_image = Image(source='assets/enemy.png', pos=self.pos, size=self.size)

    def on_pos(self, *args):
        self.target_image.pos = self.pos

class Projectile(Widget):
    def __init__(self, x, y, angle, power, **kwargs):
        super().__init__(**kwargs)
        self.size = (20, 20)  # Adjust size as needed
        # Center the projectile on the calculated position
        self.pos = (x - self.size[0] / 2, y - self.size[1] / 2)
        self.velocity_x = power * math.cos(math.radians(angle))
        self.velocity_y = power * math.sin(math.radians(angle))
        with self.canvas:
            self.projectile_image = Image(source='assets/ball.png', pos=self.pos, size=self.size)

    def move(self, dt):
        self.velocity_y -= 200 * dt  # Gravity
        self.pos = (self.pos[0] + self.velocity_x * dt,
                    self.pos[1] + self.velocity_y * dt)
        self.projectile_image.pos = self.pos

    def check_collision(self, obstacles):
        for obstacle in obstacles:
            if self.collide_widget(obstacle):
                return obstacle
        return None

    def out_of_bounds(self, width, height):
        return (self.pos[0] < 0 or self.pos[0] > width or
                self.pos[1] < 0 or self.pos[1] > height)
        
    def check_overlap(self, obstacles):
        # Same logic as the updated 'check_overlap' method in the 'Rock' class
        if not hasattr(self, 'pos') or not hasattr(self, 'size'):
            return False

        self_left = self.pos[0]
        self_right = self.pos[0] + self.size[0]
        self_bottom = self.pos[1]
        self_top = self.pos[1] + self.size[1]

        for other in obstacles:
            if not hasattr(other, 'pos') or not hasattr(other, 'size'):
                continue

            other_left = other.pos[0]
            other_right = other.pos[0] + other.size[0]
            other_bottom = other.pos[1]
            other_top = other.pos[1] + other.size[1]

            overlap = (self_right > other_left and self_left < other_right and
                       self_top > other_bottom and self_bottom < other_top)

            if overlap:
                return other

        return None

class Bullet(Projectile):
    BULLET_MASS = 10  # Example mass
    BULLET_RADIUS = 50  # Example explosion radius

    def __init__(self, x, y, angle, power, **kwargs):
        super().__init__(x, y, angle, power, **kwargs)
        # Assign image for Bullet
        self.projectile_image.source = 'assets/ball.png'  # Change to your bullet image path
        self.projectile_image.reload()  # Reload the image to apply the new source
        
    def explode(self):
        # Implement explosion logic here, e.g., create a visual effect, apply damage to nearby obstacles
        print("Bullet exploded!")
        # Create an explosion image or animation at the bullet's position
        # Remove obstacles within the explosion radius
        for obstacle in self.parent.obstacles:
            if distance_between_points(self.pos, obstacle.pos) <= self.BULLET_RADIUS:
                self.parent.remove_widget(obstacle)
                self.parent.obstacles.remove(obstacle)


class Bombshell(Projectile):
    BOMB_MASS = 20  # Example mass
    BOMB_RADIUS = 70  # Example explosion radius
    BOMB_DRILL = 400  # Example penetration depth

    def __init__(self, x, y, angle, power, **kwargs):
        super().__init__(x, y, angle, power, **kwargs)
        self.projectile_image.source = 'assets/bombshell.png'
        self.projectile_image.reload()
        self.penetration_distance = 0
        self.angle = angle  # Store the initial angle

    def get_angle(self):
        # Calculate the current angle based on velocity
        return math.degrees(math.atan2(self.velocity_y, self.velocity_x))

    def penetrate_and_explode(self, obstacles):
        impact_point = self.pos
        for obstacle in obstacles:
            if self.collide_widget(obstacle):
                # Calculate penetration vector
                current_angle = self.get_angle()
                angle_rad = math.radians(current_angle)
                penetration_vector = (math.cos(angle_rad), math.sin(angle_rad))
                
                # Penetrate the obstacle
                while self.penetration_distance < self.BOMB_DRILL:
                    self.penetration_distance += 1
                    new_x = self.pos[0] + penetration_vector[0]
                    new_y = self.pos[1] + penetration_vector[1]
                    self.pos = (new_x, new_y)
                    self.projectile_image.pos = self.pos
                    
                    # Check if we've penetrated through the obstacle
                    if not self.collide_widget(obstacle):
                        break
                
                # Explosion effect
                self.explode(obstacles, impact_point)
                return True
        return False

    def explode(self, obstacles, impact_point):
        affected_obstacles = []
        for obstacle in obstacles:
            distance = distance_between_points(impact_point, obstacle.pos)
            if distance <= self.BOMB_RADIUS:
                # Calculate damage based on distance from impact
                damage_ratio = 1 - (distance / self.BOMB_RADIUS)
                affected_obstacles.append((obstacle, damage_ratio))
        
        return affected_obstacles

    def apply_damage_to_obstacle(self, obstacle, damage_ratio):
        # This is a placeholder. You need to implement a health system for obstacles
        print(f"Applying {damage_ratio * 100}% damage to obstacle at {obstacle.pos}")
        # For now, we'll remove the obstacle if the damage is significant
        if damage_ratio > 0.5:
            return True  # Indicate that the obstacle should be removed
        return False
    
    
LASER_DIST = 1700                                
class Laser(Projectile):
    LASER_VEL = 600  # Constant velocity
    LASER_DIST = 1700  # Max distance of laser
    
    def __init__(self, x, y, angle, **kwargs):
        super().__init__(x, y, angle, self.LASER_VEL, **kwargs)
        self.projectile_image.source = 'assets/laser.png'
        self.projectile_image.reload()
        self.angle = angle
        self.distance_traveled = 0
        self.start_pos = Vector(x, y)
        self.direction = Vector(math.cos(math.radians(angle)), math.sin(math.radians(angle)))
        self.end_pos = self.start_pos + self.direction * self.LASER_DIST

    def move(self, dt):
        # Move in a linear path without gravity
        movement = self.direction * self.LASER_VEL * dt
        new_pos = Vector(*self.pos) + movement
        self.distance_traveled += movement.length()
        
        # Check if the laser has reached its maximum distance
        if self.distance_traveled >= self.LASER_DIST:
            return True, None  # Indicate that the laser should be removed

        self.pos = new_pos
        self.projectile_image.pos = self.pos
        return False, new_pos  # Laser continues, return new position

class SaveLoadManager:
    def __init__(self):
        self.save_file = "cannon_game_save.json"

    def save_game(self, game_state):
        with open(self.save_file, 'w') as f:
            json.dump(game_state, f)

    def load_game(self):
        if os.path.exists(self.save_file):
            with open(self.save_file, 'r') as f:
                return json.load(f)
        return None

    def get_game_state(self, game):
        return {
            "difficulty": game.difficulty,
            "shots": game.shots,
            "rounds_won": game.rounds_won,  # Add this line
            "cannon_angle": game.cannon.angle,
            "cannon_power": game.cannon.power,
            "target_pos": game.target.pos,
            "obstacles": [{"type": type(obs).__name__, "pos": obs.pos, "size": obs.size} for obs in game.obstacles]
        }

    def set_game_state(self, game, state):
        game.difficulty = state["difficulty"]
        game.shots = state["shots"]
        game.rounds_won = state.get("rounds_won", 0)  # Add this line, with a default of 0
        game.cannon.angle = state["cannon_angle"]
        game.cannon.power = state["cannon_power"]
        game.target.pos = state["target_pos"]

        # Clear existing obstacles
        for obs in game.obstacles:
            game.remove_widget(obs)
        game.obstacles.clear()

        # Recreate obstacles
        for obs_data in state["obstacles"]:
            obs_type = obs_data["type"]
            if obs_type == "Rock":
                obs = Rock(pos=obs_data["pos"], size=obs_data["size"])
            elif obs_type == "BulletproofMirror":
                obs = BulletproofMirror(pos=obs_data["pos"], size=obs_data["size"], angle=0)
            elif obs_type == "Perpetio":
                obs = Perpetio(pos=obs_data["pos"], size=obs_data["size"])
            game.obstacles.append(obs)
            game.add_widget(obs)

        game.update_info()

class HallOfFame:
    def __init__(self):
        self.scores_file = "hall_of_fame.json"
        self.max_entries = 10
        self.scores = self.load_scores()

    def load_scores(self):
        if os.path.exists(self.scores_file):
            with open(self.scores_file, 'r') as f:
                return json.load(f)
        return []

    def save_scores(self):
        with open(self.scores_file, 'w') as f:
            json.dump(self.scores, f)

    def add_score(self, name, shots, difficulty, rounds_won):
        # Check if the player already has a score
        player_score = next((score for score in self.scores if score["name"] == name), None)
        
        if player_score:
            # Update the score if the new score is better (more rounds won, or same rounds with fewer shots)
            if rounds_won > player_score["rounds_won"] or (rounds_won == player_score["rounds_won"] and shots < player_score["shots"]):
                player_score.update({
                    "shots": shots,
                    "difficulty": difficulty,
                    "rounds_won": rounds_won
                })
        else:
            # Add new score if the player doesn't have one yet
            self.scores.append({
                "name": name,
                "shots": shots,
                "difficulty": difficulty,
                "rounds_won": rounds_won
            })

        # Sort scores by rounds won (descending) and then by shots (ascending)
        self.scores.sort(key=lambda x: (-x["rounds_won"], x["shots"]))
        
        # Keep only top scores
        self.scores = self.scores[:self.max_entries]
        
        self.save_scores()

    def get_scores(self):
        return self.scores

class HallOfFameScreen(FloatLayout):
    def __init__(self, hall_of_fame, back_callback, **kwargs):
        super().__init__(**kwargs)
        self.hall_of_fame = hall_of_fame
        self.back_callback = back_callback
        
        # Add original background image
        with self.canvas.before:
            self.bg = Rectangle(source='assets/background.png', pos=self.pos, size=self.size)
        self.bind(size=self._update_rect, pos=self._update_rect)

        # Add semi-transparent overlay for better contrast
        with self.canvas.before:
            Color(0, 0, 0, 0.5)  # Semi-transparent black
            self.overlay = Rectangle(pos=self.pos, size=self.size)

        # Title
        title = Label(text="Hall of Fame", font_size=48, font_name='CustomFont', 
                      pos_hint={'center_x': 0.5, 'top': 0.95}, color=(1, 1, 1, 1))
        self.add_widget(title)

        # Create a container for the table with a background
        table_container = FloatLayout(size_hint=(0.9, 0.7), pos_hint={'center_x': 0.5, 'center_y': 0.5})
        with table_container.canvas.before:
            Color(0.2, 0.2, 0.2, 0.8)  # Dark gray, semi-transparent
            self.table_bg = RoundedRectangle(pos=table_container.pos, size=table_container.size, radius=[15])
        table_container.bind(pos=self._update_table_bg, size=self._update_table_bg)

        # Create a ScrollView to contain the table
        scroll_view = ScrollView(size_hint=(0.95, 0.95), pos_hint={'center_x': 0.5, 'center_y': 0.5})
        
        # Create the table layout
        table_layout = BoxLayout(orientation='vertical', spacing=2, size_hint_y=None, padding=[10, 10])
        table_layout.bind(minimum_height=table_layout.setter('height'))

        # Create header row
        header_row = BoxLayout(size_hint_y=None, height=50, spacing=2)
        headers = ['Rank', 'Name', 'Rounds Won', 'Shots', 'Difficulty']
        for header in headers:
            header_label = Label(text=header, size_hint_x=1, font_name='CustomFont', 
                                 color=(1, 1, 1, 1), bold=True, font_size=20)
            header_row.add_widget(header_label)
        table_layout.add_widget(header_row)

        # Add data rows
        for i, score in enumerate(self.hall_of_fame.get_scores(), 1):
            row = BoxLayout(size_hint_y=None, height=40, spacing=2)
            row_data = [str(i), score['name'], str(score['rounds_won']), str(score['shots']), score['difficulty']]
            for data in row_data:
                cell = Label(text=data, size_hint_x=1, font_name='CustomFont', color=(0.9, 0.9, 0.9, 1), font_size=16)
                row.add_widget(cell)
            
            # Add a subtle divider between rows
            with row.canvas.before:
                Color(0.3, 0.3, 0.3, 1)
                Rectangle(pos=(row.x, row.y), size=(Window.width * 0.9, 1))
            
            table_layout.add_widget(row)

        scroll_view.add_widget(table_layout)
        table_container.add_widget(scroll_view)
        self.add_widget(table_container)

        # Back button
        back_button = Button(text="Back", size_hint=(0.2, 0.08), pos_hint={'center_x': 0.5, 'y': 0.05},
                             background_color=(0.2, 0.6, 0.8, 1), color=(1, 1, 1, 1),
                             font_name='CustomFont', font_size=20)
        back_button.bind(on_press=self.on_back_button_press)
        self.add_widget(back_button)

    def on_back_button_press(self, instance):
        self.back_callback()

    def _update_rect(self, instance, value):
        self.bg.pos = instance.pos
        self.bg.size = instance.size
        self.overlay.pos = instance.pos
        self.overlay.size = instance.size

    def _update_table_bg(self, instance, value):
        self.table_bg.pos = instance.pos
        self.table_bg.size = instance.size

class HelpScreen(FloatLayout):
    def __init__(self, back_callback, **kwargs):
        super().__init__(**kwargs)
        
        # Add original background image
        with self.canvas.before:
            self.bg = Rectangle(source='assets/background.png', pos=self.pos, size=self.size)
        self.bind(size=self._update_rect, pos=self._update_rect)

        # Add semi-transparent overlay for better contrast
        with self.canvas.before:
            Color(0, 0, 0, 0.5)  # Semi-transparent black
            self.overlay = Rectangle(pos=self.pos, size=self.size)

        # Title
        title = Label(text="How to Play", font_size=48, font_name='CustomFont', 
                      pos_hint={'center_x': 0.5, 'top': 0.95}, color=(1, 1, 1, 1))
        self.add_widget(title)

        # Create a container for the instructions with a background
        instructions_container = FloatLayout(size_hint=(0.9, 0.7), pos_hint={'center_x': 0.5, 'center_y': 0.5})
        with instructions_container.canvas.before:
            Color(0.2, 0.2, 0.2, 0.8)  # Dark gray, semi-transparent
            self.instructions_bg = RoundedRectangle(pos=instructions_container.pos, size=instructions_container.size, radius=[15])
        instructions_container.bind(pos=self._update_instructions_bg, size=self._update_instructions_bg)

        help_text = """
        1. Adjust the cannon angle and power using the sliders.
        2. Select your projectile type: Bullet, Bombshell, or Laser.
        3. Click 'Fire!' to launch your projectile.
        4. Aim to hit the target while avoiding or destroying obstacles.
        5. Complete the level in as few shots as possible!
        
        Good luck, cannoneer!
        """

        help_label = Label(text=help_text, font_size=24, font_name='CustomFont',
                           size_hint=(0.9, 0.9), pos_hint={'center_x': 0.5, 'center_y': 0.5})
        instructions_container.add_widget(help_label)
        self.add_widget(instructions_container)

        # Back button
        back_button = Button(text="Back", size_hint=(0.2, 0.08), pos_hint={'center_x': 0.5, 'y': 0.05},
                             background_color=(0.2, 0.6, 0.8, 1), color=(1, 1, 1, 1),
                             font_name='CustomFont', font_size=20)
        back_button.bind(on_press=back_callback)
        self.add_widget(back_button)

    def _update_rect(self, instance, value):
        self.bg.pos = instance.pos
        self.bg.size = instance.size
        self.overlay.pos = instance.pos
        self.overlay.size = instance.size

    def _update_instructions_bg(self, instance, value):
        self.instructions_bg.pos = instance.pos
        self.instructions_bg.size = instance.size


class CannonGame(Widget):
    def __init__(self, difficulty, back_callback, hall_of_fame, audio_manager, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_interval(self.update, 1.0 / 60.0)
        
        # Background image
        with self.canvas.before:
            self.background = Image(source='assets/background.png', allow_stretch=True, keep_ratio=False)
            self.background.size = Window.size

        self.audio_manager = audio_manager
        self.difficulty = difficulty
        self.player_name = "Player"
        self.back_callback = back_callback
        self.hall_of_fame = hall_of_fame
        self.cannon = Cannon()
        self.target = Target()
        self.projectile = None
        self.shots = 0
        self.rounds_won = 0  # Initialize rounds_won
        self.obstacles = []
        self.reset_game()
        self.save_load_manager = SaveLoadManager()
        

        # Common button style
        button_style = {
            'font_name': 'CustomFont',
            'font_size': 18,
            'background_color': (0.2, 0.6, 0.8, 1),
            'color': (1, 1, 1, 1),
            'size_hint': (None, None),
            'size': (110, 40)
        }

        # Projectile selection - top left
        self.projectile_selection_layout = BoxLayout(
            orientation='horizontal', 
            size_hint=(None, None), 
            size=(340, 50), 
            pos=(10, Window.height - 60)
        )
        self.bullet_button = Button(text="Bullet", **button_style)
        self.bombshell_button = Button(text="Bombshell", **button_style)
        self.laser_button = Button(text="Laser", **button_style)
        self.projectile_selection_layout.add_widget(self.bullet_button)
        self.projectile_selection_layout.add_widget(self.bombshell_button)
        self.projectile_selection_layout.add_widget(self.laser_button)
        self.add_widget(self.projectile_selection_layout)

        # Set initial selected projectile type
        self.selected_projectile_type = "bullet"

        # Bind button events
        self.bullet_button.bind(on_press=self.select_bullet)
        self.bombshell_button.bind(on_press=self.select_bombshell)
        self.laser_button.bind(on_press=self.select_laser)
        
        # Back button - top right
        back_button = Button(
            text="Back", 
            pos=(Window.width - 120, Window.height - 60),
            **button_style
        )
        back_button.bind(on_press=self.back_to_menu)
        self.add_widget(back_button)

        # Save button - below the back button
        save_button = Button(
            text="Save", 
            pos=(Window.width - 120, Window.height - 110),  # 50 pixels below the back button
            **button_style
        )
        save_button.bind(on_press=self.save_game)
        self.add_widget(save_button)

        # Info label - moved under the projectile selection buttons
        self.info_label = Label(
            text="Angle: 45, Power: 200\nShots: 0",
            pos=(10, Window.height - 120),  # Adjusted position
            size_hint=(None, None),
            size=(340, 60),  # Increased height to accommodate two lines
            font_name='CustomFont',
            font_size=16,
            halign='left',
            valign='top'
        )
        self.info_label.bind(size=self.info_label.setter('text_size'))  # This ensures text alignment works
        self.add_widget(self.info_label)

        self.add_widget(self.cannon)

        # Create layout for sliders and fire button
        control_layout = BoxLayout(orientation='horizontal', size_hint=(None, None), size=(600, 100), pos=(10, 10))
        
        # Sliders
        angle_slider = Slider(min=0, max=90, value=self.cannon.angle, size_hint=(None, None), size=(200, 40), height=40)
        power_slider = Slider(min=100, max=700, value=self.cannon.power, size_hint=(None, None), size=(200, 40), height=40)

        # Slider labels
        angle_slider_label = Label(text="Angle", size_hint=(None, None), size=(100, 30), font_size=18, font_name='CustomFont')
        power_slider_label = Label(text="Power", size_hint=(None, None), size=(100, 30), font_size=18, font_name='CustomFont')

        # Add sliders and labels to the control layout
        control_layout.add_widget(angle_slider_label)
        control_layout.add_widget(angle_slider)
        control_layout.add_widget(power_slider_label)
        control_layout.add_widget(power_slider)

        # Fire button
        fire_button = Button(
            text="Fire!", 
            size_hint=(None, None), 
            size=(220, 80), 
            font_size=24,
            font_name='CustomFont',
            background_color=(1, 0, 0, 1), 
            color=(1, 1, 1, 1)
        )
        fire_button.bind(on_press=self.fire)

        # Add the control layout and fire button to the main widget
        self.add_widget(control_layout)
        control_layout.add_widget(fire_button)
        
        self.add_widget(self.target)

        # Force an update of the cannon to ensure it's rendered correctly
        self.cannon.update_cannon()
        
        Clock.schedule_interval(self.update, 1/60)

        # Bind sliders to functions
        angle_slider.bind(value=self.on_angle_slider_change)
        power_slider.bind(value=self.on_power_slider_change)

    def back_to_menu(self, instance):
        self.audio_manager.stop_game_music()
        self.audio_manager.play_menu_music()
        self.back_callback()

    def save_game(self, instance):
        game_state = self.save_load_manager.get_game_state(self)
        self.save_load_manager.save_game(game_state)
        print("Game saved successfully!")

    def load_game(self):
        game_state = self.save_load_manager.load_game()
        if game_state:
            self.save_load_manager.set_game_state(self, game_state)
            print("Game loaded successfully!")
        else:
            print("No saved game found.")

    def show_hall_of_fame(self, instance):
        hall_of_fame_screen = HallOfFameScreen(self.hall_of_fame, self.return_to_game)
        self.parent.add_widget(hall_of_fame_screen)
        self.parent.remove_widget(self)

    def show_help(self, instance):
        help_screen = HelpScreen(self.return_to_game)
        self.parent.add_widget(help_screen)
        self.parent.remove_widget(self)

    def return_to_game(self, instance):
        self.parent.add_widget(self)
        self.parent.remove_widget(instance.parent)
        
    def select_bullet(self, instance):
        self.selected_projectile_type = "bullet"

    def select_bombshell(self, instance):
        self.selected_projectile_type = "bombshell"

    def select_laser(self, instance):
        self.selected_projectile_type = "laser"
        

    def on_angle_slider_change(self, instance, value):
        self.cannon.angle = value
        self.update_info()

    def on_power_slider_change(self, instance, value):
        self.cannon.power = value
        self.update_info()

    def reset_game(self):
        self.reset_target()
        self.generate_obstacles()

    def reset_target(self):
        self.target.pos = (Window.width - 80, random.randint(50, Window.height - 80))
        
    def is_position_valid(self, pos, size, min_distance):
            # Check distance from target
            if distance_between_points(pos, self.target.pos) < min_distance:
                return False

            # Check for overlap with existing obstacles
            for obs in self.obstacles:
                if distance_between_points(pos, obs.pos) < min_distance:
                    return False

            return True    
           
    def generate_obstacles(self):
        # Remove existing obstacles
        for obstacle in self.obstacles:
            self.remove_widget(obstacle)
        self.obstacles.clear()

        # Define the number of obstacles based on difficulty
        num_obstacles = {
            'easy': 2,
            'medium': 4,
            'hard': 6
        }.get(self.difficulty, 2)

        obstacle_size = (80, 80)
        perpetio_size = (200, 200)  # Larger size for Perpetio
        min_distance = 150  # Minimum distance between obstacles and between obstacles and target
        max_attempts = 100  # Max attempts to place an obstacle to prevent infinite loops

        # Define obstacle types
        obstacle_types = [Rock, BulletproofMirror, Perpetio]

        # Calculate the right boundary of the cannon
        cannon_right = self.cannon.pos[0] + self.cannon.size[0]

        attempts = 0
        while len(self.obstacles) < num_obstacles and attempts < max_attempts:
            attempts += 1

            # Generate a random position within the game area, to the right of the cannon
            pos_x = random.randint(cannon_right + 100, Window.width - obstacle_size[0] - 100)
            pos_y = random.randint(100, Window.height - obstacle_size[1] - 100)
            pos = (pos_x, pos_y)

            # Choose the obstacle type
            obstacle_type = random.choice(obstacle_types)
            
            # Determine the size based on the obstacle type
            current_size = perpetio_size if obstacle_type == Perpetio else obstacle_size

            # Check if the position is valid (not overlapping with existing obstacles or the target)
            if self.is_position_valid(pos, current_size, min_distance):
                # Create the obstacle based on the selected type
                if obstacle_type == Rock:
                    obstacle = Rock(pos=pos, size=obstacle_size)
                elif obstacle_type == BulletproofMirror:
                    angle = random.uniform(0, 360)  # Random angle between 0 and 360 degrees
                    obstacle = BulletproofMirror(pos=pos, size=obstacle_size, angle=angle)
                elif obstacle_type == Perpetio:
                    obstacle = Perpetio(pos=pos, size=perpetio_size)

                # Add the obstacle to the game and the list of obstacles
                self.obstacles.append(obstacle)
                self.add_widget(obstacle)

    def fire(self, instance):
        if not self.projectile:
            # Get the muzzle position from the cannon
            muzzle_x, muzzle_y = self.cannon.get_muzzle_pos()
            
            # Choose the projectile type
            projectile_type = "bullet"  # Or "bombshell" or "laser", this should come from user input

             # Create the projectile based on the selected type
            if self.selected_projectile_type == "bullet":
                self.projectile = Bullet(muzzle_x, muzzle_y, self.cannon.angle, self.cannon.power)
            elif self.selected_projectile_type == "bombshell":
                self.projectile = Bombshell(muzzle_x, muzzle_y, self.cannon.angle, self.cannon.power)
            elif self.selected_projectile_type == "laser":
                self.projectile = Laser(muzzle_x, muzzle_y, self.cannon.angle)

            self.add_widget(self.projectile)
            self.shots += 1
            self.update_info()
            self.audio_manager.play_cannon_shot()

    def update_info(self):
        self.info_label.text = f"Angle: {self.cannon.angle:.1f}, Power: {self.cannon.power:.1f}\nShots: {self.shots}, Rounds Won: {self.rounds_won}"

    def update(self, dt):
        if self.projectile is None:
            return  # Exit early if there's no projectile

        if isinstance(self.projectile, Laser):
            # Update laser projectile
            should_remove, new_pos = self.projectile.move(dt)
            
            # Check collision with obstacles
            obstacle = self.projectile.check_overlap(self.obstacles)
            if isinstance(obstacle, BulletproofMirror):
                # Reflect the laser if it hits a Bulletproof Mirror
                obstacle.reflect_laser(self.projectile)
            elif isinstance(obstacle, Perpetio):
                # Perpetio cannot be destroyed, but should stop the laser
                self.remove_widget(self.projectile)
                self.projectile = None
            elif obstacle:
                # Remove other obstacles on collision
                self.remove_widget(obstacle)
                self.obstacles.remove(obstacle)
                
            # Check for collision with the target
            if self.projectile and self.projectile.check_overlap([self.target]):
                print(f"Target hit in {self.shots} shots!")
                self.rounds_won += 1
                self.hall_of_fame.add_score(self.player_name, self.shots, self.difficulty, self.rounds_won)
                self.remove_widget(self.projectile)
                self.projectile = None
                self.shots = 0
                self.reset_game()
                self.update_info()
            elif should_remove:
                # If the laser should be removed (out of bounds, etc.)
                self.remove_widget(self.projectile)
                self.projectile = None

        elif isinstance(self.projectile, Projectile):
            # Update cannonball projectile
            self.projectile.move(dt)
            
            # Check for collision with obstacles
            obstacle = self.projectile.check_overlap(self.obstacles)
            if obstacle:
                self.audio_manager.play_obstacle_hit()
                if isinstance(obstacle, Perpetio):
                    # Perpetio cannot be destroyed, but should stop the projectile
                    self.remove_widget(self.projectile)
                    self.projectile = None
                else:
                    # Remove regular obstacles on collision
                    self.remove_widget(obstacle)
                    self.obstacles.remove(obstacle)
                    self.remove_widget(self.projectile)
                    self.projectile = None

            # Check for collision with the target
            if self.projectile and self.projectile.check_overlap([self.target]):
                self.audio_manager.play_target_hit()
                print(f"Target hit in {self.shots} shots!")
                self.rounds_won += 1
                self.hall_of_fame.add_score("Player", self.shots, self.difficulty, self.rounds_won)
                self.remove_widget(self.projectile)
                self.projectile = None
                self.shots = 0
                self.reset_game()
                self.update_info()
            
            # Remove the projectile if it's out of bounds
            elif self.projectile and self.projectile.out_of_bounds(self.width, self.height):
                self.remove_widget(self.projectile)
                self.projectile = None
        
        else:
            # If for some reason projectile type isn't handled
            print("Unknown projectile type")
            self.projectile = None

# Register the custom font
LabelBase.register(name='CustomFont', fn_regular='assets/GHOST-TOWN.ttf')                

class AudioManager:
    def __init__(self):
        self.menu_music = SoundLoader.load('assets/menu_music.wav')
        self.game_music = SoundLoader.load('assets/game_music.wav')
        self.cannon_shot = SoundLoader.load('assets/cannon_shot.wav')
        self.obstacle_hit = SoundLoader.load('assets/obstacle_hit.wav')
        self.target_hit = SoundLoader.load('assets/target_hit.wav')

    def play_menu_music(self):
        if self.menu_music:
            self.menu_music.loop = True
            self.menu_music.play()

    def stop_menu_music(self):
        if self.menu_music:
            self.menu_music.stop()

    def play_game_music(self):
        if self.game_music:
            self.game_music.loop = True
            self.game_music.play()

    def stop_game_music(self):
        if self.game_music:
            self.game_music.stop()

    def play_cannon_shot(self):
        if self.cannon_shot:
            self.cannon_shot.play()

    def play_obstacle_hit(self):
        if self.obstacle_hit:
            self.obstacle_hit.play()

    def play_target_hit(self):
        if self.target_hit:
            self.target_hit.play()

class StartPage(FloatLayout):
    def __init__(self, start_game_callback, load_game_callback, show_hall_of_fame_callback, show_help_callback, **kwargs):
        super().__init__(**kwargs)
        self.start_game_callback = start_game_callback
        self.load_game_callback = load_game_callback
        self.show_hall_of_fame_callback = show_hall_of_fame_callback
        self.show_help_callback = show_help_callback

        # Background image
        with self.canvas.before:
            self.bg_image = Image(source='assets/background.png', allow_stretch=True, keep_ratio=False)
            self.bg_image.size = self.size
            self.bg_image.pos = self.pos
            self.bind(size=self._update_bg_size, pos=self._update_bg_pos)

        # Title with custom font
        title = Label(text="Cannon Game", font_size=40, font_name='CustomFont', color=(1, 1, 1, 1), 
                      pos_hint={'center_x': 0.5, 'center_y': 0.8})
        self.add_widget(title)
        
        # Create menu layout for vertical stacking
        self.menu_layout = BoxLayout(orientation='vertical', spacing=10, padding=[50, 50, 50, 50])

        # Create horizontal layout for the buttons
        buttons_layout = BoxLayout(
            orientation='horizontal', 
            spacing=20, 
            size_hint=(None, None),
            width=500,  # Set the width to fit the buttons and center them
            height=50
        )

        # Create menu buttons
        load_button = Button(
            text="Load", size_hint=(None, None), size=(150, 50),
            font_name='CustomFont', color=(1, 1, 1, 1)
        )
        load_button.bind(on_press=self.load_game_callback)
        
        hall_of_fame_button = Button(
            text="Hall of Fame", size_hint=(None, None), size=(150, 50),
            font_name='CustomFont', color=(1, 1, 1, 1)
        )
        hall_of_fame_button.bind(on_press=self.show_hall_of_fame_callback)
        
        help_button = Button(
            text="Help", size_hint=(None, None), size=(150, 50),
            font_name='CustomFont', color=(1, 1, 1, 1)
        )
        help_button.bind(on_press=self.show_help_callback)

        # Add buttons to the horizontal layout
        buttons_layout.add_widget(load_button)
        buttons_layout.add_widget(hall_of_fame_button)
        buttons_layout.add_widget(help_button)

        # Center the buttons layout by setting its pos_hint
        buttons_layout.pos_hint = {'center_x': 0.5}

        # Add the buttons layout to the menu layout
        self.menu_layout.add_widget(buttons_layout)

        # Add menu layout to the game
        self.add_widget(self.menu_layout)

        # Difficulty buttons with custom font
        difficulties = ['Easy', 'Medium', 'Hard']
        for i, diff in enumerate(difficulties):
            btn = Button(text=diff, size_hint=(0.3, 0.1), 
                         pos_hint={'center_x': 0.5, 'center_y': 0.6 - i * 0.15},
                         background_color=(0.2, 0.6, 0.8, 1), color=(1, 1, 1, 1),
                         font_size=20, font_name='CustomFont')
            btn.bind(on_press=lambda _, d=diff.lower(): self.start_game_callback(d))
            self.add_widget(btn)

    def _update_bg_size(self, *args):
        self.bg_image.size = self.size

    def _update_bg_pos(self, *args):
        self.bg_image.pos = self.pos
        
class CannonApp(App):
    def build(self):
        self.root = FloatLayout()
        self.hall_of_fame = HallOfFame()
        self.audio_manager = AudioManager()
        self.show_start_page()
        return self.root

    def show_start_page(self, *args):
        self.root.clear_widgets()
        self.start_page = StartPage(
            start_game_callback=self.start_game,
            load_game_callback=self.load_game,
            show_hall_of_fame_callback=self.show_hall_of_fame,
            show_help_callback=self.show_help
        )
        self.root.add_widget(self.start_page)
        self.audio_manager.play_menu_music()

    def start_game(self, difficulty):
        self.root.clear_widgets()
        self.audio_manager.stop_menu_music()
        self.audio_manager.play_game_music()
        game = CannonGame(difficulty, back_callback=self.show_start_page, hall_of_fame=self.hall_of_fame, audio_manager=self.audio_manager)
        self.root.add_widget(game)

    def load_game(self, instance):
        self.root.clear_widgets()
        game = CannonGame("easy", back_callback=self.show_start_page, hall_of_fame=self.hall_of_fame)
        game.load_game()
        self.root.add_widget(game)

    def show_hall_of_fame(self, instance):
        self.root.clear_widgets()
        hall_of_fame_screen = HallOfFameScreen(self.hall_of_fame, back_callback=self.show_start_page)
        self.root.add_widget(hall_of_fame_screen)

    def show_help(self, instance):
        self.root.clear_widgets()
        help_screen = HelpScreen(back_callback=self.show_start_page)
        self.root.add_widget(help_screen)

if __name__ == '__main__':
    CannonApp().run()