#!/bin/bash
# gravar.sh "mensagem" caminhos...  → commit e push na main, com nova tentativa
set -e; M=$1; shift; git config user.name "github-actions[bot]"; git config user.email "41898282+github-actions[bot]@users.noreply.github.com"; git add -A "$@"; git diff --cached --quiet && { echo "sem mudança"; exit 0; }
git commit -qm "$M"; for i in 1 2 3; do git pull -q --rebase --autostash origin "$GITHUB_REF_NAME" && git push -q origin "HEAD:$GITHUB_REF_NAME" && exit 0; sleep 5; done; exit 1
