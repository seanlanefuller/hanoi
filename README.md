# Tower of Hanoi - Modern

A modern, visually appealing implementation of the classic Tower of Hanoi puzzle game using Python and Pygame.

![Hanoi Gameplay](hanoi.png)

## Features

- **Modern Aesthetics**: Soft color palette with smooth animations.
- **Dynamic Difficulty**: Choose between 3 to 8 disks to challenge yourself.
- **Real-time Stats**: Tracks your moves and time elapsed.
- **Interactive Gameplay**: Simple click-to-select and click-to-move mechanics.
- **Victory Screen**: Celebrates your success with a clean summary of your performance.

## Requirements

- Python 3.x
- Pygame

## Installation

1. Clone the repository.
2. Install the required dependencies:
   ```bash
   pip install pygame
   ```

## How to Play

1. Run the game:
   ```bash
   python hanoi.py
   ```
2. **Select a Rod**: Click on a rod to select the top disk.
3. **Move to Destination**: Click on another rod to move the selected disk there.
4. **Rules**: 
   - You can only move one disk at a time.
   - A larger disk cannot be placed on top of a smaller disk.
   - The goal is to move all disks from the first rod to the last rod.

## Controls

- **Left Click**: Select or move a disk.
- **Right Click**: Deselect the current rod.
- **Numbers (3-8)**: Change the number of disks (via UI buttons).
- **RESET Button**: Restart the game at any time.

## License

This project is licensed under the MIT License - see the [LICENSE.md](LICENSE.md) file for details.
