---
id: TASK-7
title: Implement item_blueprint_registry
status: Done
assignee: []
created_date: '2026-12-19T00:09:18Z'
updated_date: '2026-12-21T07:34:39Z'
field_updated_at:
  status: '2026-12-21T07:34:39.347Z'
labels: []
dependencies:
  - TASK-6
priority: medium
type: feature
ordinal: 10000
workflow_history:
  - at: '2026-12-21T07:08:36Z'
    from: To Do
    status: In Progress
  - at: '2026-12-21T07:34:39Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Implement the item_blueprint_registry, which is a global dict mapping every ItemId to a blueprint instance of it's corresponding item which gets deepcopied to obtain the Item instance that is actually used every time that specific item is created.  
Along with the item_blueprint_registry implement helper functions to more quickly and concisely populate the registry
<!-- SECTION:DESCRIPTION:END -->
