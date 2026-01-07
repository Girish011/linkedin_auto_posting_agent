# Agent Mode Prompt for Cursor AI

## Quick Start Command

Copy and paste this prompt into Cursor AI chat to continue implementing all tasks:

```
Please continue implementing the LinkedIn Autonomous Posting Agent project following the tasks.md file. 

Instructions:
1. Work through tasks sequentially starting from the first incomplete task
2. Complete each task fully before moving to the next
3. Update tasks.md to mark completed tasks with [x] 🟢
4. Commit changes after each major task with descriptive commit messages
5. Follow all coding standards from .cursorrules
6. Write tests for each component
7. Handle errors gracefully with proper logging
8. Continue until all Phase 1 (MVP Foundation) tasks are complete

Current status: Task 1.1.2 is complete. Start with Task 1.1.3.

For each task:
- Read the task requirements carefully
- Implement the code following .cursorrules standards
- Test the implementation
- Update tasks.md
- Commit with format: "feat: Complete Task X.X.X - Description"
- Move to next task

Continue working through all tasks systematically.
```

## Extended Agent Mode Prompt (For Overnight Implementation)

```
I need you to implement the entire LinkedIn Autonomous Posting Agent project following tasks.md systematically.

WORKFLOW:
1. Read tasks.md and identify the next incomplete task
2. Read relevant documentation (.cursorrules, PRD, PROJECT_SETUP.md)
3. Implement the task completely:
   - Write all required code files
   - Add proper error handling
   - Add logging
   - Write unit tests
   - Follow type hints and code style
4. Test the implementation
5. Update tasks.md: Change [ ] 🔴 to [x] 🟢
6. Commit: git commit -m "feat: Complete Task X.X.X - Description"
7. Move to next task
8. Repeat until all Phase 1 tasks complete

PRIORITIES:
- Complete tasks in order (respect dependencies)
- Don't skip tests
- Don't skip error handling
- Don't skip logging
- Update tasks.md after each completion
- Commit frequently

CURRENT STATUS:
- ✅ Task 1.1.1: Repository structure created
- ✅ Task 1.1.2: Poetry environment setup
- ⏭️ Next: Task 1.1.3: Environment configuration

Start with Task 1.1.3 and continue through all Phase 1 tasks (1.1 through 1.10).
```

## Batch Implementation Commands

### For Phase 1.1 (Project Setup)
```
Implement all remaining tasks in Phase 1.1 (Project Setup):
- Task 1.1.3: Environment configuration (.env.example, config.py)
- Task 1.1.4: Docker development environment
- Task 1.1.5: Logging infrastructure

Complete each task fully, test, update tasks.md, and commit before moving to next.
```

### For Phase 1.2 (Database Layer)
```
Implement all tasks in Phase 1.2 (Database Layer):
- Task 1.2.1: Database models
- Task 1.2.2: Alembic migrations
- Task 1.2.3: Repository pattern
- Task 1.2.4: Database tests

Follow SQLAlchemy patterns from .cursorrules. Test all CRUD operations.
```

### For Complete Phase 1 (MVP Foundation)
```
Implement all remaining Phase 1 tasks (1.1 through 1.10) systematically:
- Complete each task fully
- Write tests for each component
- Update tasks.md after each completion
- Commit after each major task
- Follow all standards from .cursorrules

Start from Task 1.1.3 and work through to Task 1.10.4.
```

## Monitoring Progress

To check progress, use:
```bash
# Count completed tasks
grep -c "\[x\] 🟢" tasks.md

# Count remaining tasks
grep -c "\[ \] 🔴" tasks.md

# View recent commits
git log --oneline -20
```

## Resume After Interruption

If the agent stops, use this prompt to resume:
```
Continue implementing tasks from tasks.md. 

1. Check git log to see last completed task
2. Find next incomplete task in tasks.md
3. Continue from there
4. Update tasks.md and commit as you go
```

## Tips for Best Results

1. **Break into phases**: Ask to complete one phase at a time (e.g., "Complete Phase 1.1")
2. **Check progress**: Periodically check tasks.md and git log
3. **Review commits**: Ensure each task is properly committed
4. **Test frequently**: Run tests after each major component
5. **Handle errors**: If agent gets stuck, provide specific guidance

## Example Session Flow

```
You: [Paste the Extended Agent Mode Prompt above]

AI: [Implements Task 1.1.3, updates tasks.md, commits]
AI: [Implements Task 1.1.4, updates tasks.md, commits]
AI: [Continues through all tasks...]

You: [Wake up, check progress]
You: git log --oneline
You: grep "\[x\] 🟢" tasks.md | wc -l
```

