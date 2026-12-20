---
id: TASK-6
title: Implement Item
status: To Do
assignee: []
created_date: '2026-12-19T00:05:59Z'
updated_date: '2026-12-19T18:16:30Z'
labels: []
dependencies:
  - TASK-4
priority: high
type: feature
ordinal: 2500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Implement Item class, the Item class need to store an ItemId, the items durability and it's components.  
The Item can implement components, which are the data-driven specifications of what the item is capable of doing, each component, on top of storing the component specific data like max_throw_range or equippable_slot, must store the Effects it applies and provide a function to apply them to a target.  
The components which need to be implemented are:
- ConsumableComponent
- ThrowableComponent
- EquippableComponent
<!-- SECTION:DESCRIPTION:END -->
