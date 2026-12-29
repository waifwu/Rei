# The Windows installer's own part (electron-builder.yml, nsis.include).
#
# Before it installs, electron-builder's installer asks PowerShell whether the game is open, and takes the
# exit code 0 for a yes. Wine and Proton (Steam Deck) have a powershell.exe that runs nothing and always
# exits with 0, so there the installer said the game was open, could not close it and never installed.
#
# So PowerShell is first asked for an exit code that only one that runs its command gives. Without it the
# installer looks for the game with tasklist, its own way where there is no PowerShell. On Windows nothing changes.
#
# electron-builder has the same correction in 27 (its pull request 10442): with that version this file can go.

# The installer leaves these two out once customCheckAppRunning is there, and its check needs them
!include "getProcessInfo.nsh"
Var pid

!macro customCheckAppRunning
  !insertmacro IS_POWERSHELL_AVAILABLE
  ${if} $IsPowerShellAvailable == 0
    nsExec::Exec `"$PowerShellPath" -NoProfile -NonInteractive -C "exit 37"`
    Pop $0
    ${if} $0 != 37
      StrCpy $IsPowerShellAvailable 1
    ${endIf}
  ${endIf}
  !insertmacro _CHECK_APP_RUNNING
!macroend
