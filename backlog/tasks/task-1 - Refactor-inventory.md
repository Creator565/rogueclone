---
id: TASK-1
title: Refactor inventory
status: To Do
assignee: []
created_date: '2026-12-18T23:45:58Z'
updated_date: '2026-12-19T00:16:05Z'
labels:
  - refactor
dependencies: []
priority: low
type: chore
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Refactor inventory into a normal class, with  ```inventory.py``` being the class and ```inventory_disp.py``` being the display functions, and then give ownership of the inventory instance to the player module.  
This is because logically the player should owns the inventory, so actually making it so reduces the use of globals and allows for easier serialization and resets, it also improves readability by changing inventory manipulation  from ```inventory.inventory```
 to ```player.inventory``` which i believe is clearer and easier to understand.  
This change also splits the definitions into 2 clearly defined files which would also improve the quality of life when working with them
<!-- SECTION:DESCRIPTION:END -->
