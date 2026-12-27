#!/bin/bash
# produz o episódio e guarda vídeo, capa e legenda no Release "pronto-<id>"
set -e; E=$1; T="pronto-$E"; bash produzir.sh "episodios/$E"
gh release delete "$T" --cleanup-tag --yes >/dev/null 2>&1 || true
gh release create "$T" saida/video.mp4 saida/capa.jpg saida/legenda.txt saida/conferencia.jpg --title "Pronto: $E" --notes-file saida/legenda.txt
{ echo "## $E está pronto"; echo "Assistir: $GITHUB_SERVER_URL/$GITHUB_REPOSITORY/releases/tag/$T"; echo '```'; cat saida/legenda.txt; echo '```'; } >> "$GITHUB_STEP_SUMMARY"
