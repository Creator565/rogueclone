---
id: TASK-7
title: Implement item_blueprint_registry
status: To Do
assignee: []
created_date: '2026-12-19T00:09:18Z'
updated_date: '2026-12-19T00:15:59Z'
labels: []
milestone: m-0
dependencies:
  - TASK-6
priority: medium
type: feature
ordinal: 7000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Implement the item_blueprint_registry, which is a global dict mapping every ItemId to a blueprint instance of it's corresponding item which gets deepcopied to obtain the Item instance that is actually used every time that specific item is created.  
Along with the item_blueprint_registry implement helper functions to more quickly and concisely populate the registry
<!-- SECTION:DESCRIPTION:END -->
