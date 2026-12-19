---
id: TASK-3
title: Make game module
status: To Do
assignee: []
created_date: '2026-12-18T23:55:22Z'
updated_date: '2026-12-19T00:14:52Z'
labels: []
milestone: m-0
dependencies:
  - TASK-2
priority: high
type: feature
ordinal: 3000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Make a game module which handles the input for the main game window and handles the storage and creation of Boards.  
This makes input handling cleaner and improves the handling of Boards by separating the logic.
This also cleans up the main game loop by making it a state switching loop while the single menus handle their own game loop isolated from the rest, since the Game would handle itself like inventory does in the current implementation(inventory.run).
<!-- SECTION:DESCRIPTION:END -->
