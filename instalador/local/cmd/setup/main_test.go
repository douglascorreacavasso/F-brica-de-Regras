package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestDownloadRetryAndIntegrity(t *testing.T) {
	content := []byte("official payload fixture")
	hash := fmt.Sprintf("%x", sha256.Sum256(content))
	calls := 0
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		calls++
		if calls < 3 {
			http.Error(w, "temporary", 503)
			return
		}
		w.Write(content)
	}))
	defer server.Close()
	dest := filepath.Join(t.TempDir(), "setup.exe")
	if e := verifiedDownload(server.Client(), server.URL, hash, dest, 3, func(time.Duration) {}); e != nil {
		t.Fatal(e)
	}
	if calls != 3 {
		t.Fatal(calls)
	}
	b, _ := os.ReadFile(dest)
	if !bytes.Equal(b, content) {
		t.Fatal("bad payload")
	}
	calls = 2
	bad := filepath.Join(filepath.Dir(dest), "bad.exe")
	if e := verifiedDownload(server.Client(), server.URL, strings.Repeat("0", 64), bad, 3, func(time.Duration) {}); !errors.Is(e, errIntegrity) {
		t.Fatal(e)
	}
	if calls != 3 {
		t.Fatal("integrity error must stop")
	}
	if _, e := os.Stat(bad); !os.IsNotExist(e) {
		t.Fatal("corrupt output published")
	}
}
func TestUnpack(t *testing.T) {
	d := t.TempDir()
	if e := unpack(payload, d); e != nil {
		t.Fatal(e)
	}
	for _, p := range []string{"PROGRAMA/desktop.py", "PROGRAMA/mre.py", "assets/icone.ico"} {
		if _, e := os.Stat(filepath.Join(d, p)); e != nil {
			t.Fatal(e)
		}
	}
	var b bytes.Buffer
	z := zip.NewWriter(&b)
	f, _ := z.Create("../escape")
	f.Write([]byte("bad"))
	z.Close()
	if e := unpack(b.Bytes(), d); e == nil {
		t.Fatal("accepted traversal")
	}
}
func TestFallbackAndRollback(t *testing.T) {
	root := t.TempDir()
	os.Mkdir(filepath.Join(root, "versoes"), 0700)
	old := state{"oldpython", "oldapp", "old", 0}
	if e := activate(root, old); e != nil {
		t.Fatal(e)
	}
	// Fake external process responses: verifies orchestration, not Windows execution.
	calls := 0
	run := func(dir, file string, args []string, timeout time.Duration) error {
		a := strings.Join(args, " ")
		if strings.Contains(a, "pip") && strings.Contains(a, "download") {
			calls++
			if calls == 1 {
				return errors.New("wheel unavailable")
			}
		}
		if strings.Contains(a, "--self-test") {
			labs := map[string]string{}
			for i := 0; i < 8; i++ {
				labs[fmt.Sprint(i)] = "aprovado"
			}
			b, _ := json.Marshal(map[string]any{"ok": true, "analises": 5, "laboratorio": labs})
			return os.WriteFile(args[len(args)-1], b, 0600)
		}
		return nil
	}
	s, e := selectProfile(root, probeResult{Exe: "fake", Version: []int{3, 12, 10}, Bits: 64, Tk: true}, run, io.Discard)
	if e != nil || s.Profile != 1 || calls != 2 {
		t.Fatalf("fallback %v %v %d", s, e, calls)
	}
	p, _ := current(root)
	if p != old {
		t.Fatal("active changed before approval")
	}
	entries, _ := os.ReadDir(filepath.Join(root, "versoes"))
	if len(entries) != 1 {
		t.Fatalf("failed stage not cleaned: %v", entries)
	}
	if e = activate(root, s); e != nil {
		t.Fatal(e)
	}
	p, _ = current(root)
	if p != s {
		t.Fatal("new state not activated")
	}
	bad := func(dir, file string, args []string, timeout time.Duration) error {
		return errors.New("network or install failure")
	}
	if _, e = selectProfile(root, probeResult{Exe: "fake", Version: []int{3, 12, 10}}, bad, io.Discard); e == nil {
		t.Fatal("false success")
	}
	p, _ = current(root)
	if p != s {
		t.Fatal("rollback failed")
	}
}
func TestIncompleteSmokeRejected(t *testing.T) {
	d := t.TempDir()
	os.Mkdir(filepath.Join(d, "PROGRAMA"), 0700)
	s := state{Python: "fake", App: d}
	for _, report := range []string{`{"ok":true}`, `{"ok":false,"analises":5}`, `not json`, ``} {
		run := func(dir, file string, args []string, timeout time.Duration) error {
			if report != "" {
				return os.WriteFile(args[len(args)-1], []byte(report), 0600)
			}
			return nil
		}
		if e := verify(s, run, false); e == nil {
			t.Fatal("accepted invalid report")
		}
	}
}
func TestProcessExitCodeAndTimeout(t *testing.T) {
	if e := execute(io.Discard)(t.TempDir(), os.Args[0], []string{"-test.run=^TestChildProcess$"}, 5*time.Second); e != nil {
		t.Fatal(e)
	}
	t.Setenv("MRE_CHILD_MODE", "fail")
	if e := execute(io.Discard)(t.TempDir(), os.Args[0], []string{"-test.run=^TestChildProcess$"}, 5*time.Second); e == nil {
		t.Fatal("ignored exit code")
	}
	t.Setenv("MRE_CHILD_MODE", "sleep")
	if e := execute(io.Discard)(t.TempDir(), os.Args[0], []string{"-test.run=^TestChildProcess$"}, 100*time.Millisecond); e == nil {
		t.Fatal("ignored timeout")
	}
}
func TestChildProcess(t *testing.T) {
	switch os.Getenv("MRE_CHILD_MODE") {
	case "fail":
		os.Exit(7)
	case "sleep":
		time.Sleep(2 * time.Second)
	}
}

// Real application tests using the code embedded in the setup, on the available OS.
// Runtime installation and Windows shell behavior are not simulated as successes.
func TestEmbeddedApplicationReal(t *testing.T) {
	py := os.Getenv("MRE_TEST_PYTHON")
	if py == "" {
		t.Skip("set MRE_TEST_PYTHON and provide a graphical session")
	}
	root := t.TempDir()
	if e := unpack(payload, root); e != nil {
		t.Fatal(e)
	}
	if e := verify(state{Python: py, App: root, Version: version}, execute(os.Stdout), true); e != nil {
		t.Fatal(e)
	}
	if e := execute(os.Stdout)(filepath.Join(root, "PROGRAMA"), py, []string{"-X", "utf8", filepath.Join(root, "PROGRAMA", "test_interface_virtual.py")}, 5*time.Minute); e != nil {
		t.Fatal(e)
	}
}
