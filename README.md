# Rogueclone
Rogueclone is a "clone" of Rogue(1980) for the terminal developed in 8 days for a school project which [clocs](https://github.com/AlDanial/cloc) 
in at 2580 lines of python, it tries to reimplement as much of Rogue as possible in somewhat close fashion, 
the goal here is to carry the spirit of the mechanics and not their exact implementation, in pure python 
using only curses as an external dependency(which is preinstalled on most unix systems)  
## Install instructions
Since it's just a python script to run it on linux/macos you just have to clone the repository with  
```bash
git clone https://github.com/Creator565/rogueclone.git
```
and then it can be run from inside the repo with:
```bash
python3 main.py
```
Rogueclone requires python>=3.11 and curses, which comes preinstalled on most unix system and can be installed on windows with:
```bash
pip install windows-curses
```  
## controls
You can cycle through the menus with TAB in the order game->inventory->stat->game.  
In the game menu, you can move with WASD or the arrow keys and you can press 'q' to quit the game.  
In the inventory menu, you can move cycle through the items with the up and down keys, you can use/equip/unequip an item with SEND
(the first 2 rows are your equipment slots marked by 'w' for weapon and 'a' for armor), you can throw an item with 't' and then selecting the 
direction by pressing their respectiv movement keys, you can cast items in the same way as throwing but pressing 'c' instead.
In the stats menu you can scroll with the up and down arrow keys.  
## feature parity
Rogueclone implements only some of the feature of the original Rogue, due to the 8 day time limit and the enspaghettification of the code.  
### It implements:
- Procedural level generation
- An inventory system
- Enemies with pathfinding
- Turn based combat inspired by dnd mechanics
- Randomly generated loot
- Upgradable weapons
- An equipment system
- Consumables
- Spell casting
- Throwing objects
- Enemy and loot scaling
- Obfuscated names  
### It doesn't implement:
- Dark levels
- Rings
- A good chunck of the rods and scrolls
- Enemies with special effects
- The amulet at the end of the game
- Ranged weapons(bows, crossbows and slingshots)
- Gold
- Different enemy AIs
- Cursed items  
### It differs in:
- Item, enemy and player stats
- Damage calculations
- Attack hit calculations
- Level generation
- UI and controls
- Enemy interactions  
## Development synopsis
Rogueclone's development started slowly with a prototyping phase for the item system, since the original plans wwere going to include items gaining and losing the ability do perform certain actions i landed on using a very generic component system inspired by unity's component system. Afterwards i started actual development on the game going slowly and trying to mantain a clear architecture, by that point i only had 4 days left on development and barely any of the game done so from that point onwards the code got progressively less and less organized and closer to pure spaghetti, as is testified by the sheer amount of circular import errors Pyright reports which are all narrowly avoided by either using only the annotations or putting the import in some other place so it doesn't get called at the wrong time, this spaghettifications makes later code very hard to follow as it's hard to know where a specific behaviour's code is located or how many different files it's split across, due to this quality i will certanly not pick this project back up as implementing anything other then more items/effects/enemies would probalbly require refactoring half the project. Halway through the project i also picked up tracking the current development objectives using [Backlog.md](https://github.com/MrLesk/Backlog.md/) which i then dropped towards the end when implementing as much as possible in as little time as possible was the priority. The time crunch also means that all features implemented near the end are mostly not playtested and prone to bugging out and the ui around them is not very user friendly.
## AI use
For this project, as for all my work in programming, the bulk of my AI is to do the same things i used google and stackoverflow back in the day, that is either searching for documentation or a specific error and hoping that there is a simple answer to find, for example i asked AI to tell me how to set a background color in curses and it showed me stdscr.bkgd(" ", curses.color_pair(n)), or i asked it about color pallets and it told me that pure black is 16 on the large color pallets and 8 on the 8/16bit ones, or i pasted the error message python was giving about no consistent function ordering and it told me that ABC can cause that when inheriting.  
In general AI never had widespread read access to my code base, but only had controlled examples and snippets to act as context to the errors i was having, with the sole exception of one particularly insideous bug which was in my own implementation of deep_copy for my classes, which was not preserving the class and causing the display name of new items to always show 0 bonus damage, which AI was able to track down to my deep_copy implementation and suggested replacing it with deepcopy from the copy module, which i really should have done from the start.  
Overall while i had AI assistance, none of the code here can be considered AI generated and my AI use can be considered sparce and i think resonable
