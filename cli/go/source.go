// Kanex Snowball — Camada de origem, cache verificado por blob SHA-1 e segurança de caminhos.
package main

import (
	"crypto/sha1"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"net/http"
	"net/url"
	"os"
	"path"
	"path/filepath"
	"regexp"
	"runtime"
	"sort"
	"strings"
	"time"
)

const (
	defaultRepoAPI = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball"
	defaultRawBase = "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball"
	maxFileBytes   = 2_500_000
	maxTreeBytes   = 6_000_000
	cacheTTLSecs   = 24 * 3600
)

var (
	reSHA40 = regexp.MustCompile(`^[0-9a-f]{40}$`)
	reHex32 = regexp.MustCompile(`^[0-9a-f]{32}$`)
	reNome  = regexp.MustCompile(`^[a-z0-9][a-z0-9-]{0,79}$`)
)

type TreeEntry struct {
	Path string `json:"path"`
	Mode string `json:"mode"`
	Type string `json:"type"`
	SHA  string `json:"sha"`
	Size int64  `json:"size"`
}

type Source struct {
	LocalRoot string
	RepoAPI   string
	RawBase   string
	CacheDir  string
	Revision  string
	Offline   bool
	Client    *http.Client

	// Caminho sem a API REST (ver fallback.go). Vazio desativa.
	GitBase      string
	CodeloadBase string

	treeCache map[string]TreeEntry
	snapshot  bool
}

func defaultCacheDir() string {
	if env := strings.TrimSpace(os.Getenv("SNOWBALL_CACHE")); env != "" {
		return env
	}
	if dir, err := os.UserCacheDir(); err == nil && dir != "" {
		return filepath.Join(dir, "kanex-snowball")
	}
	home, _ := os.UserHomeDir()
	return filepath.Join(home, ".cache", "kanex-snowball")
}

func newSource(localRoot, cacheDir, revision string, offline bool) *Source {
	api := strings.TrimRight(os.Getenv("SNOWBALL_API_BASE"), "/")
	if api == "" {
		api = defaultRepoAPI
	}
	raw := strings.TrimRight(os.Getenv("SNOWBALL_RAW_BASE"), "/")
	if raw == "" {
		raw = defaultRawBase
	}
	if cacheDir == "" {
		cacheDir = defaultCacheDir()
	}
	return &Source{
		LocalRoot: localRoot,
		RepoAPI:   api,
		RawBase:   raw,
		CacheDir:  cacheDir,
		Revision:  revision,
		Offline:   offline,
		Client:    newHTTPClient(),

		GitBase:      envOr("SNOWBALL_GIT_BASE", defaultGitBase),
		CodeloadBase: envOr("SNOWBALL_CODELOAD_BASE", defaultCodeloadBase),
	}
}

// newHTTPClient espera pouco pelo cabeçalho (servidor parado) e deixa o corpo
// correr até 5 minutos, para o pacote de ~20 MB não ser cortado numa conexão lenta.
func newHTTPClient() *http.Client {
	tr := http.DefaultTransport.(*http.Transport).Clone()
	tr.ResponseHeaderTimeout = 25 * time.Second
	return &http.Client{Timeout: 5 * time.Minute, Transport: tr}
}

func envOr(key, def string) string {
	if v := strings.TrimRight(strings.TrimSpace(os.Getenv(key)), "/"); v != "" {
		return v
	}
	return def
}

func gitBlobSHA1(data []byte) string {
	header := fmt.Sprintf("blob %d\x00", len(data))
	h := sha1.New()
	_, _ = h.Write([]byte(header))
	_, _ = h.Write(data)
	return hex.EncodeToString(h.Sum(nil))
}

func bytesSHA256(data []byte) string {
	sum := sha256.Sum256(data)
	return hex.EncodeToString(sum[:])
}

func validateRelPosix(rel string) error {
	if rel == "" || strings.HasPrefix(rel, "/") || strings.Contains(rel, "\\") || strings.Contains(rel, ":") {
		return fmt.Errorf("caminho inválido na distribuição: %q", rel)
	}
	parts := strings.Split(rel, "/")
	for _, p := range parts {
		if p == "" || p == "." || p == ".." || p == ".git" {
			return fmt.Errorf("segmento proibido no caminho: %q", rel)
		}
	}
	return nil
}

func ensureInside(root, target string) error {
	absRoot, err := filepath.Abs(root)
	if err != nil {
		return err
	}
	absTarget, err := filepath.Abs(target)
	if err != nil {
		return err
	}
	rel, err := filepath.Rel(absRoot, absTarget)
	if err != nil {
		return err
	}
	if rel == ".." || strings.HasPrefix(rel, ".."+string(filepath.Separator)) || filepath.IsAbs(rel) {
		return fmt.Errorf("caminho escapa da raiz permitida: %s", target)
	}
	return nil
}

func rejectSymlinkChain(root, target string) error {
	if err := ensureInside(root, target); err != nil {
		return err
	}
	absRoot, _ := filepath.Abs(root)
	absTarget, _ := filepath.Abs(target)
	rel, _ := filepath.Rel(absRoot, absTarget)
	cur := absRoot
	if fi, err := os.Lstat(cur); err == nil && fi.Mode()&os.ModeSymlink != 0 {
		return fmt.Errorf("link simbólico não permitido na raiz: %s", cur)
	}
	if rel == "." {
		return nil
	}
	for _, part := range strings.Split(rel, string(filepath.Separator)) {
		cur = filepath.Join(cur, part)
		fi, err := os.Lstat(cur)
		if err != nil {
			if errors.Is(err, os.ErrNotExist) {
				break
			}
			return err
		}
		if fi.Mode()&os.ModeSymlink != 0 {
			return fmt.Errorf("link simbólico não permitido: %s", cur)
		}
	}
	return nil
}

func writeFileAtomic(target string, data []byte, perm fs.FileMode) error {
	dir := filepath.Dir(target)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return err
	}
	tmp, err := os.CreateTemp(dir, ".snowball-tmp-*")
	if err != nil {
		return err
	}
	tmpName := tmp.Name()
	cleanup := true
	defer func() {
		if cleanup {
			_ = os.Remove(tmpName)
		}
	}()
	if _, err := tmp.Write(data); err != nil {
		_ = tmp.Close()
		return err
	}
	if err := tmp.Close(); err != nil {
		return err
	}
	_ = os.Chmod(tmpName, perm)
	if runtime.GOOS == "windows" {
		_ = os.Remove(target)
	}
	if err := os.Rename(tmpName, target); err != nil {
		return err
	}
	cleanup = false
	return nil
}

func (s *Source) httpGetLimited(u string, limit int64) ([]byte, error) {
	if s.Offline {
		return nil, fmt.Errorf("modo --offline ativo: acesso bloqueado a %s", u)
	}
	req, err := http.NewRequest("GET", u, nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("User-Agent", userUA)
	if tok := githubToken(); tok != "" && strings.HasPrefix(u, "https://api.github.com/") {
		req.Header.Set("Authorization", "Bearer "+tok)
	}
	resp, err := s.Client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		return nil, &httpStatusError{Code: resp.StatusCode, URL: u}
	}
	data, err := io.ReadAll(io.LimitReader(resp.Body, limit+1))
	if err != nil {
		return nil, err
	}
	if int64(len(data)) > limit {
		return nil, fmt.Errorf("download excedeu limite de %d bytes: %s", limit, u)
	}
	return data, nil
}

func (s *Source) ResolveRevision() (string, error) {
	if s.LocalRoot != "" {
		if s.Revision != "" {
			return s.Revision, nil
		}
		return "copia-local", nil
	}
	if s.Revision != "" {
		if !reSHA40.MatchString(s.Revision) {
			return "", fmt.Errorf("revisão inválida (esperado SHA de 40 hex): %s", s.Revision)
		}
		return s.Revision, nil
	}
	cacheFile := filepath.Join(s.CacheDir, "head.json")
	if b, err := os.ReadFile(cacheFile); err == nil {
		var cached struct {
			SHA string `json:"sha"`
			TS  int64  `json:"ts"`
		}
		if json.Unmarshal(b, &cached) == nil && reSHA40.MatchString(cached.SHA) {
			if s.Offline || (time.Now().Unix()-cached.TS) < cacheTTLSecs {
				s.Revision = cached.SHA
				return cached.SHA, nil
			}
		}
	}
	if s.Offline {
		return "", errors.New("modo --offline sem revisão em cache; conecte-se uma vez ou use --fonte-local")
	}
	sha, err := s.resolveRevisionViaAPI()
	if err != nil {
		alt, altErr := s.resolveRevisionViaGit()
		if altErr != nil {
			return "", fmt.Errorf("%v; caminho alternativo também falhou: %v", err, altErr)
		}
		sha = alt
	}
	s.Revision = sha
	meta, _ := json.Marshal(map[string]any{"sha": s.Revision, "ts": time.Now().Unix()})
	_ = writeFileAtomic(cacheFile, meta, 0o644)
	return s.Revision, nil
}

func (s *Source) resolveRevisionViaAPI() (string, error) {
	data, err := s.httpGetLimited(s.RepoAPI+"/git/ref/heads/main", 256*1024)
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
	if !reSHA40.MatchString(payload.Object.SHA) {
		return "", fmt.Errorf("revisão inválida retornada pelo GitHub: %q", payload.Object.SHA)
	}
	return payload.Object.SHA, nil
}

func (s *Source) loadTree() (map[string]TreeEntry, error) {
	if s.treeCache != nil {
		return s.treeCache, nil
	}
	if s.LocalRoot != "" {
		rootAbs, err := filepath.Abs(s.LocalRoot)
		if err != nil {
			return nil, err
		}
		entries := map[string]TreeEntry{}
		err = filepath.WalkDir(rootAbs, func(p string, d fs.DirEntry, walkErr error) error {
			if walkErr != nil {
				return walkErr
			}
			name := d.Name()
			if d.IsDir() && (name == ".git" || name == "__pycache__" || name == "node_modules" || name == ".vscode") {
				return filepath.SkipDir
			}
			if d.Type()&os.ModeSymlink != 0 {
				return fmt.Errorf("link simbólico encontrado na fonte local: %s", p)
			}
			if d.IsDir() || name == snapshotMarker {
				return nil
			}
			relOS, err := filepath.Rel(rootAbs, p)
			if err != nil {
				return err
			}
			relPosix := filepath.ToSlash(relOS)
			info, err := d.Info()
			if err != nil {
				return err
			}
			entries[relPosix] = TreeEntry{
				Path: relPosix,
				Mode: "100644",
				Type: "blob",
				Size: info.Size(),
			}
			return nil
		})
		if err != nil {
			return nil, err
		}
		s.treeCache = entries
		return entries, nil
	}

	rev, err := s.ResolveRevision()
	if err != nil {
		return nil, err
	}
	treeFile := filepath.Join(s.CacheDir, "trees", rev+".json")
	var data []byte
	if b, err := os.ReadFile(treeFile); err == nil {
		data = b
	} else if s.hasSnapshot(rev) {
		if err := s.useSnapshot(rev); err != nil {
			return nil, err
		}
		return s.loadTree()
	} else {
		data, err = s.httpGetLimited(fmt.Sprintf("%s/git/trees/%s?recursive=1", s.RepoAPI, rev), maxTreeBytes)
		if err != nil {
			if snapErr := s.useSnapshot(rev); snapErr != nil {
				return nil, fmt.Errorf("%v; caminho alternativo também falhou: %v", err, snapErr)
			}
			return s.loadTree()
		}
		_ = writeFileAtomic(treeFile, data, 0o644)
	}
	var resp struct {
		Truncated bool        `json:"truncated"`
		Tree      []TreeEntry `json:"tree"`
	}
	if err := json.Unmarshal(data, &resp); err != nil {
		return nil, err
	}
	if resp.Truncated {
		return nil, errors.New("o GitHub retornou uma árvore incompleta (truncated=true); operação abortada por segurança")
	}
	entries := map[string]TreeEntry{}
	for _, item := range resp.Tree {
		if item.Type != "blob" {
			continue
		}
		entries[item.Path] = item
	}
	s.treeCache = entries
	return entries, nil
}

func (s *Source) ListPrefix(prefix string) ([]string, error) {
	tree, err := s.loadTree()
	if err != nil {
		return nil, err
	}
	var out []string
	for p := range tree {
		if strings.HasPrefix(p, prefix) {
			out = append(out, p)
		}
	}
	sort.Strings(out)
	return out, nil
}

func (s *Source) HasFile(rel string) (bool, error) {
	tree, err := s.loadTree()
	if err != nil {
		return false, err
	}
	_, ok := tree[rel]
	return ok, nil
}

func encodePosixPath(rel string) string {
	parts := strings.Split(rel, "/")
	for i, p := range parts {
		parts[i] = url.PathEscape(p)
	}
	return path.Join(parts...)
}

// ReadFile lê um arquivo validando caminho, modo, tamanho máximo e integridade de blob SHA-1.
func (s *Source) ReadFile(rel string) ([]byte, error) {
	if err := validateRelPosix(rel); err != nil {
		return nil, err
	}
	tree, err := s.loadTree()
	if err != nil {
		return nil, err
	}
	entry, ok := tree[rel]
	if !ok {
		return nil, fmt.Errorf("arquivo não encontrado na origem: %s", rel)
	}
	if entry.Mode != "100644" && entry.Mode != "100755" {
		return nil, fmt.Errorf("modo de arquivo proibido (%s) para %s", entry.Mode, rel)
	}
	if entry.Size < 0 || entry.Size > maxFileBytes {
		return nil, fmt.Errorf("arquivo fora do limite permitido (%d bytes): %s", entry.Size, rel)
	}

	if s.LocalRoot != "" {
		full := filepath.Join(s.LocalRoot, filepath.FromSlash(rel))
		if err := rejectSymlinkChain(s.LocalRoot, full); err != nil {
			return nil, err
		}
		data, err := os.ReadFile(full)
		if err != nil {
			return nil, err
		}
		if int64(len(data)) > maxFileBytes {
			return nil, fmt.Errorf("arquivo local excedeu limite: %s", rel)
		}
		return data, nil
	}

	if !reSHA40.MatchString(entry.SHA) {
		return nil, fmt.Errorf("blob SHA inválido no manifesto para %s", rel)
	}
	blobCache := filepath.Join(s.CacheDir, "blobs", entry.SHA)
	if b, err := os.ReadFile(blobCache); err == nil {
		if int64(len(b)) == entry.Size && gitBlobSHA1(b) == entry.SHA {
			return b, nil
		}
	}
	rev, err := s.ResolveRevision()
	if err != nil {
		return nil, err
	}
	rawURL := fmt.Sprintf("%s/%s/%s", s.RawBase, rev, encodePosixPath(rel))
	data, err := s.httpGetLimited(rawURL, entry.Size)
	if err != nil {
		return nil, err
	}
	if int64(len(data)) != entry.Size || gitBlobSHA1(data) != entry.SHA {
		return nil, fmt.Errorf("falha de integridade (blob SHA-1/tamanho divergente) em %s", rel)
	}
	_ = writeFileAtomic(blobCache, data, 0o644)
	return data, nil
}
