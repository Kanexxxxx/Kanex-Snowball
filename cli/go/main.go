// Kanex Snowball — CLI nativo independente em Go (zero dependências externas, sem Python, sem Node, sem Git).
package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"sort"
	"strings"
	"time"
)

const (
	version  = "2.0.0"
	repoAPI  = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball"
	rawBase  = "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball"
	userUA   = "Kanex-Snowball-Go-CLI/2.0"
)

type Recurso struct {
	Nome            string `json:"nome"`
	Categoria       string `json:"categoria"`
	Uso             string `json:"uso"`
	Fonte           string `json:"fonte"`
	NivelMaturidade int    `json:"nivel_maturidade"`
}

func hasCmd(name string) bool {
	_, err := exec.LookPath(name)
	return err == nil
}

func httpGet(url string) ([]byte, error) {
	client := &http.Client{Timeout: 25 * time.Second}
	req, err := http.NewRequest("GET", url, nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("User-Agent", userUA)
	resp, err := client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		return nil, fmt.Errorf("HTTP %d ao consultar %s", resp.StatusCode, url)
	}
	return io.ReadAll(io.LimitReader(resp.Body, 4*1024*1024))
}

func latestSHA() (string, error) {
	data, err := httpGet(repoAPI + "/git/ref/heads/main")
	if err != nil {
		return "", err
	}
	var payload struct {
		Object struct {
			SHA string `json:"sha"`
		} `json:"object"`
	}
	if err := json.Unmarshal(data, &payload); err != nil {
		return "", err
	}
	return payload.Object.SHA, nil
}

func loadIndex() ([]Recurso, string, error) {
	local := filepath.Join("recursos", "indice.json")
	if b, err := os.ReadFile(local); err == nil {
		var list []Recurso
		if err := json.Unmarshal(b, &list); err == nil {
			return list, "local", nil
		}
	}
	sha, err := latestSHA()
	if err != nil {
		return nil, "", err
	}
	b, err := httpGet(fmt.Sprintf("%s/%s/recursos/indice.json", rawBase, sha))
	if err != nil {
		return nil, "", err
	}
	var list []Recurso
	if err := json.Unmarshal(b, &list); err != nil {
		return nil, "", err
	}
	return list, "github:" + sha[:12], nil
}

func cmdDoctor() {
	tools := []string{"git", "python", "python3", "node", "ffmpeg", "ffprobe", "blender", "ollama", "claude", "codex", "antigravity", "gemini", "gh"}
	found := map[string]bool{}
	for _, t := range tools {
		found[t] = hasCmd(t)
	}
	out := map[string]any{
		"cli":             "snowball-native-go",
		"versao":          version,
		"sistema":         runtime.GOOS,
		"arquitetura":     runtime.GOARCH,
		"cpu_logicas":     runtime.NumCPU(),
		"dependencias_os": "zero (binário nativo independente)",
		"ferramentas":     found,
	}
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	_ = enc.Encode(out)
}

func cmdSearch(query string) {
	list, src, err := loadIndex()
	if err != nil {
		fmt.Fprintf(os.Stderr, "Erro ao consultar catálogo: %v\n", err)
		os.Exit(1)
	}
	words := strings.Fields(strings.ToLower(query))
	type scored struct {
		score int
		item  Recurso
	}
	var hits []scored
	for _, it := range list {
		txt := strings.ToLower(it.Nome + " " + it.Categoria + " " + it.Uso)
		sc := 0
		for _, w := range words {
			if strings.Contains(strings.ToLower(it.Nome), w) {
				sc += 5
			} else if strings.Contains(txt, w) {
				sc += 2
			}
		}
		if sc > 0 {
			hits = append(hits, scored{score: sc + it.NivelMaturidade, item: it})
		}
	}
	sort.Slice(hits, func(i, j int) bool { return hits[i].score > hits[j].score })
	fmt.Printf("Resultados (%s):\n", src)
	limit := 10
	if len(hits) < limit {
		limit = len(hits)
	}
	for _, h := range hits[:limit] {
		fmt.Printf("- %s [%s · N%d]\n  %s\n  Fonte: %s\n", h.item.Nome, h.item.Categoria, h.item.NivelMaturidade, h.item.Uso, h.item.Fonte)
	}
}

func cmdInit(dir string) {
	if dir == "" {
		dir = "MeuProjeto"
	}
	abs, err := filepath.Abs(dir)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Caminho inválido: %v\n", err)
		os.Exit(1)
	}
	if _, err := os.Stat(abs); err == nil {
		fmt.Fprintf(os.Stderr, "A pasta '%s' já existe. Escolha uma pasta nova para preservar arquivos existentes.\n", abs)
		os.Exit(1)
	}
	for _, sub := range []string{".agente-local", ".agents/skills", ".agents/agents", ".claude/skills", ".claude/agents"} {
		if err := os.MkdirAll(filepath.Join(abs, sub), 0o755); err != nil {
			fmt.Fprintf(os.Stderr, "Erro criando pasta: %v\n", err)
			os.Exit(1)
		}
	}
	sha, err := latestSHA()
	if err != nil {
		sha = "offline"
	}
	_ = os.WriteFile(filepath.Join(abs, ".projeto-diretor"), []byte(""), 0o644)
	_ = os.WriteFile(filepath.Join(abs, "AGENTS.md"), []byte("# Kanex Snowball\n\nProjeto inicializado pelo CLI nativo independente `snowball`.\nLeia `PASSAGEM.md` e `.agente-local/ativacao.json`.\n"), 0o644)
	_ = os.WriteFile(filepath.Join(abs, "GEMINI.md"), []byte("# Kanex Snowball — Antigravity / Gemini\n\nLeia `AGENTS.md` e `PASSAGEM.md`. Skills em `.agents/skills/`.\n"), 0o644)
	_ = os.WriteFile(filepath.Join(abs, "CLAUDE.md"), []byte("# Kanex Snowball — Claude Code\n\nLeia `AGENTS.md` e `PASSAGEM.md`. Skills em `.claude/skills/`.\n"), 0o644)
	_ = os.WriteFile(filepath.Join(abs, "PASSAGEM.md"), []byte("# Passagem\n\n- Criado via: snowball Go CLI "+version+"\n- Próxima ação: definir objetivo e primeira prova verificável.\n"), 0o644)
	ativ, _ := json.MarshalIndent(map[string]any{
		"protocolo": 2, "ecossistema": "Kanex Snowball", "cli_runtime": "go-native " + version,
		"revisao": sha, "criado_em": time.Now().UTC().Format(time.RFC3339),
		"diagnostico": map[string]any{"sistema": runtime.GOOS, "arquitetura": runtime.GOARCH, "cpu_logicas": runtime.NumCPU()},
	}, "", "  ")
	_ = os.WriteFile(filepath.Join(abs, ".agente-local", "ativacao.json"), ativ, 0o644)
	fmt.Printf("Projeto Kanex Snowball criado em: %s\n", abs)
}

func main() {
	if len(os.Args) < 2 {
		fmt.Printf("Kanex Snowball CLI nativo v%s — Uso: snowball <init|doctor|search|help|version>\n", version)
		return
	}
	switch os.Args[1] {
	case "version", "-v", "--version":
		fmt.Printf("kanex-snowball %s (%s/%s)\n", version, runtime.GOOS, runtime.GOARCH)
	case "doctor":
		cmdDoctor()
	case "search":
		cmdSearch(strings.Join(os.Args[2:], " "))
	case "init":
		dir := ""
		if len(os.Args) >= 3 {
			dir = os.Args[2]
		}
		cmdInit(dir)
	default:
		fmt.Printf("Kanex Snowball CLI nativo v%s — Comandos: init [pasta], doctor, search <termo>, version\n", version)
	}
}
