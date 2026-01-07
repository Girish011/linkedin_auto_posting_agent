#!/bin/bash
# Script to check implementation progress

echo "📊 LinkedIn Agent Implementation Progress"
echo "=========================================="
echo ""

# Count tasks
TOTAL=$(grep -c "Task [0-9]" tasks.md)
COMPLETED=$(grep -c "\[x\] 🟢" tasks.md)
IN_PROGRESS=$(grep -c "\[x\] 🟡" tasks.md)
PENDING=$(grep -c "\[ \] 🔴" tasks.md)

echo "📈 Task Status:"
echo "  Total Tasks: $TOTAL"
echo "  ✅ Completed: $COMPLETED"
echo "  🟡 In Progress: $IN_PROGRESS"
echo "  🔴 Pending: $PENDING"
echo ""

# Calculate percentage
if [ $TOTAL -gt 0 ]; then
    PERCENTAGE=$((COMPLETED * 100 / TOTAL))
    echo "  Progress: $PERCENTAGE%"
fi

echo ""
echo "📝 Recent Commits:"
git log --oneline -10

echo ""
echo "📋 Last Completed Tasks:"
grep "\[x\] 🟢" tasks.md | tail -5

echo ""
echo "⏭️  Next Pending Tasks:"
grep "\[ \] 🔴" tasks.md | head -5

