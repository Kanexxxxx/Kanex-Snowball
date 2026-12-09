package main

import (
	"archive/tar"
	"bytes"
	"compress/gzip"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync/atomic"
	"testing"
	"time"
)

func makeTarGz(t *testing.T, files map[string]string, extra func(tw *tar.Writer)) []byte {
	t.Helper()
	var buf bytes.Buffer
	gz := gzip.NewWriter(&buf)
	tw := tar.NewWriter(gz)
	_ = tw.WriteHeader(&tar.Header{Name: "Kanex-Snowball-abc/", Typeflag: tar.TypeDir, Mode: 0o755})
	for name, body := range files {
		if err := tw.WriteHeader(&tar.Header{Name: "Kanex-Snowball-abc/" + name, Typeflag: tar.TypeReg, Mode: 0o644, Size: int64(len(body))}); err != nil {
			t.Fatal(err)
		}
		_, _ = tw.Write([]byte(body))
	}
	if extra != nil {
		extra(tw)
	}
	_ = tw.Close()
	_ = gz.Close()
	return buf.Bytes()
}

func TestParseMainRef(t *testing.T) {
	sha := strings.Repeat("b", 40)
	other := strings.Repeat("c", 40)
	advert := "001e# service=git-upload-pack\n0000" +
		"0155" + other + " HEAD\x00multi_ack thin-pack\n" +
		"0044" + other + " refs/heads/main-antiga\n" +
		"003f" + sha + " refs/heads/main\n0000"
	got, err := parseMainRef(advert)
	if err != nil || got != sha {
		t.Fatalf("parseMainRef = %q, %v", got, err)
	}
	if _, err := parseMainRef("0000"); err == nil {
		t.Fatal("deveria falhar sem refs/heads/main")
	}
}

// Quando a API responde 403 (limite esgotado), a CLI precisa continuar funcionando.
func TestRateLimitedAPIFallsBackToGitAndSnapshot(t *testing.T) {
	sha := strings.Repeat("d", 40)
	pkg := makeTarGz(t, map[string]string{
		"recursos/indice.json":   `[{"nome":"teste"}]`,
		"skills/ok/SKILL.md":     "# Skill\n",
		"pacotes/descoberta.txt": "skill:ok\n",
	}, nil)
	var apiHits int
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch {
		case strings.HasPrefix(r.URL.Path, "/api/"):
			apiHits++
			http.Error(w, `{"message":"API rate limit exceeded"}`, http.StatusForbidden)
		case strings.HasSuffix(r.URL.Path, "/info/refs"):
			_, _ = w.Write([]byte("003f" + sha + " refs/heads/main\n0000"))
		case r.URL.Path == "/codeload/"+sha:
			_, _ = w.Write(pkg)
		default:
			http.NotFound(w, r)
		}
	}))
	defer srv.Close()

	cache := t.TempDir()
	src := &Source{RepoAPI: srv.URL + "/api", RawBase: srv.URL + "/raw", GitBase: srv.URL + "/git", CodeloadBase: srv.URL + "/codeload", CacheDir: cache, Client: srv.Client()}
	rev, err := src.ResolveRevision()
	if err != nil || rev != sha {
		t.Fatalf("ResolveRevision = %q, %v", rev, err)
	}
	got, err := src.ReadFile("skills/ok/SKILL.md")
	if err != nil || string(got) != "# Skill\n" {
		t.Fatalf("ReadFile pelo pacote falhou: %q, %v", got, err)
	}
	files, err := src.ListPrefix("pacotes/")
	if err != nil || len(files) != 1 {
		t.Fatalf("ListPrefix = %v, %v", files, err)
	}

	// Segunda execução: usa a cópia em cache, inclusive offline, sem nova consulta.
	before := apiHits
	off := &Source{RepoAPI: srv.URL + "/api", CacheDir: cache, Revision: sha, Offline: true, Client: srv.Client()}
	if _, err := off.ReadFile("recursos/indice.json"); err != nil {
		t.Fatalf("leitura offline da cópia falhou: %v", err)
	}
	if apiHits != before {
		t.Fatal("modo offline não deveria consultar a API")
	}
}

func TestSnapshotRejectsTraversal(t *testing.T) {
	sha := strings.Repeat("e", 40)
	pkg := makeTarGz(t, map[string]string{"ok.txt": "ok"}, func(tw *tar.Writer) {
		body := "malicioso"
		_ = tw.WriteHeader(&tar.Header{Name: "Kanex-Snowball-abc/../../fora.txt", Typeflag: tar.TypeReg, Mode: 0o644, Size: int64(len(body))})
		_, _ = tw.Write([]byte(body))
	})
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		_, _ = w.Write(pkg)
	}))
	defer srv.Close()
	src := &Source{CodeloadBase: srv.URL, CacheDir: t.TempDir(), Client: srv.Client()}
	if _, err := src.ensureSnapshot(sha); err == nil {
		t.Fatal("pacote com caminho ../ deveria ser recusado")
	}
	if src.hasSnapshot(sha) {
		t.Fatal("cópia recusada não pode ficar marcada como válida")
	}
}

// O codeload às vezes não responde: a segunda tentativa precisa resolver.
func TestSnapshotRetriesWhenServerStalls(t *testing.T) {
	sha := strings.Repeat("f", 40)
	pkg := makeTarGz(t, map[string]string{"ok.txt": "ok"}, nil)
	var hits int32
	release := make(chan struct{})
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if atomic.AddInt32(&hits, 1) == 1 {
			select {
			case <-release:
			case <-r.Context().Done():
			}
			return
		}
		_, _ = w.Write(pkg)
	}))
	defer srv.Close()
	defer close(release)
	client := srv.Client()
	client.Transport.(*http.Transport).ResponseHeaderTimeout = 300 * time.Millisecond
	src := &Source{CodeloadBase: srv.URL, CacheDir: t.TempDir(), Client: client}
	if _, err := src.ensureSnapshot(sha); err != nil {
		t.Fatalf("a segunda tentativa deveria funcionar: %v", err)
	}
	if got := atomic.LoadInt32(&hits); got != 2 {
		t.Fatalf("esperados 2 pedidos ao codeload, houve %d", got)
	}
}
