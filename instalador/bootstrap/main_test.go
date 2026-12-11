package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"sync/atomic"
	"testing"
)

func nod(int) {}
func fixture(t *testing.T, dir, name string, data []byte) {
	t.Helper()
	if e := os.WriteFile(filepath.Join(dir, name), data, 0600); e != nil {
		t.Fatal(e)
	}
	if e := os.WriteFile(filepath.Join(dir, "SHA256SUMS.txt"), []byte(fmt.Sprintf("%x  %s\n", sha256.Sum256(data), name)), 0600); e != nil {
		t.Fatal(e)
	}
}
func TestPlatforms(t *testing.T) {
	for _, x := range []struct {
		o, a string
		ok   bool
	}{{"windows", "amd64", true}, {"linux", "amd64", true}, {"darwin", "amd64", true}, {"darwin", "arm64", true}, {"linux", "arm64", false}, {"windows", "386", false}, {"windows", "arm64", false}, {"android", "arm64", false}} {
		p, e := target(x.o, x.a)
		if (e == nil) != x.ok || x.ok && p.archive == "" {
			t.Fatal(x, p, e)
		}
	}
}
func TestLocalAndCorrupt(t *testing.T) {
	d := t.TempDir()
	w := t.TempDir()
	fixture(t, d, "test.zip", []byte("abc"))
	if _, e := acquire("", d, w, "test.zip", true, nod); e != nil {
		t.Fatal(e)
	}
	os.WriteFile(filepath.Join(d, "test.zip"), []byte("wrong"), 0600)
	if _, e := acquire("", d, w, "test.zip", true, nod); !errors.Is(e, integrity) {
		t.Fatal(e)
	}
	if _, e := acquire("", d, w, "missing", true, nod); !errors.Is(e, unavailable) {
		t.Fatal(e)
	}
}
func TestHTTPRecovery(t *testing.T) {
	d := t.TempDir()
	w := t.TempDir()
	var n atomic.Int32
	data := []byte("payload")
	s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/SHA256SUMS.txt" {
			fmt.Fprintf(w, "%x  a.zip\n", sha256.Sum256(data))
			return
		}
		if n.Add(1) < 3 {
			w.WriteHeader(503)
			return
		}
		w.Write(data)
	}))
	defer s.Close()
	p, e := acquire(s.URL+"/", d, w, "a.zip", false, nod)
	if e != nil || n.Load() != 3 {
		t.Fatal(p, e, n.Load())
	}
}
func TestHTTPPermanentAndCorrupt(t *testing.T) {
	for _, status := range []int{403, 404, 410, 429, 500, 200} {
		t.Run(fmt.Sprint(status), func(t *testing.T) {
			d := t.TempDir()
			var n atomic.Int32
			s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				n.Add(1)
				w.WriteHeader(status)
				if status == 200 {
					fmt.Fprint(w, "bad")
				}
			}))
			defer s.Close()
			e := fetch(s.URL+"/", "x", filepath.Join(d, "x"), 3, nod)
			want := int32(1)
			if status == 429 || status >= 500 {
				want = 3
			}
			if n.Load() != want {
				t.Fatal(n.Load())
			}
			if status == 200 {
				if e != nil {
					t.Fatal(e)
				}
				if !errors.Is(check(filepath.Join(d, "x"), strings.Repeat("0", 64)), integrity) {
					t.Fatal("bad hash accepted")
				}
			} else if e == nil {
				t.Fatal("error accepted")
			}
		})
	}
}
func TestManifestAndPaths10000(t *testing.T) {
	for i := 0; i < 10000; i++ {
		name := fmt.Sprintf("a-%d.zip", i)
		h := fmt.Sprintf("%x", sha256.Sum256([]byte(name)))
		m, e := hashes(strings.NewReader(h + "  " + name + "\n"))
		if e != nil || m[name] != h {
			t.Fatal(i, e)
		}
		_, e = hashes(strings.NewReader(h + "  " + name + "\n" + h + "  " + name + "\n"))
		if !errors.Is(e, integrity) {
			t.Fatal(i, e)
		}
		if _, e = safePath("root", name); e != nil {
			t.Fatal(i, e)
		}
		if _, e = safePath("root", "../"+name); !errors.Is(e, integrity) {
			t.Fatal(i, e)
		}
	}
}
func TestZip(t *testing.T) {
	for _, name := range []string{"FabricaDeRegras/test", "../escape", "/absolute", "C:/escape"} {
		var b bytes.Buffer
		z := zip.NewWriter(&b)
		f, e := z.Create(name)
		if e != nil {
			t.Fatal(e)
		}
		io.WriteString(f, "abc")
		z.Close()
		d := t.TempDir()
		src := filepath.Join(d, "test.zip")
		os.WriteFile(src, b.Bytes(), 0600)
		root := filepath.Join(d, "root")
		os.Mkdir(root, 0700)
		e = unzipWindows(src, root)
		if (e == nil) != (name == "FabricaDeRegras/test") {
			t.Fatal(name, e)
		}
	}
}
