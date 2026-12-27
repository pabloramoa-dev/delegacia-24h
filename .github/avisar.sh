#!/bin/bash
# avisar.sh etiqueta "título" "texto"  → abre um aviso (issue) ou comenta no que já está aberto
gh label create "$1" --color B60205 --force >/dev/null 2>&1 || true; N=$(gh issue list --label "$1" --state open --json number -q '.[0].number'); if [ -n "$N" ]; then gh issue comment "$N" --body "$2. $3"; else gh issue create --title "$2" --label "$1" --body "$3"; fi
