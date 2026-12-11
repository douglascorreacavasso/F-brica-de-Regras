package main

import (
	"archive/tar"
	"archive/zip"
	"bytes"
	"compress/gzip"
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
)

type entry struct {
	name, body, link string
	kind             byte
}

func tarFixture(t *testing.T, entries []entry) string {
	t.Helper()
	p := filepath.Join(t.TempDir(), "a.tar.gz")
	f, e := os.Create(p)
	if e != nil {
		t.Fatal(e)
	}
	g := gzip.NewWriter(f)
	a := tar.NewWriter(g)
	for _, v := range entries {
		h := &tar.Header{Name: v.name, Typeflag: v.kind, Linkname: v.link, Mode: 0700}
		if v.kind == tar.TypeReg {
			h.Size = int64(len(v.body))
		}
		if e = a.WriteHeader(h); e != nil {
			t.Fatal(e)
		}
		if v.kind == tar.TypeReg {
			if _, e = a.Write([]byte(v.body)); e != nil {
				t.Fatal(e)
			}
		}
	}
	if e = a.Close(); e != nil {
		t.Fatal(e)
	}
	if e = g.Close(); e != nil {
		t.Fatal(e)
	}
	if e = f.Close(); e != nil {
		t.Fatal(e)
	}
	return p
}
func TestTarRecovery(t *testing.T) {
	for _, c := range []struct {
		name    string
		entries []entry
		ok      bool
	}{
		{"regular", []entry{{"app/exec", "hi", "", tar.TypeReg}}, true},
		{"relative internal link", []entry{{"app/lib/a", "data", "", tar.TypeReg}, {"app/bin/a", "", "../lib/a", tar.TypeSymlink}}, true},
		{"escape", []entry{{"../outside", "x", "", tar.TypeReg}}, false},
		{"absolute", []entry{{"/outside", "x", "", tar.TypeReg}}, false},
		{"escape link", []entry{{"app/a", "", "../../outside", tar.TypeSymlink}}, false},
		{"link parent", []entry{{"app/link", "", "a", tar.TypeSymlink}, {"app/link/out", "x", "", tar.TypeReg}}, false},
		{"cycle", []entry{{"app/a", "", "b", tar.TypeSymlink}, {"app/b", "", "a", tar.TypeSymlink}}, false},
		{"dangling", []entry{{"app/a", "", "b", tar.TypeSymlink}}, false},
		{"hardlink", []entry{{"app/a", "", "outside", tar.TypeLink}}, false},
		{"duplicate", []entry{{"app/a", "x", "", tar.TypeReg}, {"app/a", "y", "", tar.TypeReg}}, false},
		{"case collision", []entry{{"app/A", "x", "", tar.TypeReg}, {"app/a", "y", "", tar.TypeReg}}, false},
		{"reserved", []entry{{"app/NUL.txt", "x", "", tar.TypeReg}}, false},
	} {
		t.Run(c.name, func(t *testing.T) {
			if runtime.GOOS == "windows" && c.ok && strings.Contains(c.name, "link") {
				t.Skip("Windows portable não usa symlink")
			}
			e := untar(tarFixture(t, c.entries), t.TempDir())
			if (e == nil) != c.ok {
				t.Fatal(e)
			}
		})
	}
}
func TestZipUnixLink(t *testing.T) {
	if runtime.GOOS == "windows" {
		t.Skip("links POSIX")
	}
	for _, target := range []string{"a", "../../outside", "missing"} {
		t.Run(target, func(t *testing.T) {
			var b bytes.Buffer
			z := zip.NewWriter(&b)
			f, _ := z.Create("app/a")
			f.Write([]byte("abc"))
			h := &zip.FileHeader{Name: "app/b"}
			h.SetMode(os.ModeSymlink | 0777)
			f, _ = z.CreateHeader(h)
			f.Write([]byte(target))
			z.Close()
			p := filepath.Join(t.TempDir(), "a.zip")
			os.WriteFile(p, b.Bytes(), 0600)
			root := t.TempDir()
			e := unzip(p, root, true)
			if (e == nil) != (target == "a") {
				t.Fatal(e)
			}
			if e == nil {
				v, e := os.ReadFile(filepath.Join(root, "app/b"))
				if e != nil || string(v) != "abc" {
					t.Fatal(v, e)
				}
			}
			if e = unzipWindows(p, t.TempDir()); e == nil {
				t.Fatal("Windows accepted link")
			}
		})
	}
}
func TestTarTruncated(t *testing.T) {
	p := tarFixture(t, []entry{{"app/a", "x", "", tar.TypeReg}})
	b, _ := os.ReadFile(p)
	os.WriteFile(p, b[:len(b)-4], 0600)
	if untar(p, t.TempDir()) == nil {
		t.Fatal("truncated accepted")
	}
}
func TestExtractionBudget(t *testing.T) {
	old := limit
	defer func() { limit = old }()
	limit = 10
	p := tarFixture(t, []entry{{"a", "123456", "", tar.TypeReg}, {"b", "123456", "", tar.TypeReg}})
	if untar(p, t.TempDir()) == nil {
		t.Fatal("uncompressed limit ignored")
	}
}

const reportOK = `{"ok":true,"tk":true,"analises":5,"regras":1,"modalidades":["texto","imagem","wav","flac","video"],"laboratorio":{"texto":"aprovado","numero":"aprovado","grafo":"aprovado","tempo":"aprovado","imagem":"aprovado","audio":"aprovado","video":"aprovado","erro":"aprovado"}}`

func TestRollback(t *testing.T) {
	if runtime.GOOS != "linux" {
		t.Skip("fixture de execução Linux")
	}
	root := t.TempDir()
	old := filepath.Join(root, "old")
	os.WriteFile(old, []byte("preservar"), 0600)
	if e := recordActive(root, old); e != nil {
		t.Fatal(e)
	}
	p := platform{entry: "app/exec"}
	for _, mode := range []string{"ok", "stage-error", "final-error", "fake-report", "missing-report"} {
		t.Run(mode, func(t *testing.T) {
			work := t.TempDir()
			script := "#!/bin/sh\n"
			switch mode {
			case "stage-error":
				script += "exit 1\n"
			case "final-error":
				script += "case \"$0\" in */.stage-*/*) ;; *) exit 1;; esac\n"
			case "fake-report":
				script += "printf '%s' '{\"ok\":true}' > \"$2\"\nexit 0\n"
			case "missing-report":
				script += "exit 0\n"
			}
			script += fmt.Sprintf("printf '%%s' '%s' > \"$2\"\n", reportOK)
			src := tarFixture(t, []entry{{"app/exec", script, "", tar.TypeReg}})
			before, _ := os.ReadDir(root)
			exe, e := installPortable(p, src, root, work, "linux")
			if (e == nil) != (mode == "ok") {
				t.Fatal(exe, e)
			}
			after, _ := os.ReadDir(root)
			if mode != "ok" && len(before) != len(after) {
				t.Fatal("staging/final leaked")
			}
			v, _ := os.ReadFile(filepath.Join(root, "ativo.txt"))
			if string(v) != old+"\n" {
				t.Fatal("active changed before commit")
			}
			if mode == "ok" {
				if e = recordActive(root, exe); e != nil {
					t.Fatal(e)
				}
				old = exe
			}
		})
	}
	v, _ := os.ReadFile(filepath.Join(root, "old"))
	if string(v) != "preservar" {
		t.Fatal("old data lost")
	}
}
func TestExtraPathVariants(t *testing.T) {
	for _, s := range []string{"", ".", "a/../b", "a//b", "a/./b", "a/NUL.txt", "a/COM1", "a/x. ", "a/x:y", "a/\\x", "a/\x00", "a/\n"} {
		if _, e := safePath("root", s); e == nil {
			t.Fatal(s)
		}
	}
}
