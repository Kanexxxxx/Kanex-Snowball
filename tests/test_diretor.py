import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import assinatura, avaliacao, conhecimento, diretor
from core.evidencias import impressao
from setup.biblioteca import busca_ordenada


class DiretorTest(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name).resolve()
        (self.raiz / ".projeto-diretor").touch()
        (self.raiz / "prova.md").write_text("Problema observado no ambiente de teste.", encoding="utf-8")

    def registrar(self, etapa, estado="concluido", responsavel="diretor", **kwargs):
        return diretor.registrar(
            self.raiz,
            etapa,
            estado,
            "Evidência local",
            ["prova.md"] if estado == "concluido" else [],
            responsavel,
            **kwargs,
        )

    def _avancar_ate_revisao(self):
        for etapa in list(diretor.ETAPAS)[:8]:
            self.registrar(etapa, responsavel="revisor" if etapa == "revisao-especializada" else "diretor")

    def test_retomada_e_invalidacao_por_mudanca(self):
        with self.assertRaisesRegex(ValueError, "Pré-condição"):
            self.registrar("viabilidade")
        self.registrar("descoberta")
        self.registrar("viabilidade")
        self.assertEqual(diretor.estado(self.raiz)["viabilidade"]["estado"], "concluido")
        (self.raiz / "prova.md").write_text("Novo objetivo.", encoding="utf-8")
        self.assertEqual(diretor.estado(self.raiz)["descoberta"]["estado"], "revalidar")
        self.assertEqual(diretor.estado(self.raiz)["viabilidade"]["estado"], "revalidar")
        self.registrar("descoberta")
        self.registrar("viabilidade")
        self.assertEqual(diretor.estado(self.raiz)["viabilidade"]["estado"], "concluido")

    def test_json_local_sem_verificacao_e_declarado_nao_autenticado_mesmo_com_campo_falso(self):
        self._avancar_ate_revisao()
        with self.assertRaisesRegex(ValueError, "humana"):
            self.registrar("aprovacao-humana")
        with self.assertRaisesRegex(ValueError, "comprovante-humano"):
            self.registrar("aprovacao-humana", responsavel="humano")

        comp_path = self.raiz / ".agente-local/aprovacao-humana.json"
        comp_path.parent.mkdir(parents=True, exist_ok=True)
        # Mesmo se um agente injetar "assinatura_externa": "falsa", NÃO pode ser aceita como autenticada!
        comp_path.write_text(json.dumps({
            "aprovador": "Kanex",
            "decisao": "aprovado",
            "origem_interacao": "revisao-local",
            "artefato_sha256": impressao(self.raiz / "prova.md"),
            "assinatura_externa": "texto-inventado-sem-criptografia",
        }), encoding="utf-8")

        # Em modo estrito, deve ser bloqueada
        with self.assertRaisesRegex(ValueError, "Modo estrito"):
            self.registrar(
                "aprovacao-humana",
                responsavel="humano",
                comprovante_humano=".agente-local/aprovacao-humana.json",
                exigir_autenticacao=True,
            )

        # Em modo não-estrito, deve ser rotulada honestamente como declarada e não autenticada
        ev = self.registrar(
            "aprovacao-humana",
            responsavel="humano",
            comprovante_humano=".agente-local/aprovacao-humana.json",
        )
        self.assertEqual(ev["nivel_verificacao"], "aprovacao_declarada_nao_autenticada")
        self.assertFalse(ev["comprovante_humano"]["autenticacao_criptografica"])
        self.assertFalse(ev["comprovante_humano"]["autenticada_externamente"])
        self.assertIn("NÃO comprova identidade humana", ev["comprovante_humano"]["aviso_seguranca"])

    @unittest.skipUnless(assinatura.localizar_ssh_keygen(), "OpenSSH ssh-keygen indisponível")
    def test_assinatura_criptografica_ssh_real_e_separacao_permissoes(self):
        self._avancar_ate_revisao()
        keygen = assinatura.localizar_ssh_keygen()
        with tempfile.TemporaryDirectory() as ext_dir:
            ext = Path(ext_dir)
            priv = ext / "fundador_ed25519"
            subprocess.run([keygen, "-t", "ed25519", "-N", "", "-f", str(priv)], check=True, capture_output=True)
            pub_text = (ext / "fundador_ed25519.pub").read_text(encoding="utf-8").strip()
            allowed = ext / "allowed_signers"
            allowed.write_text(f"Kanex {pub_text}\n", encoding="utf-8")

            comp_path = self.raiz / ".agente-local/aprovacao.json"
            comp_path.parent.mkdir(parents=True, exist_ok=True)
            comp_path.write_text(json.dumps({
                "aprovador": "Kanex",
                "decisao": "aprovado",
                "origem_interacao": "chave-ssh-fundador",
                "artefato_sha256": impressao(self.raiz / "prova.md"),
            }, indent=2), encoding="utf-8")

            subprocess.run(
                [keygen, "-Y", "sign", "-f", str(priv), "-n", assinatura.NAMESPACE_PADRAO, str(comp_path)],
                check=True,
                capture_output=True,
            )
            sig_path = Path(str(comp_path) + ".sig")
            self.assertTrue(sig_path.is_file())

            # Uma chave fora do projeto continua sob controle de quem a criou.
            with self.assertRaisesRegex(ValueError, "Modo estrito"):
                self.registrar("aprovacao-humana", responsavel="humano",
                               comprovante_humano=".agente-local/aprovacao.json",
                               assinatura_ssh=str(sig_path), chaves_autorizadas=str(allowed),
                               exigir_autenticacao=True)
            politica = patch.object(assinatura, "POLITICA_CHAVES", allowed)
            acesso = patch.object(assinatura.os, "access", return_value=False)
            politica.start()
            acesso.start()
            self.addCleanup(politica.stop)
            self.addCleanup(acesso.stop)
            ev = self.registrar(
                "aprovacao-humana",
                responsavel="humano",
                comprovante_humano=".agente-local/aprovacao.json",
                assinatura_ssh=str(sig_path),
                chaves_autorizadas=str(allowed),
                exigir_autenticacao=True,
            )
            self.assertEqual(ev["nivel_verificacao"], "aprovacao_criptografica_verificada")
            self.assertTrue(ev["comprovante_humano"]["autenticacao_criptografica"])
            self.assertTrue(ev["comprovante_humano"]["autenticada_externamente"])
            self.assertTrue(ev["comprovante_humano"]["verificacao_ssh"]["separacao_permissoes"])

            # 2. Adulterar 1 byte no comprovante deve invalidar assinatura real
            comp_path.write_text(comp_path.read_text(encoding="utf-8") + " ", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "rejeitada"):
                self.registrar(
                    "aprovacao-humana",
                    responsavel="humano",
                    comprovante_humano=".agente-local/aprovacao.json",
                    assinatura_ssh=str(sig_path),
                    chaves_autorizadas=str(allowed),
                    exigir_autenticacao=True,
                )

    def test_confirmacao_externa_github_rejeita_bot_e_aceita_owner(self):
        self._avancar_ate_revisao()
        sha = impressao(self.raiz / "prova.md")
        payload_reviews = []

        head = "a" * 40

        def github(req, timeout):
            self.assertTrue(req.full_url.startswith("https://api.github.com/repos/Kanexxxxx/Kanex-Snowball/"))
            data = payload_reviews if "/reviews?" in req.full_url else {"head": {"sha": head}}
            return io.BytesIO(json.dumps(data).encode())

        # 1. Revisão de Bot deve ser rejeitada
        payload_reviews[:] = [{
            "id": 1, "state": "APPROVED", "commit_id": head, "author_association": "OWNER",
            "user": {"login": "bot-falso", "type": "Bot"},
            "body": f"Aprovado sha={sha}", "submitted_at": "2026-12-07T00:00:00Z",
        }]
        with patch.object(assinatura.urllib.request, "urlopen", github):
            with self.assertRaisesRegex(ValueError, "Nenhuma revisão APPROVED"):
                self.registrar(
                    "aprovacao-humana",
                    responsavel="humano",
                    confirmacao_github="Kanexxxxx/Kanex-Snowball#9",
                    exigir_autenticacao=True,
                )

        # 2. Revisão real de OWNER humano com SHA-256 exato é autenticada externamente
        payload_reviews[:] = [{
            "id": 2, "state": "APPROVED", "commit_id": head, "author_association": "OWNER",
            "user": {"login": "Kanexxxxx", "type": "User"},
            "body": f"Revisão visual e técnica aprovada para artefato {sha}.",
            "submitted_at": "2026-12-07T19:00:00Z",
        }]
        with patch.object(assinatura.urllib.request, "urlopen", github):
            ev = self.registrar(
                "aprovacao-humana",
                responsavel="humano",
                confirmacao_github="Kanexxxxx/Kanex-Snowball#9",
                exigir_autenticacao=True,
            )
        self.assertEqual(ev["nivel_verificacao"], "aprovacao_externa_github_verificada")
        self.assertTrue(ev["comprovante_humano"]["autenticada_externamente"])
        self.assertEqual(ev["comprovante_humano"]["aprovador"], "Kanexxxxx")

        with patch.object(assinatura.urllib.request, "urlopen", github):
            with self.assertRaisesRegex(ValueError, "oficial"):
                assinatura.verificar_confirmacao_github("outro/repo#1", sha)
            payload_reviews[0]["commit_id"] = "b" * 40
            with self.assertRaisesRegex(ValueError, "Nenhuma revisão"):
                assinatura.verificar_confirmacao_github("Kanexxxxx/Kanex-Snowball#9", sha)
            payload_reviews[0]["commit_id"] = head
            payload_reviews.append(dict(payload_reviews[0], state="CHANGES_REQUESTED"))
            with self.assertRaisesRegex(ValueError, "Nenhuma revisão"):
                assinatura.verificar_confirmacao_github("Kanexxxxx/Kanex-Snowball#9", sha)

    def test_avaliacao_8_dimensoes_bloqueia_falhas_criticas(self):
        dims = {k: {"nota": 9.0, "evidencias": ["teste-real"]} for k in avaliacao.PESOS_DIMENSOES}
        res_ok = avaliacao.avaliar_qualidade(dims, bloqueios_ativos=[], avaliacao_visual_fundador="pendente")
        self.assertEqual(res_ok["estado"], "aguardando_avaliacao_do_fundador")
        self.assertEqual(res_ok["nota_ponderada"], 9.0)
        res_bloq = avaliacao.avaliar_qualidade(dims, bloqueios_ativos=["aprovacao_humana_simulada"])
        self.assertEqual(res_bloq["estado"], "bloqueado")
        self.assertFalse(res_bloq["aprovavel_tecnicamente"])

    def test_prova_fora_da_raiz_e_rejeitada(self):
        with self.assertRaises(ValueError):
            diretor.registrar(self.raiz, "descoberta", "concluido", "Conteúdo privado", ["../prova.md"], "diretor")

    def test_diario_aceita_caminho_alternativo_da_mesma_pasta(self):
        subpasta = self.raiz / "subpasta"
        subpasta.mkdir()
        mesma_raiz = subpasta / ".."
        diretor.registrar(mesma_raiz, "descoberta", "concluido", "Evidência local", ["prova.md"], "diretor")
        self.assertEqual(diretor.estado(mesma_raiz)["descoberta"]["estado"], "concluido")

    def test_contribuicao_exige_consentimento_e_ausencia_de_dados_privados(self):
        proposta = self.raiz / "proposta.json"
        dados = dict.fromkeys(conhecimento.CAMPOS_PUBLICOS, "Exemplo sintético de teste.")
        dados["consentimento_para_propor"] = False
        proposta.write_text(json.dumps(dados), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Autorize"):
            conhecimento.preparar_para_revisao(self.raiz, proposta.name)
        dados["consentimento_para_propor"] = True
        dados["contexto"] = "Pessoa sintética, contato " + "teste@" + "example.invalid."
        proposta.write_text(json.dumps(dados), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "sanitizado"):
            conhecimento.preparar_para_revisao(self.raiz, proposta.name)
        dados["contexto"] = "Exemplo com dados fictícios de um livro local."
        proposta.write_text(json.dumps(dados), encoding="utf-8")
        ident = conhecimento.preparar_para_revisao(self.raiz, proposta.name)
        quarentena = self.raiz / ".agente-local/contribuicoes-em-revisao" / (ident + ".json")
        self.assertEqual(json.loads(quarentena.read_text(encoding="utf-8"))["estado"], "aguarda-revisao")

    def test_busca_cobre_equivalencias_no_catalogo_real(self):
        raiz = Path(__file__).resolve().parents[1]
        dados = json.loads((raiz / "recursos/indice.json").read_text(encoding="utf-8"))
        consultas = {
            "sincronizar legenda e locução": "qa-narracao-sync",
            "pagamento com gateway": "Mercado Pago",
            "jogo roblox": "Roblox Studio",
        }
        for pergunta, esperado in consultas.items():
            with self.subTest(pergunta=pergunta):
                self.assertIn(esperado, {item["nome"] for item, _ in busca_ordenada(dados, pergunta, 6)})


if __name__ == "__main__":
    unittest.main()
