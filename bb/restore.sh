#!/usr/bin/env bash
# Restore portable bb preferences and community plugins on a new machine.
# Secrets, auth tokens, thread history (bb.db), and host IDs stay local.

set -euo pipefail

if ! command -v bb >/dev/null 2>&1; then
  echo "bb CLI not found on PATH; skipping bb restore."
  exit 0
fi

# General settings
bb settings general showKeyboardHints true
bb settings general steerActiveThreadOnEnter false
bb settings general terminalCopyOnSelect true
bb settings general confirmThreadArchive true
bb settings general confirmDesktopQuit true
bb settings general showDiagnosticEvents false
bb settings general keepHistoryAfterContextClear false
bb settings general summarizeShellCommands true
bb settings general resumeThreadsAfterRestart false
bb settings general streamerMode false
bb settings general allowFastServiceTier false
bb settings general telemetryEnabled false
bb settings general managedBranchPrefix "bb/"
bb settings general idleProviderSessionTimeoutMinutes 30
bb settings general machineGitCredentialsEnabled true
bb settings general localNetworkEnabled false
bb settings general earlyAdopter true
bb settings general showUnhandledProviderEvents false

# Completed-turn display overrides
bb settings completed-turns acp-mistral-vibe flat

# Community plugins (ignore already-installed errors)
bb plugin install agent-traces || true
bb plugin install antigravity-plus || true
