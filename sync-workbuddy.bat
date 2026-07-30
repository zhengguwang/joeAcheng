@echo off
REM ============================================================
REM  WorkBuddy cross-PC sync: commit + push
REM  RUN ONLY when WorkBuddy is fully closed (releases SQLite lock)
REM ============================================================
cd /d %USERPROFILE%\.workbuddy
git add -A
git commit -m "sync: %date% %time% (closed-state)"
git push origin master
echo.
echo [WorkBuddy Sync] Done. Check output above for errors.
pause
