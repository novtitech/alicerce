"""Garantias de segurança dos workflows (ADR 0005), checadas no YAML para não regredirem."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REVISAO_IA = RAIZ / ".github" / "workflows" / "reutilizavel-revisao-ia.yml"
MODELOS = RAIZ / "plugins" / "alicerce" / "modelos" / "github" / "workflows"


def passos_da_action(texto: str) -> list[str]:
    """Blocos de cada uso da claude-code-action (do `uses:` até o próximo passo ou job)."""
    blocos = re.split(r"\n\s*- (?:if|uses|name):", texto)
    return [b for b in blocos if "anthropics/claude-code-action@" in b]


class RevisaoIA(unittest.TestCase):
    def setUp(self):
        self.texto = REVISAO_IA.read_text(encoding="utf-8")
        self.passos = passos_da_action(self.texto)

    def test_dois_usos_da_action(self):
        self.assertEqual(len(self.passos), 2)

    def test_lista_de_ferramentas_e_barreira(self):
        # No modo auto (padrão da action) a allowlist não é lista fechada.
        for passo in self.passos:
            self.assertIn('"defaultMode":"default"', passo)
            self.assertNotIn("permission-mode auto", passo)
            self.assertNotIn("bypassPermissions", passo)

    def test_token_do_job_e_ambiente_limpo(self):
        for passo in self.passos:
            self.assertIn("github_token: ${{ github.token }}", passo)
            self.assertRegex(passo, r'CLAUDE_CODE_SUBPROCESS_ENV_SCRUB: "1"')
        self.assertIsNone(re.search(r"^\s+id-token:\s*write", self.texto, re.M))
        self.assertIsNone(re.search(r"^\s+contents:\s*write", self.texto, re.M))

    def test_nao_executa_codigo_do_pr(self):
        allowlists = re.findall(r'--allowedTools "([^"]+)"', self.texto)
        self.assertEqual(len(allowlists), 2)
        for lista in allowlists:
            regras = lista.split(",")
            self.assertNotIn("Read", regras, "Read sem caminho lê fora do workspace")
            for regra in regras:
                self.assertFalse(regra.startswith("Bash(git "), regra)
                self.assertFalse(regra.startswith("Bash(python"), regra)
                self.assertNotIn(".alicerce/alicerce.py", regra)
        self.assertIn("--body-file relatorio-revisao.md)", allowlists[0])
        self.assertNotIn("Bash(gh pr comment *)", allowlists[0])

    def test_pack_fora_do_workspace_e_sem_hooks(self):
        self.assertIn("--plugin-dir ${{ runner.temp }}/alicerce-ci/plugin", self.texto)
        self.assertNotIn("cp -rn", self.texto)
        self.assertNotIn("hooks", re.search(r"cp -r \"\$pack/agents\"[^\n]*", self.texto).group(0))

    def test_versao_do_pack_por_sha(self):
        self.assertIn("required: true", self.texto.split("versao_alicerce:")[1].split("repositorio_alicerce")[0])
        self.assertIn("[0-9a-f]{40}", self.texto)


class Modelos(unittest.TestCase):
    def test_alicerce_citado_por_sha(self):
        for arq in MODELOS.glob("*.yml"):
            texto = arq.read_text(encoding="utf-8")
            for ref in re.findall(r"novtitech/alicerce/[^\s@]+@(\S+)", texto):
                self.assertEqual(ref, "__ALICERCE_SHA__", f"{arq.name}: @{ref}")
            self.assertNotIn("id-token", texto) if arq.name != "scorecard.yml" else None


if __name__ == "__main__":
    unittest.main()
