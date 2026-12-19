---
id: TASK-2
title: Refactor board
status: Done
assignee: []
created_date: '2026-12-18T23:50:54Z'
updated_date: '2026-12-19T11:28:06Z'
labels:
  - refactor
dependencies: []
priority: high
type: chore
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Refactor ```board.py``` into a normal class and modify cell storage to use a Cell class which stores discovered status and allows for the cell to posses multiple CellTypes, as that makes it possible to use a single instance of the Board to store the map and the position of the enemies and items, which makes it very convienient to check for collisions with enemies and items alike instead of having a secondary board representation or going through the list of all enemies and checking for collisions against all of them every time, this also makes it possible to store multiple board states at the same time easely
<!-- SECTION:DESCRIPTION:END -->
