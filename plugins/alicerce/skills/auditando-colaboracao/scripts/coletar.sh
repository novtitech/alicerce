#!/usr/bin/env bash
# Coletor somente leitura dos dados de colaboração do GitHub. Saída: JSON no stdout.
# Uso: coletar.sh [dias=14] [repo=dono/nome]
# Requer gh autenticado e jq. O que o token não puder ler vira "sem acesso".
set -uo pipefail

dias="${1:-14}"
repo="${2:-$(gh repo view --json nameWithOwner -q .nameWithOwner 2>/dev/null)}"
[ -n "$repo" ] || { echo '{"erro":"não foi possível identificar o repositório"}'; exit 1; }

desde=$(date -u -d "-${dias} days" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -v-"${dias}"d +%Y-%m-%dT%H:%M:%SZ)
padrao=$(gh api "repos/$repo" -q .default_branch 2>/dev/null || echo main)
governanca='^(\.claude/|\.github/|\.alicerce/|AGENTS\.md|CLAUDE\.md|CONTRIBUTING\.md|SECURITY\.md|alicerce\.toml)'
titulo_cc='^(feat|fix|docs|refactor|perf|test|build|ci|chore|revert)(\([^)]+\))?!?: [^A-Z]'

# O gh imprime o corpo do erro no stdout: decida pelo código de saída, nunca pelo texto.
api_json() {
  local saida
  if saida=$(gh api "$@" 2>/dev/null) && jq -e . >/dev/null 2>&1 <<<"$saida"; then
    printf '%s' "$saida"
  else
    return 1
  fi
}

if bruto=$(api_json "repos/$repo/branches/$padrao/protection"); then
  protecao=$(jq -c '{
    pr_obrigatorio: (.required_pull_request_reviews != null),
    aprovacoes: (.required_pull_request_reviews.required_approving_review_count // 0),
    codeowners: (.required_pull_request_reviews.require_code_owner_reviews // false),
    admins_incluidos: (.enforce_admins.enabled // false),
    checks: (.required_status_checks.contexts // []),
    force_push: (.allow_force_pushes.enabled // false)}' <<<"$bruto")
elif [[ "$(gh api "repos/$repo/branches/$padrao/protection" 2>&1)" == *"Branch not protected"* ]]; then
  protecao='"sem proteção clássica"'
else
  protecao='"sem acesso"'
fi
# Rulesets (a forma atual de proteger branches) valem mesmo sem proteção clássica.
if bruto=$(api_json "repos/$repo/rules/branches/$padrao"); then
  regras=$(jq -c '[.[] | {tipo: .type, parametros: (.parameters // {})}]' <<<"$bruto")
else
  regras='"sem acesso"'
fi

commits=$(gh api "repos/$repo/commits?sha=$padrao&since=$desde&per_page=100" --paginate -q '.[].sha' 2>/dev/null)
sem_pr='[]'
for sha in $commits; do
  n=$(gh api "repos/$repo/commits/$sha/pulls" -q 'length' 2>/dev/null || echo 1)
  [ "$n" = "0" ] && sem_pr=$(jq -c --arg s "$sha" '. + [$s]' <<<"$sem_pr")
done

prs=$(gh pr list --repo "$repo" --state merged --search "merged:>=$desde" --limit 200 \
  --json number,title,author,baseRefName,headRefName,additions,deletions,reviewDecision,files,mergedBy,url 2>/dev/null || echo '[]')
alertas_prs=$(jq -c --arg gov "$governanca" --arg cc "$titulo_cc" '[.[] | {
  numero: .number, url: .url,
  sem_aprovacao: (.reviewDecision != "APPROVED"),
  autoaprovado: (.author.login == (.mergedBy.login // "")),
  titulo_fora_do_padrao: ((.title | test($cc)) | not),
  grande: ((.additions + .deletions) > 800),
  governanca: ([.files[]?.path | select(test($gov))] | length > 0)
} | select(.sem_aprovacao or .titulo_fora_do_padrao or .grande or .governanca)]' <<<"$prs")

abertos=$(gh pr list --repo "$repo" --state open --limit 100 \
  --json number,isDraft,updatedAt,reviewDecision,url 2>/dev/null || echo '[]')
ci_vermelho=$(gh run list --repo "$repo" --branch "$padrao" --status failure --limit 50 \
  --json databaseId,workflowName,createdAt,url 2>/dev/null || echo '[]')

contar() {
  local saida
  if saida=$(api_json "$1" --paginate --slurp); then
    jq '[.[] | length] | add // 0' <<<"$saida"
  else
    echo "sem acesso"
  fi
}

jq -n \
  --arg repo "$repo" --arg desde "$desde" --arg padrao "$padrao" \
  --argjson protecao "$protecao" --argjson regras "$regras" --argjson commits_sem_pr "$sem_pr" \
  --argjson prs_mesclados "$(jq 'length' <<<"$prs")" --argjson alertas_prs "$alertas_prs" \
  --argjson prs_abertos "$abertos" --argjson ci_vermelho "$ci_vermelho" \
  --arg dependabot "$(contar "repos/$repo/dependabot/alerts?state=open&per_page=100")" \
  --arg code_scanning "$(contar "repos/$repo/code-scanning/alerts?state=open&per_page=100")" \
  --arg secret_scanning "$(contar "repos/$repo/secret-scanning/alerts?state=open&per_page=100")" \
  '{repo:$repo, desde:$desde, branch_padrao:$padrao, protecao:$protecao, regras:$regras, commits_sem_pr:$commits_sem_pr,
    prs_mesclados:$prs_mesclados, alertas_prs:$alertas_prs, prs_abertos:$prs_abertos, ci_vermelho:$ci_vermelho,
    alertas_abertos:{dependabot:$dependabot, code_scanning:$code_scanning, secret_scanning:$secret_scanning}}'
