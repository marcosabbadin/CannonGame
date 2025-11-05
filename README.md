Overview

Cannon Game is a physics-based shooting game built with Python and Kivy.
The player controls a cannon and must adjust the angle and power to hit the target while avoiding or destroying obstacles.
It features multiple projectile types, difficulty levels, sound effects, save/load mechanics, a Hall of Fame leaderboard, and a help screen for new players.

This project was developed as a final project for the Bachelor's degree in Artificial Intelligence at Università degli Studi di Pavia.

🧩 Features

🎯 Aim and shoot using adjustable angle and power sliders

💣 Three projectile types:

Bullet – standard projectile

Bombshell – penetrates and explodes

Laser – fast beam that reflects on mirrors

🪨 Various obstacles:

Rock – destructible barrier

Bulletproof Mirror – reflects lasers

Perpetio – indestructible object

⚙️ Three difficulty levels: Easy, Medium, Hard

💾 Save and load game progress

🏆 Hall of Fame leaderboard for top players

🎧 Audio system for music and sound effects

🆘 Help screen explaining gameplay instructions

🌄 Fullscreen 1920×1080 environment with graphical UI

🕹️ How to Play

Launch the game:

python main.py


From the main menu:

Choose a difficulty level to start a new game

Or Load a previously saved game

View the Hall of Fame or Help screen

In the game:

Adjust angle and power using sliders

Select your projectile type (Bullet, Bombshell, Laser)

Press Fire! to shoot

Hit the target while avoiding obstacles

Fewer shots and more rounds won earn higher scores!

You can save your progress or return to the menu anytime.

⚙️ Requirements

Install dependencies with:

pip install kivy


💡 Python 3.8+ is recommended.

🧠 Technical Details

Language: Python

Framework: Kivy

Graphics: Custom UI with .kv and assets/ textures

Audio: kivy.core.audio.SoundLoader

Game Logic: OOP structure with multiple projectile and obstacle classes

Save System: JSON-based serialization

Leaderboard: Persistent JSON-based Hall of Fame

Physics: Simple 2D projectile motion with gravity and reflection

🗂️ Project Structure
cannongame/
│
├── main.py                  # Main game script
├── assets/
│   ├── background.png
│   ├── player.png
│   ├── enemy.png
│   ├── rock.png
│   ├── bombshell.png
│   ├── laser.png
│   ├── perpetio.png
│   ├── wheels.png
│   ├── GHOST-TOWN.ttf       # Custom font
│   ├── menu_music.wav
│   ├── game_music.wav
│   ├── cannon_shot.wav
│   ├── obstacle_hit.wav
│   └── target_hit.wav
├── hall_of_fame.json        # Stores leaderboard data
├── cannon_game_save.json    # Stores saved game state
└── README.md

🚀 Future Improvements

Add multiplayer mode

Introduce wind and gravity variations

Add animated explosions and particle effects

Implement progressive levels and rewards

Create a mobile version using KivyMD

👨‍💻 Author

Marco Sabbadin
Bachelor’s Degree in Artificial Intelligence
Università degli Studi di Pavia
