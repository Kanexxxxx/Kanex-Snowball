// Kanex Snowball — CLI nativo canônico em Go (zero dependências externas).
// Comandos unificados: init, install, remove, revert, update, verify, search, info, list, status, resume, doctor, cache, contribute, version, help.
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"time"
)

var version = "2.2.0"

const userUA = "Kanex-Snowball-CLI/2.1"

type Recurso struct {
	Nome            string `json:"nome"`
	Categoria       string `json:"categoria"`
	Uso             string `json:"uso"`
	Fonte           string `json:"fonte"`
	NivelMaturidade int    `json:"nivel_maturidade"`
	Instalar        string `json:"instalar,omitempty"`
	Referencia      bool   `json:"referencia,omitempty"`
}

// loadExternalCatalog lê recursos/catalogo-externo.json (ferramentas e modelos de terceiros).
// É opcional: revisões antigas não têm o arquivo, e a busca segue só com o índice.
func loadExternalCatalog(src *Source) []Recurso {
	var all []Recurso
	// recursos/acervo.json guarda as skills trazidas em lote, fora do índice para ele continuar leve.
	for _, rel := range []string{"recursos/catalogo-externo.json", "recursos/acervo.json"} {
		b, err := src.ReadFile(rel)
		if err != nil {
			continue
		}
		var list []Recurso
		if json.Unmarshal(b, &list) == nil {
			all = append(all, list...)
		}
	}
	return all
}

var stopwords = map[string]bool{
	"de": true, "da": true, "do": true, "das": true, "dos": true, "em": true, "no": true, "na": true,
	"nos": true, "nas": true, "um": true, "uma": true, "com": true, "para": true, "pra": true,
	"por": true, "que": true, "como": true, "quero": true, "preciso": true, "meu": true,
	"minha": true, "o": true, "a": true, "os": true, "as": true, "e": true, "ou": true, "se": true,
	"eu": true, "ela": true, "ele": true, "sem": true, "so": true, "nao": true, "tenho": true,
	"ter": true, "posso": true, "depois": true, "antes": true, "ja": true, "mais": true,
	"muito": true, "isso": true, "esse": true, "essa": true, "quando": true, "onde": true,
	"qual": true, "ao": true, "aos": true, "the": true, "and": true, "for": true, "to": true,
	"of": true, "my": true,
}

const urlRepositorio = "https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/"

// Intencao vem de recursos/intencoes.json: pontos de partida para buscas em linguagem do dia a dia.
type Intencao struct {
	ID       string     `json:"id"`
	Titulo   string     `json:"titulo"`
	Quando   [][]string `json:"quando"`
	Guia     string     `json:"guia"`
	Buscar   []string   `json:"buscar"`
	Rebaixar []string   `json:"rebaixar"`
}

func textoDeBusca(s string) string {
	return " " + strings.Join(strings.FieldsFunc(foldASCII(s), func(r rune) bool {
		return !((r >= 'a' && r <= 'z') || (r >= '0' && r <= '9'))
	}), " ") + " "
}

// intencoesDaBusca segue snowball_cli/motor.py: cada grupo precisa de um termo no começo de uma palavra.
func intencoesDaBusca(query string, src *Source) []Intencao {
	b, err := src.ReadFile("recursos/intencoes.json")
	if err != nil {
		return nil
	}
	var dados struct {
		Intencoes []Intencao `json:"intencoes"`
	}
	if json.Unmarshal(b, &dados) != nil {
		return nil
	}
	q := textoDeBusca(query)
	var achadas []Intencao
	for _, it := range dados.Intencoes {
		ok := true
		for _, grupo := range it.Quando {
			algum := false
			for _, t := range grupo {
				if strings.Contains(q, " "+foldASCII(t)) {
					algum = true
					break
				}
			}
			if !algum {
				ok = false
				break
			}
		}
		if ok {
			achadas = append(achadas, it)
		}
	}
	return achadas
}

func pontuar(base, extras, rebaixar []string, nome, categoria, uso string) float64 {
	nNome, nCat, nUso := foldASCII(nome), foldASCII(categoria), foldASCII(uso)
	tudo := nNome + " " + nCat + " " + nUso
	sc := 0.0
	cobertas := 0
	for _, w := range base {
		achou := false
		if strings.Contains(nNome, w) {
			sc += 5
			achou = true
		}
		if strings.Contains(nCat, w) {
			sc += 3
			achou = true
		}
		if strings.Contains(nUso, w) {
			sc += 2
			achou = true
		}
		if achou {
			cobertas++
		}
	}
	for _, s := range extras {
		if strings.Contains(tudo, s) {
			sc += 1.2
		}
	}
	if len(base) > 0 {
		sc *= 0.5 + float64(cobertas)/float64(len(base))
	}
	for _, r := range rebaixar {
		if strings.Contains(tudo, foldASCII(r)) {
			sc *= 0.3
			break
		}
	}
	return sc
}

var sinonimos = map[string][]string{
	"voz":       {"narracao", "tts", "audio", "fala", "locucao", "kokoro", "elevenlabs"},
	"legenda":   {"legendas", "srt", "transcricao", "whisper", "sincronia"},
	"video":     {"clipe", "montagem", "edicao", "ffmpeg", "shorts", "piloto"},
	"animacao":  {"animar", "motion", "personagem", "3d", "blender", "rossark", "hyperframes"},
	"site":      {"web", "frontend", "landing", "pagina", "html", "interface", "ui", "ux", "design"},
	"jogo":      {"jogos", "game", "godot", "roblox", "mecanica", "prototipo", "3d"},
	"pagamento": {"checkout", "pix", "stripe", "asaas", "sandbox", "cobranca"},
	"seguranca": {"licenca", "privacidade", "auditoria", "quarentena", "governanca"},
}

func foldASCII(s string) string {
	r := strings.NewReplacer(
		"á", "a", "à", "a", "â", "a", "ã", "a", "ä", "a",
		"é", "e", "è", "e", "ê", "e", "ë", "e",
		"í", "i", "ì", "i", "î", "i", "ï", "i",
		"ó", "o", "ò", "o", "ô", "o", "õ", "o", "ö", "o",
		"ú", "u", "ù", "u", "û", "u", "ü", "u",
		"ç", "c", "ñ", "n",
	)
	return r.Replace(strings.ToLower(s))
}

func tokenize(s string) []string {
	clean := foldASCII(s)
	var out []string
	seen := map[string]bool{}
	cur := strings.Builder{}
	flush := func() {
		w := cur.String()
		cur.Reset()
		if len(w) >= 2 && !stopwords[w] && !seen[w] {
			seen[w] = true
			out = append(out, w)
		}
	}
	for _, ch := range clean {
		if (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9') {
			cur.WriteRune(ch)
		} else {
			flush()
		}
	}
	flush()
	return out
}

func expandSynonyms(words []string) []string {
	base := map[string]bool{}
	for _, w := range words {
		base[w] = true
	}
	extra := map[string]bool{}
	for _, w := range words {
		if arr, ok := sinonimos[w]; ok {
			for _, x := range arr {
				if !base[x] {
					extra[x] = true
				}
			}
		}
		for k, arr := range sinonimos {
			for _, x := range arr {
				if x == w && !base[k] {
					extra[k] = true
				}
			}
		}
	}
	var res []string
	for k := range extra {
		res = append(res, k)
	}
	return res
}

type ParsedFlags struct {
	Positional []string
	Values     map[string]string
	Bools      map[string]bool
}

func parseArgs(args []string, valueFlags map[string]bool) ParsedFlags {
	pf := ParsedFlags{Values: map[string]string{}, Bools: map[string]bool{}}
	for i := 0; i < len(args); i++ {
		a := args[i]
		if strings.HasPrefix(a, "--") {
			key := a[2:]
			if eq := strings.Index(key, "="); eq > 0 {
				pf.Values[key[:eq]] = key[eq+1:]
				continue
			}
			if valueFlags[key] && i+1 < len(args) {
				i++
				pf.Values[key] = args[i]
			} else {
				pf.Bools[key] = true
			}
		} else {
			pf.Positional = append(pf.Positional, a)
		}
	}
	return pf
}

func hasCmd(name string) bool {
	_, err := exec.LookPath(name)
	return err == nil
}

func loadCatalogIndex(src *Source) ([]Recurso, string, error) {
	rev, err := src.ResolveRevision()
	if err != nil {
		return nil, "", err
	}
	b, err := src.ReadFile("recursos/indice.json")
	if err != nil {
		return nil, "", err
	}
	var list []Recurso
	if err := json.Unmarshal(b, &list); err != nil {
		return nil, "", err
	}
	label := rev
	if len(label) > 12 {
		label = label[:12]
	}
	return list, label, nil
}

func cmdDoctor(src *Source, asJSON bool) {
	tools := []string{"git", "python", "python3", "node", "ffmpeg", "ffprobe", "blender", "ollama", "claude", "codex", "antigravity", "gemini", "gh", "ssh-keygen"}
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
		"cache_dir":       src.CacheDir,
		"dependencias_os": "zero (binário nativo independente)",
		"ferramentas":     found,
		"aviso":           "Detecção de executáveis no PATH não comprova integração nativa de cada assistente.",
	}
	if !asJSON {
		printDoctorHuman(found)
		return
	}
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	_ = enc.Encode(out)
}

// printDoctorHuman responde à pergunta que importa: o que dá para fazer neste computador.
func printDoctorHuman(found map[string]bool) {
	mark := func(ok bool) string {
		if ok {
			return "sim"
		}
		return "não"
	}
	fmt.Printf("Kanex Snowball %s · %s/%s · %d núcleos\n\n", version, runtime.GOOS, runtime.GOARCH, runtime.NumCPU())

	var ias []string
	for _, k := range []string{"claude", "codex", "gemini", "antigravity", "ollama"} {
		if found[k] {
			ias = append(ias, k)
		}
	}
	fmt.Println("IA neste computador")
	if len(ias) == 0 {
		fmt.Println("  Nenhuma IA de terminal encontrada. Você pode usar o Snowball pelo chat:")
		fmt.Println("  cole \"ATIVAR SNOWBALL\" na IA que você já usa.")
	} else {
		fmt.Printf("  %s\n", strings.Join(ias, ", "))
	}
	fmt.Println()
	fmt.Println("O que já dá para fazer")
	fmt.Printf("  Vídeo e áudio (ffmpeg) ........ %s\n", mark(found["ffmpeg"]))
	fmt.Printf("  Animação 3D (blender) ......... %s\n", mark(found["blender"]))
	fmt.Printf("  Modelos locais (ollama) ....... %s\n", mark(found["ollama"]))
	fmt.Printf("  Versionar projetos (git) ...... %s\n", mark(found["git"]))
	fmt.Println("  Buscar e instalar recursos .... sim (não precisa de Python, Node ou Git)")
	fmt.Println()
	fmt.Println("Próximo passo")
	fmt.Println("  snowball search \"descreva sua ideia\"")
	fmt.Println("  snowball init --pasta MeuProjeto --pack descoberta")
}

func cmdSearch(src *Source, query string, limite int) error {
	list, revLabel, err := loadCatalogIndex(src)
	if err != nil {
		return err
	}
	list = append(list, loadExternalCatalog(src)...)
	base := tokenize(query)
	intencoes := intencoesDaBusca(query, src)
	if len(base) == 0 && len(intencoes) == 0 {
		return errors.New("informe ao menos uma palavra significativa para buscar")
	}
	syns := expandSynonyms(base)
	var rebaixar []string
	for _, it := range intencoes {
		for _, t := range it.Buscar {
			ft := foldASCII(t)
			novo := true
			for _, s := range syns {
				if s == ft {
					novo = false
					break
				}
			}
			if novo {
				syns = append(syns, ft)
			}
		}
		rebaixar = append(rebaixar, it.Rebaixar...)
	}
	type scored struct {
		score float64
		item  Recurso
	}
	var hits []scored
	for _, it := range list {
		sc := pontuar(base, syns, rebaixar, it.Nome, it.Categoria, it.Uso)
		if it.Referencia {
			sc *= 0.6
		}
		if sc > 0 {
			hits = append(hits, scored{score: sc + float64(it.NivelMaturidade)*0.1, item: it})
		}
	}
	sort.Slice(hits, func(i, j int) bool {
		if hits[i].score != hits[j].score {
			return hits[i].score > hits[j].score
		}
		return hits[i].item.Nome < hits[j].item.Nome
	})
	// Famílias de skills com o mesmo propósito: aparece só a recomendada, na posição do
	// membro mais bem colocado. Revisões antigas não têm recursos/familias.json.
	familias := carregarFamilias(src)
	porNome := map[string]Recurso{}
	for _, it := range list {
		porNome[it.Nome] = it
	}
	familiaDe := map[string]Familia{}
	for _, f := range familias {
		if _, ok := porNome[f.Recomendada]; !ok {
			continue
		}
		for _, m := range append([]string{f.Recomendada}, f.Alternativas...) {
			familiaDe[m] = f
		}
	}
	vistas := map[string]bool{}
	ficam := hits[:0:0]
	for _, h := range hits {
		f, ok := familiaDe[h.item.Nome]
		if !ok {
			ficam = append(ficam, h)
		} else if !vistas[f.Recomendada] {
			vistas[f.Recomendada] = true
			ficam = append(ficam, scored{score: h.score, item: porNome[f.Recomendada]})
		}
	}
	hits = ficam
	outras := map[string][]string{}
	for _, f := range familias {
		outras[f.Recomendada] = f.Alternativas
	}
	for i, it := range intencoes {
		if i == 2 {
			break
		}
		fmt.Printf("Ponto de partida: %s\n  Guia: %s%s\n", it.Titulo, urlRepositorio, it.Guia)
	}
	fmt.Printf("Resultados (%s): %d correspondência(s)\n", revLabel, len(hits))
	if limite > len(hits) {
		limite = len(hits)
	}
	for _, h := range hits[:limite] {
		fmt.Printf("- %s [%s · N%d]\n  %s\n  Fonte: %s\n", h.item.Nome, h.item.Categoria, h.item.NivelMaturidade, h.item.Uso, h.item.Fonte)
		if h.item.Instalar != "" {
			fmt.Printf("  Instalar: %s\n", h.item.Instalar)
		}
		if alt := outras[h.item.Nome]; len(alt) > 0 {
			fmt.Printf("  Outras versões: %s\n", strings.Join(alt, ", "))
		}
	}
	return nil
}

// Familia agrupa skills de fontes diferentes que fazem o mesmo trabalho (recursos/familias.json).
type Familia struct {
	Recomendada  string   `json:"recomendada"`
	Alternativas []string `json:"alternativas"`
}

func carregarFamilias(src *Source) []Familia {
	b, err := src.ReadFile("recursos/familias.json")
	if err != nil {
		return nil
	}
	var doc struct {
		Familias []Familia `json:"familias"`
	}
	if json.Unmarshal(b, &doc) != nil {
		return nil
	}
	return doc.Familias
}

func cmdList(src *Source, group string) error {
	switch group {
	case "", "packs":
		files, err := src.ListPrefix("pacotes/")
		if err != nil {
			return err
		}
		for _, f := range files {
			if strings.HasSuffix(f, ".txt") {
				fmt.Println(strings.TrimSuffix(strings.TrimPrefix(f, "pacotes/"), ".txt"))
			}
		}
		return nil
	case "skills", "agents":
		list, _, err := loadCatalogIndex(src)
		if err != nil {
			return err
		}
		want := "skill instalável"
		if group == "agents" {
			want = "agente por pacote"
		}
		for _, it := range list {
			if it.Categoria == want {
				fmt.Println(it.Nome)
			}
		}
		return nil
	case "models":
		b, err := src.ReadFile("models/catalogo.json")
		if err != nil {
			return err
		}
		var doc struct {
			Modelos []struct {
				ID   string `json:"id"`
				Nome string `json:"nome"`
				Tipo string `json:"tipo_execucao"`
			} `json:"modelos"`
		}
		if err := json.Unmarshal(b, &doc); err != nil {
			return err
		}
		for _, m := range doc.Modelos {
			fmt.Printf("%s | %s | %s\n", m.ID, m.Nome, m.Tipo)
		}
		return nil
	default:
		return fmt.Errorf("grupo inválido: %s (use skills, agents, models ou packs)", group)
	}
}

func cmdInfo(src *Source, name string) error {
	if name == "" {
		return errors.New("uso: snowball info <nome>")
	}
	if skills, agents, err := resolvePackMembers(src, name); err == nil {
		out, _ := json.MarshalIndent(map[string]any{
			"tipo": "pacote", "nome": name, "skills": skills, "agentes": agents,
		}, "", "  ")
		fmt.Println(string(out))
		return nil
	}
	list, _, err := loadCatalogIndex(src)
	if err != nil {
		return err
	}
	for _, it := range list {
		if strings.EqualFold(it.Nome, name) {
			out, _ := json.MarshalIndent(it, "", "  ")
			fmt.Println(string(out))
			return nil
		}
	}
	return fmt.Errorf("recurso não encontrado: %s", name)
}

func cmdInit(src *Source, pf ParsedFlags) error {
	dir := pf.Values["pasta"]
	if dir == "" && len(pf.Positional) > 0 {
		dir = pf.Positional[0]
	}
	if dir == "" {
		dir = "MeuProjeto"
	}
	pack := pf.Values["pack"]
	if pack == "" {
		pack = pf.Values["pacote"]
	}
	if pack == "" {
		pack = "descoberta"
	}
	tipo := pf.Values["tipo"]
	if tipo == "" {
		tipo = "geral"
	}
	ambiente := pf.Values["ambiente"]
	if ambiente == "" {
		ambiente = "claude"
	}
	if _, ok := envTargets[ambiente]; !ok {
		return fmt.Errorf("ambiente inválido: %s (use claude, codex, antigravity, gemini ou portatil)", ambiente)
	}
	existente := pf.Bools["existente"]
	simular := pf.Bools["simular"]

	abs, err := filepath.Abs(dir)
	if err != nil {
		return err
	}
	if src.LocalRoot != "" && !src.snapshot {
		if err := ensureInside(src.LocalRoot, abs); err == nil {
			return errors.New("escolha uma pasta de projeto fora da pasta do kit Snowball")
		}
	}
	_, statErr := os.Lstat(abs)
	exists := statErr == nil
	if exists && !existente {
		return fmt.Errorf("a pasta '%s' já existe; passe --existente para integrar preservando arquivos atuais", abs)
	}
	if exists {
		fi, _ := os.Lstat(abs)
		if fi.Mode()&os.ModeSymlink != 0 {
			return fmt.Errorf("destino é um link simbólico não permitido: %s", abs)
		}
	}

	// Valida pacote e lista de membros antes de tocar no disco.
	skills, agents, err := resolvePackMembers(src, pack)
	if err != nil {
		return err
	}
	rev, err := src.ResolveRevision()
	if err != nil {
		return err
	}
	if simular {
		fmt.Printf("Simulação init: destino=%s | pacote=%s | ambiente=%s | revisao=%s\n", abs, pack, ambiente, rev)
		fmt.Printf("Skills (%d): %s\n", len(skills), strings.Join(skills, ", "))
		fmt.Printf("Especialistas (%d): %s\n", len(agents), strings.Join(agents, ", "))
		return nil
	}

	// Para pasta nova, faz staging atômico em diretório temporário adjacente.
	workDir := abs
	var tempParent string
	if !exists {
		if err := os.MkdirAll(filepath.Dir(abs), 0o755); err != nil {
			return err
		}
		tempParent, err = os.MkdirTemp(filepath.Dir(abs), ".snowball-init-*")
		if err != nil {
			return err
		}
		defer func() {
			if tempParent != "" {
				_ = os.RemoveAll(tempParent)
			}
		}()
		workDir = filepath.Join(tempParent, "projeto")
		if err := os.MkdirAll(workDir, 0o755); err != nil {
			return err
		}
	}

	t := envTargets[ambiente]
	for _, sub := range []string{".agente-local/instalacoes", t.SkillsDir, t.AgentsDir} {
		if err := os.MkdirAll(filepath.Join(workDir, filepath.FromSlash(sub)), 0o755); err != nil {
			return err
		}
	}

	// Copia documentos base oficiais verificados sem sobrescrever arquivos do usuário.
	baseFiles := []string{"AGENTS.md", "LICENSE", ".gitignore", "knowledge/indice.json"}
	for _, rel := range baseFiles {
		dest := filepath.Join(workDir, filepath.FromSlash(rel))
		if _, err := os.Lstat(dest); err == nil {
			continue
		}
		if ok, _ := src.HasFile(rel); ok {
			b, err := src.ReadFile(rel)
			if err != nil {
				return err
			}
			if err := writeFileAtomic(dest, b, 0o644); err != nil {
				return err
			}
		}
	}
	if ambiente == "gemini" {
		gDest := filepath.Join(workDir, "GEMINI.md")
		if _, err := os.Lstat(gDest); errors.Is(err, os.ErrNotExist) {
			_ = writeFileAtomic(gDest, []byte("# Kanex Snowball no Gemini CLI\n\n@./AGENTS.md\n"), 0o644)
		}
	} else if ambiente == "claude" {
		cDest := filepath.Join(workDir, "CLAUDE.md")
		if _, err := os.Lstat(cDest); errors.Is(err, os.ErrNotExist) {
			_ = writeFileAtomic(cDest, []byte("# Kanex Snowball no Claude Code\n\nLeia `AGENTS.md`, `PASSAGEM.md` e use as skills em `.claude/skills/` e especialistas em `.claude/agents/`.\n"), 0o644)
		}
	}

	// Marcador, manifesto do projeto e PASSAGEM.md
	if _, err := os.Lstat(filepath.Join(workDir, ".projeto-diretor")); errors.Is(err, os.ErrNotExist) {
		if err := writeFileAtomic(filepath.Join(workDir, ".projeto-diretor"), []byte(""), 0o644); err != nil {
			return err
		}
	}
	if _, err := os.Lstat(filepath.Join(workDir, "PASSAGEM.md")); errors.Is(err, os.ErrNotExist) {
		pass := fmt.Sprintf("# Passagem\n\n- Tipo: %s\n- Ambiente: %s\n- Pacote inicial: %s\n- Revisão inicial: %s\n- Próxima ação: definir objetivo e primeira entrega verificável.\n", tipo, ambiente, pack, rev)
		if err := writeFileAtomic(filepath.Join(workDir, "PASSAGEM.md"), []byte(pass), 0o644); err != nil {
			return err
		}
	}
	projManifest := map[string]any{
		"tipo":               tipo,
		"pacote":             pack,
		"ambiente":           ambiente,
		"revisao_biblioteca": rev,
		"projeto_id":         randomHex32(),
		"cli_runtime":        "go-native " + version,
	}
	if _, err := os.Lstat(filepath.Join(workDir, "projeto.json")); errors.Is(err, os.ErrNotExist) {
		mb, _ := json.MarshalIndent(projManifest, "", "  ")
		if err := writeFileAtomic(filepath.Join(workDir, "projeto.json"), append(mb, '\n'), 0o644); err != nil {
			return err
		}
	}

	// Materializa TODAS as skills (multi-arquivo) e especialistas do pacote selecionado!
	rec, count, err := materializeResources(src, workDir, ambiente, "pack", pack, false, false)
	if err != nil {
		return err
	}

	ativ := map[string]any{
		"protocolo":      2,
		"ecossistema":    "Kanex Snowball",
		"cli_runtime":    "go-native " + version,
		"revisao":        rev,
		"ambiente":       ambiente,
		"pacote_inicial": pack,
		"tipo":           tipo,
		"skills":         skills,
		"agentes":        agents,
		"recibo_inicial": rec.ID,
		"criado_em":      time.Now().UTC().Format(time.RFC3339),
		"diagnostico":    map[string]any{"sistema": runtime.GOOS, "arquitetura": runtime.GOARCH, "cpu_logicas": runtime.NumCPU()},
	}
	ab, _ := json.MarshalIndent(ativ, "", "  ")
	if err := writeFileAtomic(filepath.Join(workDir, ".agente-local", "ativacao.json"), append(ab, '\n'), 0o644); err != nil {
		return err
	}

	if !exists {
		if err := os.Rename(workDir, abs); err != nil {
			return err
		}
		_ = os.RemoveAll(tempParent)
		tempParent = ""
	}
	fmt.Printf("Projeto Kanex Snowball pronto em: %s (%d recursos materializados | Recibo: %s)\n", abs, count, rec.ID)
	if pf.Values["ambiente"] == "" {
		fmt.Println("Preparado para Claude Code, o padrão. Usa Codex, Gemini CLI, Antigravity ou outra IA? Crie de novo com --ambiente codex, gemini, antigravity ou portatil.")
	}
	return nil
}

func cmdInstall(src *Source, pf ParsedFlags) error {
	if len(pf.Positional) < 2 {
		return errors.New("uso: snowball install <skill|agent|pack> <nome> [--projeto <pasta>] [--simular]")
	}
	kind, name := pf.Positional[0], pf.Positional[1]
	proj := pf.Values["projeto"]
	if proj == "" {
		proj = "."
	}
	projAbs, err := filepath.Abs(proj)
	if err != nil {
		return err
	}
	ambiente, err := readProjectEnv(projAbs)
	if err != nil {
		return err
	}
	rec, count, err := materializeResources(src, projAbs, ambiente, kind, name, pf.Bools["simular"], false)
	if err != nil {
		return err
	}
	if !pf.Bools["simular"] && count > 0 {
		fmt.Printf("Recibo: %s\n", rec.ID)
	}
	return nil
}

func cmdRemove(pf ParsedFlags) error {
	if len(pf.Positional) < 2 {
		return errors.New("uso: snowball remove <skill|agent> <nome> [--projeto <pasta>] [--forcar] [--simular]")
	}
	kind, name := pf.Positional[0], pf.Positional[1]
	if !reNome.MatchString(name) {
		return fmt.Errorf("nome inválido: %s", name)
	}
	proj := pf.Values["projeto"]
	if proj == "" {
		proj = "."
	}
	projAbs, err := filepath.Abs(proj)
	if err != nil {
		return err
	}
	ambiente, err := readProjectEnv(projAbs)
	if err != nil {
		return err
	}
	t := envTargets[ambiente]
	var rel string
	if kind == "skill" {
		rel = t.SkillsDir + "/" + name
	} else if kind == "agent" {
		rel = t.AgentsDir + "/" + name + t.AgentExt
	} else {
		return errors.New("tipo inválido para remove (use skill ou agent)")
	}
	target := filepath.Join(projAbs, filepath.FromSlash(rel))
	if err := rejectSymlinkChain(projAbs, target); err != nil {
		return err
	}
	if _, err := os.Lstat(target); errors.Is(err, os.ErrNotExist) {
		return fmt.Errorf("recurso não instalado: %s", rel)
	}
	receipts, err := loadAllReceipts(projAbs)
	if err != nil {
		return err
	}
	var expected map[string]string
	for _, r := range receipts {
		if h, ok := r.Arquivos[rel]; ok {
			expected = h
		}
	}
	if expected != nil && !pf.Bools["forcar"] {
		cur, err := hashTargetTree(projAbs, rel)
		if err != nil {
			return err
		}
		if !equalHashMaps(cur, expected) {
			fmt.Printf("Preservado por ter alterações locais: %s (use --forcar para remover mesmo assim)\n", rel)
			return errors.New("recurso modificado localmente")
		}
	}
	if pf.Bools["simular"] {
		fmt.Printf("Removeria: %s\n", rel)
		return nil
	}
	if err := os.RemoveAll(target); err != nil {
		return err
	}
	for _, r := range receipts {
		if _, ok := r.Arquivos[rel]; ok {
			delete(r.Arquivos, rel)
			recPath := filepath.Join(projAbs, ".agente-local", "instalacoes", r.ID+".json")
			raw, _ := json.MarshalIndent(r, "", "  ")
			_ = writeFileAtomic(recPath, append(raw, '\n'), 0o644)
		}
	}
	fmt.Printf("Removido: %s\n", rel)
	return nil
}

func cmdRevert(pf ParsedFlags) error {
	if len(pf.Positional) < 1 {
		return errors.New("uso: snowball revert <recibo_id> [--projeto <pasta>] [--simular]")
	}
	recID := pf.Positional[0]
	if !reHex32.MatchString(recID) {
		return errors.New("identificador de recibo inválido (esperado 32 dígitos hex)")
	}
	proj := pf.Values["projeto"]
	if proj == "" {
		proj = "."
	}
	projAbs, err := filepath.Abs(proj)
	if err != nil {
		return err
	}
	if _, err := readProjectEnv(projAbs); err != nil {
		return err
	}
	recPath := filepath.Join(projAbs, ".agente-local", "instalacoes", recID+".json")
	if err := rejectSymlinkChain(projAbs, recPath); err != nil {
		return err
	}
	b, err := os.ReadFile(recPath)
	if err != nil {
		return fmt.Errorf("recibo não encontrado: %s", recID)
	}
	var rec Receipt
	if err := json.Unmarshal(b, &rec); err != nil {
		return err
	}
	simular := pf.Bools["simular"]
	keys := make([]string, 0, len(rec.Arquivos))
	for k := range rec.Arquivos {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	for _, rel := range keys {
		expected := rec.Arquivos[rel]
		if !isAllowedAdapterDir(rel) {
			return fmt.Errorf("recibo contém caminho fora dos diretórios permitidos: %s", rel)
		}
		target := filepath.Join(projAbs, filepath.FromSlash(rel))
		if err := rejectSymlinkChain(projAbs, target); err != nil {
			return err
		}
		if _, err := os.Lstat(target); err == nil {
			cur, err := hashTargetTree(projAbs, rel)
			if err != nil {
				return err
			}
			if !equalHashMaps(cur, expected) {
				fmt.Printf("Preservado por ter alterações locais: %s\n", rel)
				continue
			}
			if simular {
				fmt.Printf("Removeria: %s\n", rel)
				continue
			}
			if err := os.RemoveAll(target); err != nil {
				return err
			}
			fmt.Printf("Removido: %s\n", rel)
		}
		if !simular {
			delete(rec.Arquivos, rel)
			raw, _ := json.MarshalIndent(rec, "", "  ")
			_ = writeFileAtomic(recPath, append(raw, '\n'), 0o644)
		}
	}
	return nil
}

func cmdUpdate(src *Source, pf ParsedFlags) error {
	// Força consulta limpa da revisão quando não estiver offline
	if !src.Offline && src.LocalRoot == "" && src.Revision == "" {
		_ = os.Remove(filepath.Join(src.CacheDir, "head.json"))
	}
	rev, err := src.ResolveRevision()
	if err != nil {
		return err
	}
	proj := pf.Values["projeto"]
	if proj == "" {
		proj = "."
	}
	projAbs, _ := filepath.Abs(proj)
	ambiente, err := readProjectEnv(projAbs)
	if err != nil {
		// Sem projeto: apenas atualizou índice em cache.
		_, revLabel, err2 := loadCatalogIndex(src)
		if err2 != nil {
			return err2
		}
		fmt.Printf("Índice em cache atualizado para revisão %s\n", revLabel)
		return nil
	}
	aplicar := pf.Bools["aplicar"]
	receipts, err := loadAllReceipts(projAbs)
	if err != nil {
		return err
	}
	t := envTargets[ambiente]
	latestMap := map[string]map[string]string{}
	for _, r := range receipts {
		for rel, hashes := range r.Arquivos {
			latestMap[rel] = hashes
		}
	}
	atualizados := 0
	report := []map[string]string{}
	keys := make([]string, 0, len(latestMap))
	for k := range latestMap {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	for _, rel := range keys {
		expected := latestMap[rel]
		cur, err := hashTargetTree(projAbs, rel)
		if err != nil {
			report = append(report, map[string]string{"recurso": rel, "status": "ausente"})
			continue
		}
		if !equalHashMaps(cur, expected) {
			report = append(report, map[string]string{"recurso": rel, "status": "modificado_localmente_preservado"})
			continue
		}
		var kind, name string
		if strings.HasPrefix(rel, t.SkillsDir+"/") {
			kind = "skill"
			name = strings.TrimPrefix(rel, t.SkillsDir+"/")
		} else if strings.HasPrefix(rel, t.AgentsDir+"/") {
			kind = "agent"
			name = strings.TrimSuffix(strings.TrimPrefix(rel, t.AgentsDir+"/"), t.AgentExt)
		} else {
			continue
		}
		// Calcula hashes da origem alvo
		remoteHashes := map[string]string{}
		if kind == "skill" {
			files, err := collectSkillFiles(src, name)
			if err != nil {
				report = append(report, map[string]string{"recurso": rel, "status": "indisponivel_na_origem"})
				continue
			}
			for f, b := range files {
				remoteHashes[f] = bytesSHA256(b)
			}
		} else {
			b, _, err := collectAgentFile(src, name, ambiente)
			if err != nil {
				report = append(report, map[string]string{"recurso": rel, "status": "indisponivel_na_origem"})
				continue
			}
			remoteHashes["."] = bytesSHA256(b)
		}
		if equalHashMaps(cur, remoteHashes) {
			report = append(report, map[string]string{"recurso": rel, "status": "atualizado"})
			continue
		}
		if aplicar {
			if _, n, err := materializeResources(src, projAbs, ambiente, kind, name, false, true); err != nil {
				return err
			} else if n > 0 {
				atualizados++
			}
			report = append(report, map[string]string{"recurso": rel, "status": "atualizado_agora"})
		} else {
			report = append(report, map[string]string{"recurso": rel, "status": "atualizacao_disponivel"})
		}
	}
	out, _ := json.MarshalIndent(map[string]any{
		"revisao_alvo": rev, "aplicado": aplicar, "atualizados": atualizados, "recursos": report,
	}, "", "  ")
	fmt.Println(string(out))
	return nil
}

func cmdVerify(dir string) error {
	if dir == "" {
		dir = "."
	}
	abs, err := filepath.Abs(dir)
	if err != nil {
		return err
	}
	ambiente, envErr := readProjectEnv(abs)
	existsFile := func(p string) bool {
		fi, err := os.Lstat(filepath.Join(abs, p))
		return err == nil && !fi.IsDir() && fi.Mode()&os.ModeSymlink == 0
	}
	checks := map[string]bool{
		"marcador_projeto": existsFile(".projeto-diretor"),
		"projeto_json":     existsFile("projeto.json"),
		"ativacao_json":    existsFile(filepath.Join(".agente-local", "ativacao.json")),
		"passagem_md":      existsFile("PASSAGEM.md"),
	}
	var modificados, ausentes, invalidos []string
	totalArq := 0
	if envErr == nil {
		receipts, err := loadAllReceipts(abs)
		if err != nil {
			invalidos = append(invalidos, err.Error())
		} else {
			latest := map[string]map[string]string{}
			for _, r := range receipts {
				for rel, hashes := range r.Arquivos {
					latest[rel] = hashes
				}
			}
			for rel, expected := range latest {
				if !isAllowedAdapterDir(rel) {
					invalidos = append(invalidos, rel)
					continue
				}
				cur, err := hashTargetTree(abs, rel)
				if err != nil {
					if errors.Is(err, os.ErrNotExist) {
						ausentes = append(ausentes, rel)
					} else {
						invalidos = append(invalidos, rel+": "+err.Error())
					}
					continue
				}
				totalArq += len(expected)
				if !equalHashMaps(cur, expected) {
					modificados = append(modificados, rel)
				}
			}
		}
	}
	integro := envErr == nil && checks["marcador_projeto"] && checks["projeto_json"] && checks["ativacao_json"] && checks["passagem_md"] && len(modificados) == 0 && len(ausentes) == 0 && len(invalidos) == 0
	out, _ := json.MarshalIndent(map[string]any{
		"projeto":                    abs,
		"ambiente":                   ambiente,
		"integro":                    integro,
		"verificacoes":               checks,
		"total_arquivos_verificados": totalArq,
		"modificados":                modificados,
		"ausentes":                   ausentes,
		"invalidos":                  invalidos,
	}, "", "  ")
	fmt.Println(string(out))
	if !integro {
		return errors.New("verificação de integridade falhou")
	}
	return nil
}

func cmdCache(src *Source, action string) error {
	if action == "" {
		action = "status"
	}
	switch action {
	case "status":
		var files int
		var bytes int64
		_ = filepath.WalkDir(src.CacheDir, func(p string, d fs.DirEntry, err error) error {
			if err == nil && !d.IsDir() {
				files++
				if info, e := d.Info(); e == nil {
					bytes += info.Size()
				}
			}
			return nil
		})
		out, _ := json.MarshalIndent(map[string]any{"cache_dir": src.CacheDir, "arquivos": files, "bytes": bytes}, "", "  ")
		fmt.Println(string(out))
		return nil
	case "clear":
		if err := os.RemoveAll(src.CacheDir); err != nil {
			return err
		}
		fmt.Printf("Cache limpo: %s\n", src.CacheDir)
		return nil
	default:
		return fmt.Errorf("ação de cache inválida: %s (use status ou clear)", action)
	}
}

var subcommandHelp = map[string]string{
	"init":       "snowball init <NomeDoProjeto> [--pack <pacote>] [--tipo geral|canal|jogo] [--ambiente claude|codex|gemini|antigravity|portatil] [--pasta <caminho>]\n  Cria a pasta do projeto com AGENTS.md, memória local (.agente-local/) e as skills do pacote.\n  --ambiente: onde a IA lê as skills (padrão: claude). Use portatil para qualquer outra IA.\n  --pasta: caminho completo da pasta do projeto que será criada (não a pasta-mãe).",
	"install":    "snowball install <skill|agent> <nome> [--projeto <dir>]\n  Instala uma skill ou um agente do catálogo no projeto atual.",
	"remove":     "snowball remove <skill|agent> <nome> [--projeto <dir>]\n  Remove algo instalado (guarda cópia para revert).",
	"revert":     "snowball revert [--projeto <dir>]\n  Desfaz a última instalação ou remoção.",
	"update":     "snowball update [--projeto <dir>]\n  Atualiza as skills instaladas para a versão do catálogo.",
	"verify":     "snowball verify [<dir>]\n  Confere o SHA-256 de tudo o que está instalado no projeto.",
	"search":     "snowball search \"<o que você precisa>\" [--limite N]\n  Procura skills, agentes, ferramentas e modelos no catálogo.",
	"info":       "snowball info <nome>\n  Mostra detalhes de um item do catálogo.",
	"list":       "snowball list [skills|agentes|pacotes]\n  Lista o catálogo.",
	"status":     "snowball status [<dir>]\n  Mostra o estado do projeto.",
	"resume":     "snowball resume [<dir>]\n  Mostra onde o projeto parou (PASSAGEM.md).",
	"doctor":     "snowball doctor [--json]\n  Diagnostica o ambiente (Git, Python, Node, acesso ao catálogo).",
	"cache":      "snowball cache [status|limpar]\n  Gerencia o cache local do catálogo.",
	"contribute": "snowball contribute\n  Mostra como compartilhar o que você aprendeu (só conhecimento, nunca credenciais).",
}

func main() {
	if len(os.Args) < 2 {
		fmt.Printf("Kanex Snowball CLI nativo v%s\nUso: snowball <init|install|remove|revert|update|verify|search|info|list|status|resume|doctor|cache|contribute|version|help>\n", version)
		return
	}
	cmd := os.Args[1]
	if txt, ok := subcommandHelp[cmd]; ok {
		for _, a := range os.Args[2:] {
			if a == "--help" || a == "-h" {
				fmt.Println(txt)
				return
			}
		}
	}
	valueFlags := map[string]bool{
		"pasta": true, "pack": true, "pacote": true, "tipo": true, "ambiente": true,
		"projeto": true, "limite": true, "cache": true, "revisao": true, "fonte-local": true,
	}
	pf := parseArgs(os.Args[2:], valueFlags)
	src := newSource(pf.Values["fonte-local"], pf.Values["cache"], pf.Values["revisao"], pf.Bools["offline"])

	var err error
	switch cmd {
	case "version", "-v", "--version":
		fmt.Printf("kanex-snowball %s (go-native %s/%s)\n", version, runtime.GOOS, runtime.GOARCH)
	case "doctor":
		cmdDoctor(src, pf.Bools["json"])
	case "search":
		lim := 10
		if v := pf.Values["limite"]; v != "" {
			if n, e := strconv.Atoi(v); e == nil && n > 0 && n <= 50 {
				lim = n
			}
		}
		err = cmdSearch(src, strings.Join(pf.Positional, " "), lim)
	case "list":
		grp := ""
		if len(pf.Positional) > 0 {
			grp = pf.Positional[0]
		}
		err = cmdList(src, grp)
	case "info":
		nm := ""
		if len(pf.Positional) > 0 {
			nm = pf.Positional[0]
		}
		err = cmdInfo(src, nm)
	case "init":
		err = cmdInit(src, pf)
	case "install":
		err = cmdInstall(src, pf)
	case "remove":
		err = cmdRemove(pf)
	case "revert":
		err = cmdRevert(pf)
	case "update":
		err = cmdUpdate(src, pf)
	case "verify":
		dir := pf.Values["projeto"]
		if dir == "" && len(pf.Positional) > 0 {
			dir = pf.Positional[0]
		}
		err = cmdVerify(dir)
	case "status", "resume":
		dir := pf.Values["projeto"]
		if dir == "" && len(pf.Positional) > 0 {
			dir = pf.Positional[0]
		}
		if dir == "" {
			dir = "."
		}
		abs, _ := filepath.Abs(dir)
		if _, e := readProjectEnv(abs); e != nil {
			fmt.Println("Nenhum projeto Kanex Snowball nesta pasta. Use 'snowball init' ou o modo chat sem pasta.")
			return
		}
		if b, e := os.ReadFile(filepath.Join(abs, ".agente-local", "ativacao.json")); e == nil {
			fmt.Println(string(b))
		}
		if cmd == "resume" {
			if b, e := os.ReadFile(filepath.Join(abs, "PASSAGEM.md")); e == nil {
				fmt.Println(string(b))
			}
		}
	case "cache":
		act := "status"
		if len(pf.Positional) > 0 {
			act = pf.Positional[0]
		}
		err = cmdCache(src, act)
	case "contribute":
		fmt.Println("Contribuição voluntária (sem exigir Git): https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml")
	default:
		fmt.Printf("Kanex Snowball CLI nativo v%s\nComandos principais:\n  init <Nome>               cria a pasta do projeto (--ambiente para Codex, Gemini, Antigravity ou portatil)\n  search 'o que precisa'    procura no catálogo; aceita frases do dia a dia\n  install skill <nome>      instala uma skill no projeto atual\n  resume                    mostra onde o projeto parou\n  doctor                    confere a instalação\nTodos: init, install, remove, revert, update, verify, search, info, list, status, resume, doctor, cache, contribute, version.\nAjuda de um comando: snowball <comando> --help\n", version)
	}

	if err != nil {
		fmt.Fprintf(os.Stderr, "Erro: %v\n", err)
		os.Exit(1)
	}
}
