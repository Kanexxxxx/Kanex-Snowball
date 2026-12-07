package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func buildFixtureKit(t *testing.T) string {
	t.Helper()
	kit := t.TempDir()
	files := map[string]string{
		"AGENTE.md":                           "# AGENTE\n",
		"AGENTS.md":                           "# AGENTS\n",
		"ATIVAR.md":                           "# ATIVAR\n",
		"LICENSE":                             "MIT\n",
		"GOVERNANCE.md":                       "# GOV\n",
		".gitignore":                          ".agente-local/\n",
		"knowledge/indice.json":               `{"itens":[]}`,
		"recursos/indice.json":                `[{"nome":"multi-skill","categoria":"skill instalável","uso":"Skill multi-arquivo de animação 3d","fonte":"skills/multi-skill/SKILL.md","nivel_maturidade":2},{"nome":"revisor-teste","categoria":"agente por pacote","uso":"Especialista de revisão","fonte":"recursos/agentes/revisor-teste.md","nivel_maturidade":2}]`,
		"pacotes/descoberta.txt":              "multi-skill\n",
		"pacotes/agentes.json":                `{"descoberta":["revisor-teste"]}`,
		"skills/multi-skill/SKILL.md":         "# Multi Skill\n",
		"skills/multi-skill/LICENSE":          "MIT\n",
		"skills/multi-skill/references/a.md":  "ref-a\n",
		"skills/multi-skill/scripts/run.sh":   "echo ok\n",
		"recursos/agentes/revisor-teste.md":   "---\nname: revisor-teste\ndescription: Revisa entregas\n---\n\nCorpo do especialista.\n",
		"skills/sem-licenca/SKILL.md":         "# Incompleta\n",
	}
	for rel, content := range files {
		p := filepath.Join(kit, filepath.FromSlash(rel))
		if err := os.MkdirAll(filepath.Dir(p), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(p, []byte(content), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	return kit
}

func TestInitInstallVerifyRemoveRevertUpdate(t *testing.T) {
	kit := buildFixtureKit(t)
	cache := t.TempDir()
	proj := filepath.Join(t.TempDir(), "Projeto Áudio & Vídeo")
	src := newSource(kit, cache, "", false)

	// 1. Init materializa skill multi-arquivo + agente adaptado para codex (.toml)
	err := cmdInit(src, ParsedFlags{
		Values: map[string]string{"pasta": proj, "pack": "descoberta", "ambiente": "codex"},
		Bools:  map[string]bool{},
	})
	if err != nil {
		t.Fatalf("init falhou: %v", err)
	}
	for _, must := range []string{
		".projeto-diretor",
		"projeto.json",
		".agente-local/ativacao.json",
		".agents/skills/multi-skill/SKILL.md",
		".agents/skills/multi-skill/LICENSE",
		".agents/skills/multi-skill/references/a.md",
		".agents/skills/multi-skill/scripts/run.sh",
		".codex/agents/revisor-teste.toml",
	} {
		if _, err := os.Stat(filepath.Join(proj, filepath.FromSlash(must))); err != nil {
			t.Fatalf("esperado %s materializado: %v", must, err)
		}
	}
	tomlData, _ := os.ReadFile(filepath.Join(proj, ".codex/agents/revisor-teste.toml"))
	if !strings.Contains(string(tomlData), "developer_instructions =") {
		t.Fatalf("agente codex não adaptado corretamente: %s", string(tomlData))
	}

	// 2. Verify deve passar íntegro
	if err := cmdVerify(proj); err != nil {
		t.Fatalf("verify falhou em projeto íntegro: %v", err)
	}

	// 3. Skill sem LICENSE deve ser rejeitada
	if err := cmdInstall(src, ParsedFlags{
		Positional: []string{"skill", "sem-licenca"},
		Values:     map[string]string{"projeto": proj},
		Bools:      map[string]bool{},
	}); err == nil {
		t.Fatal("skill sem LICENSE deveria ser rejeitada")
	}

	// 4. Modificar arquivo instalado deve fazer verify falhar e remove proteger sem --forcar
	refFile := filepath.Join(proj, ".agents/skills/multi-skill/references/a.md")
	_ = os.WriteFile(refFile, []byte("editado pelo usuario\n"), 0o644)
	if err := cmdVerify(proj); err == nil {
		t.Fatal("verify deveria falhar após modificação local")
	}
	if err := cmdRemove(ParsedFlags{
		Positional: []string{"skill", "multi-skill"},
		Values:     map[string]string{"projeto": proj},
		Bools:      map[string]bool{},
	}); err == nil {
		t.Fatal("remove deveria preservar arquivo modificado sem --forcar")
	}

	// 5. Revert do recibo inicial remove agente intacto e preserva skill modificada
	recs, _ := loadAllReceipts(proj)
	if len(recs) != 1 {
		t.Fatalf("esperado 1 recibo, obtido %d", len(recs))
	}
	if err := cmdRevert(ParsedFlags{
		Positional: []string{recs[0].ID},
		Values:     map[string]string{"projeto": proj},
		Bools:      map[string]bool{},
	}); err != nil {
		t.Fatalf("revert falhou: %v", err)
	}
	if _, err := os.Stat(filepath.Join(proj, ".codex/agents/revisor-teste.toml")); !os.IsNotExist(err) {
		t.Fatal("agente intacto deveria ter sido removido pelo revert")
	}
	if _, err := os.Stat(refFile); err != nil {
		t.Fatal("skill modificada deveria ter sido preservada pelo revert")
	}

	// 6. Reinstala agente, altera origem e roda update --aplicar
	if err := cmdInstall(src, ParsedFlags{
		Positional: []string{"agent", "revisor-teste"},
		Values:     map[string]string{"projeto": proj},
		Bools:      map[string]bool{},
	}); err != nil {
		t.Fatalf("reinstalar agente falhou: %v", err)
	}
	_ = os.WriteFile(filepath.Join(kit, "recursos/agentes/revisor-teste.md"), []byte("---\nname: revisor-teste\ndescription: Revisa v2\n---\n\nCorpo atualizado v2.\n"), 0o644)
	src2 := newSource(kit, cache, "", false)
	if err := cmdUpdate(src2, ParsedFlags{
		Values: map[string]string{"projeto": proj},
		Bools:  map[string]bool{"aplicar": true},
	}); err != nil {
		t.Fatalf("update --aplicar falhou: %v", err)
	}
	updatedToml, _ := os.ReadFile(filepath.Join(proj, ".codex/agents/revisor-teste.toml"))
	if !strings.Contains(string(updatedToml), "Corpo atualizado v2") {
		t.Fatalf("update não atualizou agente intacto: %s", string(updatedToml))
	}
}

func TestRemoteIntegrityTamperingRejected(t *testing.T) {
	rev := strings.Repeat("a", 40)
	goodBytes := []byte("# Skill Oficial\n")
	goodSHA := gitBlobSHA1(goodBytes)

	tamper := false
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch {
		case strings.HasSuffix(r.URL.Path, "/git/trees/"+rev):
			resp := map[string]any{
				"truncated": false,
				"tree": []TreeEntry{
					{Path: "skills/ok/SKILL.md", Mode: "100644", Type: "blob", SHA: goodSHA, Size: int64(len(goodBytes))},
				},
			}
			_ = json.NewEncoder(w).Encode(resp)
		case strings.Contains(r.URL.Path, "/skills/ok/SKILL.md"):
			if tamper {
				_, _ = w.Write([]byte("# Skill ADULTERADA"))
			} else {
				_, _ = w.Write(goodBytes)
			}
		default:
			http.NotFound(w, r)
		}
	}))
	defer srv.Close()

	// 1. Blob adulterado deve ser rejeitado
	tamper = true
	srcBad := &Source{RepoAPI: srv.URL, RawBase: srv.URL, CacheDir: t.TempDir(), Revision: rev, Client: srv.Client()}
	if _, err := srcBad.ReadFile("skills/ok/SKILL.md"); err == nil {
		t.Fatal("blob com hash adulterado deveria ter falhado")
	}

	// 2. Blob íntegro deve passar e ir para o cache
	tamper = false
	cacheDir := t.TempDir()
	srcGood := &Source{RepoAPI: srv.URL, RawBase: srv.URL, CacheDir: cacheDir, Revision: rev, Client: srv.Client()}
	got, err := srcGood.ReadFile("skills/ok/SKILL.md")
	if err != nil || string(got) != string(goodBytes) {
		t.Fatalf("blob íntegro falhou: %v", err)
	}

	// 3. Em modo --offline deve ler diretamente do cache verificado
	srcOff := &Source{RepoAPI: srv.URL, RawBase: srv.URL, CacheDir: cacheDir, Revision: rev, Offline: true, Client: srv.Client()}
	gotOff, err := srcOff.ReadFile("skills/ok/SKILL.md")
	if err != nil || string(gotOff) != string(goodBytes) {
		t.Fatalf("leitura offline do cache falhou: %v", err)
	}
}
