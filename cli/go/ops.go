// Kanex Snowball — Operações unificadas (init, install, remove, revert, update, verify, adaptadores).
package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"time"
)

type EnvTarget struct {
	SkillsDir string
	AgentsDir string
	EntryFile string
	AgentExt  string
}

var envTargets = map[string]EnvTarget{
	"claude":      {SkillsDir: ".claude/skills", AgentsDir: ".claude/agents", EntryFile: "CLAUDE.md", AgentExt: ".md"},
	"codex":       {SkillsDir: ".agents/skills", AgentsDir: ".codex/agents", EntryFile: "AGENTS.md", AgentExt: ".toml"},
	"antigravity": {SkillsDir: ".agents/skills", AgentsDir: ".agents/agents", EntryFile: "AGENTS.md", AgentExt: ".md"},
	"gemini":      {SkillsDir: ".agents/skills", AgentsDir: ".gemini/agents", EntryFile: "GEMINI.md", AgentExt: ".md"},
	"portatil":    {SkillsDir: "capacidades/skills", AgentsDir: "capacidades/agentes", EntryFile: "AGENTE.md", AgentExt: ".md"},
}

type Receipt struct {
	ID       string                       `json:"id"`
	Recurso  string                       `json:"recurso"`
	Tipo     string                       `json:"tipo"`
	Revisao  string                       `json:"revisao"`
	Ambiente string                       `json:"ambiente"`
	CriadoEm string                       `json:"criado_em"`
	Arquivos map[string]map[string]string `json:"arquivos"`
}

func randomHex32() string {
	b := make([]byte, 16)
	_, _ = rand.Read(b)
	return hex.EncodeToString(b)
}

func isAllowedAdapterDir(rel string) bool {
	p := filepath.ToSlash(rel)
	parts := strings.Split(p, "/")
	if len(parts) < 3 {
		return false
	}
	prefix := parts[0] + "/" + parts[1]
	for _, t := range envTargets {
		if prefix == t.SkillsDir || prefix == t.AgentsDir {
			return true
		}
	}
	return false
}

func adaptAgent(raw []byte, ambiente, filename string) ([]byte, error) {
	text := strings.TrimPrefix(string(raw), "\uFEFF")
	if ambiente == "claude" || ambiente == "portatil" {
		return []byte(text), nil
	}
	parts := strings.SplitN(text, "---", 3)
	if len(parts) < 3 || strings.TrimSpace(parts[0]) != "" {
		return nil, fmt.Errorf("frontmatter inválido no especialista %s", filename)
	}
	meta := map[string]string{}
	for _, line := range strings.Split(strings.TrimSpace(parts[1]), "\n") {
		if idx := strings.Index(line, ": "); idx > 0 {
			meta[strings.TrimSpace(line[:idx])] = strings.TrimSpace(line[idx+2:])
		}
	}
	nome := meta["name"]
	desc := meta["description"]
	if nome == "" {
		nome = strings.TrimSuffix(filename, ".md")
	}
	nota := "\nDevolva relatório no chat quando escrever arquivos não estiver autorizado. O ambiente anfitrião decide ferramentas disponíveis, novas permissões e delegação."
	body := strings.TrimSpace(parts[2]) + nota
	jNome, _ := json.Marshal(nome)
	jDesc, _ := json.Marshal(desc)
	jBody, _ := json.Marshal(body)

	switch ambiente {
	case "codex":
		return []byte(fmt.Sprintf("name = %s\ndescription = %s\ndeveloper_instructions = %s\n", jNome, jDesc, jBody)), nil
	case "gemini":
		return []byte(fmt.Sprintf("---\nname: %s\ndescription: %s\nkind: local\ntools: [read_file, grep_search, glob]\n---\n\n%s\n", nome, jDesc, body)), nil
	case "antigravity":
		return []byte(fmt.Sprintf("---\nname: %s\ndescription: %s\nmainAgent: false\nsubagent: true\ncommandExecutionPolicy: off\ntools: [read_file]\n---\n\n%s\n", nome, jDesc, body)), nil
	default:
		return []byte(text), nil
	}
}

func readProjectEnv(projectDir string) (string, error) {
	if _, err := os.Stat(filepath.Join(projectDir, ".projeto-diretor")); err != nil {
		return "", fmt.Errorf("'%s' não é um projeto Kanex Snowball (ausência de .projeto-diretor)", projectDir)
	}
	manifest := filepath.Join(projectDir, "projeto.json")
	if b, err := os.ReadFile(manifest); err == nil {
		var m map[string]any
		if json.Unmarshal(b, &m) == nil {
			if amb, ok := m["ambiente"].(string); ok && amb != "" {
				if _, valid := envTargets[amb]; !valid {
					return "", fmt.Errorf("ambiente não reconhecido em projeto.json: %s", amb)
				}
				return amb, nil
			}
		}
	}
	return "claude", nil
}

func resolvePackMembers(src *Source, pack string) ([]string, []string, error) {
	if !reNome.MatchString(pack) {
		return nil, nil, fmt.Errorf("nome de pacote inválido: %s", pack)
	}
	rawTxt, err := src.ReadFile("pacotes/" + pack + ".txt")
	if err != nil {
		return nil, nil, fmt.Errorf("pacote indisponível: %s (%v)", pack, err)
	}
	var skills []string
	for _, line := range strings.Split(strings.TrimPrefix(string(rawTxt), "\uFEFF"), "\n") {
		s := strings.TrimSpace(line)
		if s == "" || strings.HasPrefix(s, "#") {
			continue
		}
		if !reNome.MatchString(s) {
			return nil, nil, fmt.Errorf("nome de skill inválido no pacote %s: %s", pack, s)
		}
		skills = append(skills, s)
	}
	var agents []string
	if rawMap, err := src.ReadFile("pacotes/agentes.json"); err == nil {
		var mapa map[string][]string
		if err := json.Unmarshal(rawMap, &mapa); err != nil {
			return nil, nil, fmt.Errorf("pacotes/agentes.json inválido: %v", err)
		}
		for _, a := range mapa[pack] {
			if !reNome.MatchString(a) {
				return nil, nil, fmt.Errorf("nome de especialista inválido no pacote %s: %s", pack, a)
			}
			agents = append(agents, a)
		}
	}
	return skills, agents, nil
}

// collectSkillFiles garante skill completa (SKILL.md + LICENSE + referências + scripts).
func collectSkillFiles(src *Source, name string) (map[string][]byte, error) {
	if !reNome.MatchString(name) {
		return nil, fmt.Errorf("nome de skill inválido: %s", name)
	}
	prefix := "skills/" + name + "/"
	paths, err := src.ListPrefix(prefix)
	if err != nil {
		return nil, err
	}
	if len(paths) == 0 {
		return nil, fmt.Errorf("skill não encontrada: %s", name)
	}
	hasSkill, hasLicense := false, false
	files := map[string][]byte{}
	for _, p := range paths {
		rel := strings.TrimPrefix(p, prefix)
		if rel == "SKILL.md" {
			hasSkill = true
		}
		if rel == "LICENSE" || rel == "LICENSE.txt" || rel == "LICENSE.md" {
			hasLicense = true
		}
		data, err := src.ReadFile(p)
		if err != nil {
			return nil, err
		}
		files[rel] = data
	}
	if !hasSkill || !hasLicense {
		return nil, fmt.Errorf("skill incompleta (%s): exige SKILL.md e LICENSE", name)
	}
	return files, nil
}

func collectAgentFile(src *Source, name, ambiente string) ([]byte, string, error) {
	if !reNome.MatchString(name) {
		return nil, "", fmt.Errorf("nome de especialista inválido: %s", name)
	}
	raw, err := src.ReadFile("recursos/agentes/" + name + ".md")
	if err != nil {
		return nil, "", fmt.Errorf("especialista indisponível: %s (%v)", name, err)
	}
	adapted, err := adaptAgent(raw, ambiente, name+".md")
	if err != nil {
		return nil, "", err
	}
	t := envTargets[ambiente]
	return adapted, t.AgentsDir + "/" + name + t.AgentExt, nil
}

func hashTargetTree(root, relResource string) (map[string]string, error) {
	full := filepath.Join(root, filepath.FromSlash(relResource))
	if err := rejectSymlinkChain(root, full); err != nil {
		return nil, err
	}
	fi, err := os.Lstat(full)
	if err != nil {
		return nil, err
	}
	out := map[string]string{}
	if !fi.IsDir() {
		b, err := os.ReadFile(full)
		if err != nil {
			return nil, err
		}
		out["."] = bytesSHA256(b)
		return out, nil
	}
	err = filepath.WalkDir(full, func(p string, d fs.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if d.Type()&os.ModeSymlink != 0 {
			return fmt.Errorf("link simbólico detectado em %s", p)
		}
		if d.IsDir() {
			return nil
		}
		rel, err := filepath.Rel(full, p)
		if err != nil {
			return err
		}
		b, err := os.ReadFile(p)
		if err != nil {
			return err
		}
		out[filepath.ToSlash(rel)] = bytesSHA256(b)
		return nil
	})
	return out, err
}

func equalHashMaps(a, b map[string]string) bool {
	if len(a) != len(b) {
		return false
	}
	for k, v := range a {
		if b[k] != v {
			return false
		}
	}
	return true
}

func materializeResources(src *Source, projectDir, ambiente, kind, name string, simular, forceOverwrite bool) (*Receipt, int, error) {
	t, ok := envTargets[ambiente]
	if !ok {
		return nil, 0, fmt.Errorf("ambiente inválido: %s", ambiente)
	}
	var skills, agents []string
	var err error
	switch kind {
	case "skill":
		skills = []string{name}
	case "agent":
		agents = []string{name}
	case "pack":
		skills, agents, err = resolvePackMembers(src, name)
		if err != nil {
			return nil, 0, err
		}
	default:
		return nil, 0, fmt.Errorf("tipo inválido (use skill, agent ou pack): %s", kind)
	}

	rev, err := src.ResolveRevision()
	if err != nil {
		return nil, 0, err
	}

	// 1. Prepara e valida TODOS os arquivos antes de gravar qualquer coisa no projeto.
	type plannedItem struct {
		relKey string
		isDir  bool
		files  map[string][]byte // relativo à raiz do recurso ("." para arquivo único)
	}
	var plan []plannedItem
	for _, sk := range skills {
		files, err := collectSkillFiles(src, sk)
		if err != nil {
			return nil, 0, err
		}
		plan = append(plan, plannedItem{
			relKey: t.SkillsDir + "/" + sk,
			isDir:  true,
			files:  files,
		})
	}
	for _, ag := range agents {
		body, relDest, err := collectAgentFile(src, ag, ambiente)
		if err != nil {
			return nil, 0, err
		}
		plan = append(plan, plannedItem{
			relKey: relDest,
			isDir:  false,
			files:  map[string][]byte{".": body},
		})
	}

	rec := &Receipt{
		ID:       randomHex32(),
		Recurso:  name,
		Tipo:     kind,
		Revisao:  rev,
		Ambiente: ambiente,
		CriadoEm: time.Now().UTC().Format(time.RFC3339),
		Arquivos: map[string]map[string]string{},
	}

	installedCount := 0
	for _, item := range plan {
		target := filepath.Join(projectDir, filepath.FromSlash(item.relKey))
		if err := rejectSymlinkChain(projectDir, target); err != nil {
			return nil, 0, err
		}
		_, statErr := os.Lstat(target)
		exists := statErr == nil
		if simular || (exists && !forceOverwrite) {
			status := "Planejado"
			if exists {
				status = "Existente"
			}
			fmt.Printf("%s: %s (%d arquivo(s))\n", status, item.relKey, len(item.files))
			continue
		}
		if err := os.MkdirAll(filepath.Dir(target), 0o755); err != nil {
			return nil, 0, err
		}
		hashes := map[string]string{}
		if item.isDir {
			stageDir, err := os.MkdirTemp(filepath.Dir(target), ".snowball-stage-*")
			if err != nil {
				return nil, 0, err
			}
			cleanup := true
			defer func(d string) {
				if cleanup {
					_ = os.RemoveAll(d)
				}
			}(stageDir)
			for relFile, data := range item.files {
				if err := validateRelPosix(relFile); err != nil {
					return nil, 0, err
				}
				destFile := filepath.Join(stageDir, filepath.FromSlash(relFile))
				if err := ensureInside(stageDir, destFile); err != nil {
					return nil, 0, err
				}
				if err := os.MkdirAll(filepath.Dir(destFile), 0o755); err != nil {
					return nil, 0, err
				}
				if err := os.WriteFile(destFile, data, 0o644); err != nil {
					return nil, 0, err
				}
				hashes[relFile] = bytesSHA256(data)
			}
			if exists && forceOverwrite {
				_ = os.RemoveAll(target)
			}
			if err := os.Rename(stageDir, target); err != nil {
				return nil, 0, err
			}
			cleanup = false
		} else {
			data := item.files["."]
			if err := writeFileAtomic(target, data, 0o644); err != nil {
				return nil, 0, err
			}
			hashes["."] = bytesSHA256(data)
		}
		rec.Arquivos[item.relKey] = hashes
		installedCount++
		fmt.Printf("Instalado: %s (%d arquivo(s))\n", item.relKey, len(hashes))
	}

	if !simular && installedCount > 0 {
		recPath := filepath.Join(projectDir, ".agente-local", "instalacoes", rec.ID+".json")
		rawRec, _ := json.MarshalIndent(rec, "", "  ")
		if err := writeFileAtomic(recPath, append(rawRec, '\n'), 0o644); err != nil {
			return nil, 0, err
		}
	}
	return rec, installedCount, nil
}

func loadAllReceipts(projectDir string) ([]Receipt, error) {
	recDir := filepath.Join(projectDir, ".agente-local", "instalacoes")
	entries, err := os.ReadDir(recDir)
	if err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return nil, nil
		}
		return nil, err
	}
	var out []Receipt
	for _, e := range entries {
		if e.IsDir() || !strings.HasSuffix(e.Name(), ".json") {
			continue
		}
		p := filepath.Join(recDir, e.Name())
		b, err := os.ReadFile(p)
		if err != nil {
			return nil, err
		}
		var r Receipt
		if err := json.Unmarshal(b, &r); err != nil {
			return nil, fmt.Errorf("recibo corrompido %s: %v", e.Name(), err)
		}
		if r.ID == "" {
			r.ID = strings.TrimSuffix(e.Name(), ".json")
		}
		out = append(out, r)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].CriadoEm < out[j].CriadoEm })
	return out, nil
}
