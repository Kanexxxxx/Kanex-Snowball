// Kanex Snowball — Caminho alternativo quando a API REST do GitHub recusa a consulta.
//
// Sem login, a API do GitHub aceita 60 consultas por hora por IP. Em redes com IP
// compartilhado (CGNAT, comum em provedores residenciais e móveis no Brasil), esse
// limite costuma estar esgotado antes de a pessoa rodar o primeiro comando, e a CLI
// respondia "HTTP 403". Este arquivo dá à CLI um segundo caminho que não usa a API:
//
//  1. a revisão da main vem do protocolo Git por HTTP (github.com/.../info/refs);
//  2. os arquivos vêm do pacote .tar.gz daquela revisão exata (codeload.github.com),
//     extraído uma única vez no cache, com as mesmas regras de caminho da fonte local.
//
// Ambos são servidos por HTTPS pelo próprio GitHub e fixados num SHA de 40 dígitos.
// Se GITHUB_TOKEN ou GH_TOKEN existir, ele é enviado apenas para api.github.com.
package main

import (
	"archive/tar"
	"compress/gzip"
	"errors"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"strings"
)

const (
	defaultGitBase      = "https://github.com/Kanexxxxx/Kanex-Snowball"
	defaultCodeloadBase = "https://codeload.github.com/Kanexxxxx/Kanex-Snowball/tar.gz"
	maxRefsBytes        = 1_000_000
	maxSnapshotGzBytes  = 64_000_000
	maxSnapshotFiles    = 40_000
	maxSnapshotTotal    = 200_000_000
	snapshotMarker      = ".snowball-snapshot-ok"
)

type httpStatusError struct {
	Code int
	URL  string
}

func (e *httpStatusError) Error() string {
	if e.Code == 403 || e.Code == 429 {
		return fmt.Sprintf("HTTP %d ao consultar %s (limite de consultas do GitHub)", e.Code, e.URL)
	}
	return fmt.Sprintf("HTTP %d ao consultar %s", e.Code, e.URL)
}

func githubToken() string {
	for _, k := range []string{"GITHUB_TOKEN", "GH_TOKEN"} {
		if v := strings.TrimSpace(os.Getenv(k)); v != "" {
			return v
		}
	}
	return ""
}

// resolveRevisionViaGit lê o SHA de refs/heads/main pelo protocolo Git inteligente.
func (s *Source) resolveRevisionViaGit() (string, error) {
	if s.GitBase == "" {
		return "", errors.New("caminho alternativo desativado")
	}
	data, err := s.httpGetLimited(s.GitBase+"/info/refs?service=git-upload-pack", maxRefsBytes)
	if err != nil {
		return "", err
	}
	return parseMainRef(string(data))
}

func parseMainRef(advert string) (string, error) {
	const ref = " refs/heads/main"
	for _, line := range strings.Split(advert, "\n") {
		i := strings.Index(line, ref)
		if i < 40 {
			continue
		}
		rest := line[i+len(ref):]
		if rest != "" && rest[0] != 0 {
			continue // ex.: refs/heads/main-antiga
		}
		cand := line[i-40 : i]
		if reSHA40.MatchString(cand) {
			return cand, nil
		}
	}
	return "", errors.New("refs/heads/main não encontrada na resposta do Git")
}

func (s *Source) snapshotDir(rev string) string {
	return filepath.Join(s.CacheDir, "snapshots", rev)
}

func (s *Source) hasSnapshot(rev string) bool {
	if !reSHA40.MatchString(rev) {
		return false
	}
	_, err := os.Stat(filepath.Join(s.snapshotDir(rev), snapshotMarker))
	return err == nil
}

// ensureSnapshot baixa e extrai o pacote da revisão, recusando links, caminhos
// fora da raiz, arquivos grandes demais e pacotes fora dos limites.
func (s *Source) ensureSnapshot(rev string) (string, error) {
	if !reSHA40.MatchString(rev) {
		return "", fmt.Errorf("revisão inválida para o pacote: %q", rev)
	}
	dir := s.snapshotDir(rev)
	if s.hasSnapshot(rev) {
		return dir, nil
	}
	if s.Offline {
		return "", errors.New("modo --offline sem cópia da biblioteca em cache")
	}
	if s.CodeloadBase == "" {
		return "", errors.New("caminho alternativo desativado")
	}
	u := s.CodeloadBase + "/" + rev
	req, err := http.NewRequest("GET", u, nil)
	if err != nil {
		return "", err
	}
	req.Header.Set("User-Agent", userUA)
	resp, err := s.Client.Do(req)
	var ne net.Error
	if err != nil && errors.As(err, &ne) && ne.Timeout() {
		// O codeload às vezes não responde; uma segunda tentativa resolve.
		resp, err = s.Client.Do(req)
	}
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		return "", &httpStatusError{Code: resp.StatusCode, URL: u}
	}

	if err := os.MkdirAll(filepath.Dir(dir), 0o755); err != nil {
		return "", err
	}
	tmp, err := os.MkdirTemp(filepath.Dir(dir), rev[:12]+"-tmp-")
	if err != nil {
		return "", err
	}
	ok := false
	defer func() {
		if !ok {
			_ = os.RemoveAll(tmp)
		}
	}()

	gz, err := gzip.NewReader(io.LimitReader(resp.Body, maxSnapshotGzBytes))
	if err != nil {
		return "", err
	}
	defer gz.Close()
	tr := tar.NewReader(gz)
	var files int
	var total int64
	for {
		hdr, err := tr.Next()
		if err == io.EOF {
			break
		}
		if err != nil {
			return "", fmt.Errorf("pacote da biblioteca incompleto ou inválido: %w", err)
		}
		if hdr.Typeflag != tar.TypeReg {
			continue // diretórios são recriados; links e cabeçalhos especiais são ignorados
		}
		slash := strings.Index(hdr.Name, "/")
		if slash < 0 {
			continue
		}
		rel := hdr.Name[slash+1:]
		if rel == "" {
			continue
		}
		if err := validateRelPosix(rel); err != nil {
			return "", err
		}
		if hdr.Size < 0 || hdr.Size > maxFileBytes {
			continue // mídia grande não é lida pela CLI (mesmo limite de ReadFile)
		}
		files++
		total += hdr.Size
		if files > maxSnapshotFiles || total > maxSnapshotTotal {
			return "", errors.New("pacote da biblioteca excede os limites de segurança")
		}
		target := filepath.Join(tmp, filepath.FromSlash(rel))
		if err := ensureInside(tmp, target); err != nil {
			return "", err
		}
		if err := os.MkdirAll(filepath.Dir(target), 0o755); err != nil {
			return "", err
		}
		f, err := os.OpenFile(target, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0o644)
		if err != nil {
			return "", err
		}
		n, cerr := io.Copy(f, io.LimitReader(tr, hdr.Size))
		if closeErr := f.Close(); cerr == nil {
			cerr = closeErr
		}
		if cerr != nil {
			return "", cerr
		}
		if n != hdr.Size {
			return "", fmt.Errorf("arquivo truncado no pacote: %s", rel)
		}
	}
	if files == 0 {
		return "", errors.New("pacote da biblioteca vazio")
	}
	if err := os.WriteFile(filepath.Join(tmp, snapshotMarker), []byte(rev+"\n"), 0o644); err != nil {
		return "", err
	}
	_ = os.RemoveAll(dir)
	if err := os.Rename(tmp, dir); err != nil {
		return "", err
	}
	ok = true
	return dir, nil
}

// useSnapshot passa a ler a biblioteca da cópia extraída daquela revisão.
func (s *Source) useSnapshot(rev string) error {
	dir, err := s.ensureSnapshot(rev)
	if err != nil {
		return err
	}
	s.LocalRoot = dir
	s.snapshot = true
	s.treeCache = nil
	return nil
}
