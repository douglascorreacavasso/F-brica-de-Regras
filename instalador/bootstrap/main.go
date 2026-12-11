package main

import (
	"archive/tar"
	"archive/zip"
	"bufio"
	"compress/gzip"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"runtime"
	"strings"
	"time"
)

const version = "31.6.0"
const repo = "https://github.com/douglascorreacavasso/F-brica-de-Regras/releases/download/v" + version + "/"

var client = &http.Client{Timeout: 10 * time.Minute}
var unavailable = errors.New("artefato indisponivel")
var integrity = errors.New("integridade invalida; interrompido")
var limit int64 = 2 << 30
var logw io.Writer = os.Stdout

func logf(f string, a ...any) { fmt.Fprintf(logw, time.Now().Format(time.RFC3339)+" "+f+"\n", a...) }

type platform struct{ archive, entry, native string }

func target(osname, arch string) (platform, error) {
	switch osname + "/" + arch {
	case "windows/amd64":
		return platform{"FabricaDeRegras-Windows-x64-portable.zip", "FabricaDeRegras/FabricaDeRegras.exe", "FabricaDeRegras-Setup-x64.exe"}, nil
	case "linux/amd64":
		return platform{"FabricaDeRegras-Linux-x64-portable.tar.gz", "FabricaDeRegras/FabricaDeRegras", ""}, nil
	case "darwin/amd64":
		return platform{"FabricaDeRegras-macOS-x86_64-portable.zip", "FabricaDeRegras.app/Contents/MacOS/FabricaDeRegras", "FabricaDeRegras-macOS-x86_64.pkg"}, nil
	case "darwin/arm64":
		return platform{"FabricaDeRegras-macOS-arm64-portable.zip", "FabricaDeRegras.app/Contents/MacOS/FabricaDeRegras", "FabricaDeRegras-macOS-arm64.pkg"}, nil
	}
	return platform{}, fmt.Errorf("sistema/arquitetura nao homologavel por este pacote: %s/%s", osname, arch)
}
func hashes(r io.Reader) (map[string]string, error) {
	m := map[string]string{}
	s := bufio.NewScanner(r)
	for s.Scan() {
		f := strings.Fields(s.Text())
		if len(f) != 2 {
			return nil, integrity
		}
		h, e := hex.DecodeString(f[0])
		n := strings.TrimPrefix(f[1], "*")
		if e != nil || len(h) != 32 || n == "" || strings.ContainsAny(n, "/\\:") || n == "." || n == ".." || m[n] != "" {
			return nil, integrity
		}
		m[n] = strings.ToLower(f[0])
	}
	if s.Err() != nil || len(m) == 0 {
		return nil, integrity
	}
	return m, nil
}
func check(path, want string) error {
	f, e := os.Open(path)
	if e != nil {
		return e
	}
	defer f.Close()
	h := sha256.New()
	n, e := io.Copy(h, io.LimitReader(f, limit+1))
	if e != nil {
		return e
	}
	if n == 0 || n > limit || hex.EncodeToString(h.Sum(nil)) != want {
		return integrity
	}
	return nil
}

// Atomic downloads; retry only transport failures, 429 and 5xx. Never retry a bad hash with an untrusted source.
func fetch(base, name, dest string, attempts int, delay func(int)) error {
	for i := 0; i < attempts; i++ {
		if i > 0 {
			delay(i)
		}
		logf("Download %s, tentativa %d", name, i+1)
		resp, e := client.Get(base + name)
		if e != nil {
			continue
		}
		code := resp.StatusCode
		if code == 404 || code == 410 {
			resp.Body.Close()
			return unavailable
		}
		if code == 429 || code >= 500 {
			resp.Body.Close()
			continue
		}
		if code != 200 {
			resp.Body.Close()
			return fmt.Errorf("HTTP %d (sem contorno)", code)
		}
		part := dest + ".part"
		f, e := os.OpenFile(part, os.O_CREATE|os.O_TRUNC|os.O_WRONLY, 0600)
		if e != nil {
			resp.Body.Close()
			return e
		}
		n, e := io.Copy(f, io.LimitReader(resp.Body, limit+1))
		ce := f.Close()
		resp.Body.Close()
		if ce != nil {
			os.Remove(part)
			return ce
		}
		if e != nil || n == 0 || (resp.ContentLength >= 0 && resp.ContentLength != n) {
			os.Remove(part)
			continue
		}
		if n > limit {
			os.Remove(part)
			return integrity
		}
		return os.Rename(part, dest)
	}
	return unavailable
}
func wait(i int) { time.Sleep(time.Duration(i*i) * time.Second) }
func acquire(base, local, work, name string, offline bool, delay func(int)) (string, error) {
	// Local offline set is trusted only through its adjacent checksum file. No mixture of manifests.
	for _, source := range []string{"local", "remote"} {
		if source == "remote" && offline {
			break
		}
		var manifest, asset string
		if source == "local" {
			manifest = filepath.Join(local, "SHA256SUMS.txt")
			asset = filepath.Join(local, name)
			if _, e := os.Stat(asset); errors.Is(e, os.ErrNotExist) {
				continue
			} else if e != nil {
				return "", e
			}
			if _, e := os.Stat(manifest); e != nil {
				return "", fmt.Errorf("arquivo local sem manifesto: %w", integrity)
			}
		} else {
			manifest = filepath.Join(work, "SHA256SUMS.txt")
			asset = filepath.Join(work, name)
			if e := fetch(base, "SHA256SUMS.txt", manifest, 3, delay); e != nil {
				return "", e
			}
		}
		f, e := os.Open(manifest)
		if e != nil {
			return "", e
		}
		raw, re := io.ReadAll(io.LimitReader(f, (1<<20)+1))
		if re != nil || len(raw) > 1<<20 {
			f.Close()
			return "", integrity
		}
		m, e := hashes(strings.NewReader(string(raw)))
		f.Close()
		if e != nil {
			return "", e
		}
		want := m[name]
		if want == "" {
			if source == "local" {
				return "", integrity
			}
			return "", unavailable
		}
		if source == "remote" {
			if e = fetch(base, name, asset, 3, delay); e != nil {
				return "", e
			}
		}
		if e = check(asset, want); e != nil {
			return "", e
		}
		logf("SHA-256 validado: %s", name)
		return asset, nil
	}
	return "", unavailable
}

// Staging is a newly created private directory. No links are created until all writes end.
func safePath(root, name string) (string, error) {
	name = strings.TrimSuffix(name, "/")
	if name == "" || strings.ContainsAny(name, "\\:\x00") || strings.HasPrefix(name, "/") {
		return "", integrity
	}
	for _, part := range strings.Split(name, "/") {
		if part == "" || part == "." || part == ".." || strings.TrimRight(part, " .") != part || strings.ContainsAny(part, "<>\"|?*") {
			return "", integrity
		}
		base := strings.ToUpper(strings.SplitN(part, ".", 2)[0])
		if base == "CON" || base == "PRN" || base == "AUX" || base == "NUL" || (len(base) == 4 && (strings.HasPrefix(base, "COM") || strings.HasPrefix(base, "LPT")) && base[3] >= '0' && base[3] <= '9') {
			return "", integrity
		}
		for _, c := range part {
			if c < 32 {
				return "", integrity
			}
		}
	}
	return filepath.Join(root, filepath.FromSlash(name)), nil
}

type archiveLink struct{ name, target string }
type extractor struct {
	root       string
	seen       map[string]bool
	links      []archiveLink
	total      int64
	count      int
	allowLinks bool
}

func (x *extractor) add(name string, mode os.FileMode, size int64, r io.Reader, link string) error {
	p, e := safePath(x.root, name)
	if e != nil {
		return e
	}
	key := strings.ToLower(filepath.ToSlash(p))
	x.count++
	if x.count > 100000 || x.seen[key] {
		return integrity
	}
	x.seen[key] = true
	if mode.IsDir() {
		return os.MkdirAll(p, 0700)
	}
	if mode&os.ModeSymlink != 0 {
		if !x.allowLinks || link == "" || strings.ContainsAny(link, "\\:\x00") || path.IsAbs(link) {
			return integrity
		}
		dest := path.Clean(path.Join(path.Dir(name), link))
		if _, e = safePath(x.root, dest); e != nil {
			return e
		}
		x.links = append(x.links, archiveLink{p, link})
		return nil
	}
	if !mode.IsRegular() || size < 0 || size > limit || x.total > limit-size {
		return integrity
	}
	x.total += size
	if e = os.MkdirAll(filepath.Dir(p), 0700); e != nil {
		return e
	}
	perm := os.FileMode(0600)
	if mode&0111 != 0 {
		perm = 0700
	}
	f, e := os.OpenFile(p, os.O_CREATE|os.O_EXCL|os.O_WRONLY, perm)
	if e != nil {
		return e
	}
	n, e := io.Copy(f, io.LimitReader(r, size+1))
	ce := f.Close()
	if e != nil {
		return e
	}
	if ce != nil {
		return ce
	}
	if n != size {
		return integrity
	}
	return nil
}
func (x *extractor) finish() error {
	// Create all link parents before links, so a link can never redirect a write.
	for _, l := range x.links {
		if e := os.MkdirAll(filepath.Dir(l.name), 0700); e != nil {
			return e
		}
	}
	for _, l := range x.links {
		if e := os.Symlink(filepath.FromSlash(l.target), l.name); e != nil {
			return e
		}
	}
	canonical, e := filepath.EvalSymlinks(x.root)
	if e != nil {
		return e
	}
	for _, l := range x.links {
		p, e := filepath.EvalSymlinks(l.name)
		if e != nil {
			return integrity
		}
		rel, e := filepath.Rel(canonical, p)
		if e != nil || rel == ".." || strings.HasPrefix(rel, ".."+string(os.PathSeparator)) {
			return integrity
		}
		if _, e = os.Stat(p); e != nil {
			return integrity
		}
	}
	return nil
}
func unzip(src, root string, allowLinks bool) error {
	z, e := zip.OpenReader(src)
	if e != nil {
		return e
	}
	defer z.Close()
	x := extractor{root: root, seen: map[string]bool{}, allowLinks: allowLinks}
	for _, f := range z.File {
		if f.UncompressedSize64 > uint64(limit) {
			return integrity
		}
		if f.FileInfo().IsDir() {
			if e = x.add(f.Name, os.ModeDir, 0, nil, ""); e != nil {
				return e
			}
			continue
		}
		r, e := f.Open()
		if e != nil {
			return e
		}
		link := ""
		if f.Mode()&os.ModeSymlink != 0 {
			b, er := io.ReadAll(io.LimitReader(r, 4097))
			if er != nil || len(b) > 4096 {
				r.Close()
				return integrity
			}
			link = string(b)
		}
		e = x.add(f.Name, f.Mode(), int64(f.UncompressedSize64), r, link)
		r.Close()
		if e != nil {
			return e
		}
	}
	return x.finish()
}
func unzipWindows(src, root string) error { return unzip(src, root, false) }
func untar(src, root string) error {
	f, e := os.Open(src)
	if e != nil {
		return e
	}
	defer f.Close()
	g, e := gzip.NewReader(f)
	if e != nil {
		return e
	}
	defer g.Close()
	t := tar.NewReader(g)
	x := extractor{root: root, seen: map[string]bool{}, allowLinks: true}
	for {
		h, e := t.Next()
		if e == io.EOF {
			break
		}
		if e != nil {
			return e
		}
		mode := h.FileInfo().Mode()
		if h.Typeflag != tar.TypeReg && h.Typeflag != tar.TypeRegA && h.Typeflag != tar.TypeDir && h.Typeflag != tar.TypeSymlink {
			return integrity
		}
		if e = x.add(h.Name, mode, h.Size, t, h.Linkname); e != nil {
			return e
		}
	}
	// Force gzip checksum validation; reject extra payload beyond a bounded tar padding allowance.
	n, e := io.Copy(io.Discard, io.LimitReader(g, 1<<20))
	if e != nil {
		return e
	}
	if n >= 1<<20 {
		return integrity
	}
	return x.finish()
}
func run(timeout time.Duration, name string, args ...string) error {
	ctx, cancel := context.WithTimeout(context.Background(), timeout)
	defer cancel()
	cmd := exec.CommandContext(ctx, name, args...)
	cmd.Stdout = logw
	cmd.Stderr = logw
	cmd.Stdin = os.Stdin
	return cmd.Run()
}
func extract(src, stage, osname string) error {
	switch osname {
	case "windows":
		return unzipWindows(src, stage)
	case "linux":
		return untar(src, stage)
	case "darwin":
		return unzip(src, stage, true)
	}
	return unavailable
}
func verify(exe, report string) error {
	os.Remove(report)
	if e := run(4*time.Minute, exe, "--self-test", report); e != nil {
		return e
	}
	b, e := os.ReadFile(report)
	if e != nil {
		return e
	}
	var r struct {
		OK          bool              `json:"ok"`
		TK          bool              `json:"tk"`
		Lab         map[string]string `json:"laboratorio"`
		Analises    int               `json:"analises"`
		Regras      int               `json:"regras"`
		Modalidades []string          `json:"modalidades"`
		Icone       map[string]any    `json:"icone_nativo"`
	}
	if e = json.Unmarshal(b, &r); e != nil {
		return e
	}
	if !r.OK || !r.TK || len(r.Lab) != 8 || r.Analises != 5 || r.Regras < 1 || len(r.Modalidades) != 5 {
		return errors.New("teste funcional incompleto")
	}
	for _, k := range []string{"texto", "numero", "grafo", "tempo", "imagem", "audio", "video", "erro"} {
		if r.Lab[k] != "aprovado" {
			return errors.New("laboratorio reprovado")
		}
	}
	for i, k := range []string{"texto", "imagem", "wav", "flac", "video"} {
		if r.Modalidades[i] != k {
			return errors.New("modalidades incompletas")
		}
	}
	if runtime.GOOS == "windows" {
		for _, k := range []string{"nativo", "small", "big", "shell_readback", "remapeamento_confirmado"} {
			if r.Icone[k] != true {
				return errors.New("icone nativo nao confirmado")
			}
		}
	}
	return nil
}
func installPortable(p platform, src, home, work, osname string) (string, error) {
	if e := os.MkdirAll(home, 0700); e != nil {
		return "", e
	}
	stage, e := os.MkdirTemp(home, ".stage-")
	if e != nil {
		return "", e
	}
	defer os.RemoveAll(stage)
	if e = extract(src, stage, osname); e != nil {
		return "", e
	}
	entry := filepath.FromSlash(p.entry)
	if e = verify(filepath.Join(stage, entry), filepath.Join(work, "smoke-stage.json")); e != nil {
		return "", e
	}
	// New folder, no overwrite of a previous version or user data. Rename only after verified.
	final := filepath.Join(home, "v"+version+"-"+strings.TrimPrefix(filepath.Base(stage), ".stage-"))
	if e = os.Rename(stage, final); e != nil {
		return "", e
	}
	exe := filepath.Join(final, entry)
	if e = verify(exe, filepath.Join(work, "smoke-final.json")); e != nil {
		os.RemoveAll(final)
		return "", e
	}
	return exe, nil
}
func recordActive(root, exe string) error {
	f, e := os.CreateTemp(root, ".active-")
	if e != nil {
		return e
	}
	defer os.Remove(f.Name())
	_, e = f.WriteString(exe + "\n")
	if e == nil {
		e = f.Sync()
	}
	ce := f.Close()
	if e != nil {
		return e
	}
	if ce != nil {
		return ce
	}
	return os.Rename(f.Name(), filepath.Join(root, "ativo.txt"))
}
func execute() (ret error) {
	local := flag.String("local", "", "pasta com pacotes e SHA256SUMS.txt")
	offline := flag.Bool("offline", true, "usa somente pacotes locais; rede apenas por opcao explicita --offline=false")
	noLaunch := flag.Bool("no-launch", false, "verifica sem abrir")
	verifyOnly := flag.Bool("verify-installed", false, "autoteste da versao ativa, sem rede")
	selected := flag.String("exe", "", "caminho opcional para verificar executavel confiavel")
	flag.Parse()
	p, e := target(runtime.GOOS, runtime.GOARCH)
	if e != nil {
		return e
	}
	home, e := os.UserHomeDir()
	if e != nil {
		return e
	}
	root := filepath.Join(home, "FabricaDeRegras")
	if e = os.MkdirAll(root, 0700); e != nil {
		return e
	}
	lf, e := os.OpenFile(filepath.Join(root, "instalacao.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0600)
	if e != nil {
		return e
	}
	defer lf.Close()
	logw = io.MultiWriter(os.Stdout, lf)
	defer func() {
		if ret != nil {
			logf("Falha: %v", ret)
		}
		logw = os.Stdout
	}()
	work, e := os.MkdirTemp(root, "diagnostico-")
	if e != nil {
		return e
	}
	logf("Instalacao %s %s/%s; diagnostico %s", version, runtime.GOOS, runtime.GOARCH, work)
	if *verifyOnly {
		exe := *selected
		if exe == "" {
			b, e := os.ReadFile(filepath.Join(root, "ativo.txt"))
			if e != nil {
				return e
			}
			exe = strings.TrimSuffix(string(b), "\n")
		}
		if !filepath.IsAbs(exe) {
			return errors.New("caminho do executavel deve ser absoluto")
		}
		if e := verify(exe, filepath.Join(work, "smoke-verificacao.json")); e != nil {
			return e
		}
		logf("VERIFICACAO APROVADA: %s", exe)
		return nil
	}
	if *selected != "" {
		return errors.New("--exe requer --verify-installed")
	}
	if *local == "" {
		self, e := os.Executable()
		if e != nil {
			return e
		}
		*local = filepath.Dir(self)
		if _, e = os.Stat(filepath.Join(*local, "SHA256SUMS.txt")); errors.Is(e, os.ErrNotExist) {
			*local = filepath.Join(*local, "downloads")
		}
	}
	src, e := acquire(repo, *local, work, p.archive, *offline, wait)
	if e != nil {
		if errors.Is(e, unavailable) && p.native != "" {
			logf("Portable indisponivel. Alternativa: instalador nativo verificado, requer sua confirmacao.")
			native, ne := acquire(repo, *local, work, p.native, *offline, wait)
			if ne != nil {
				return ne
			}
			logf("Alternativa nativa verificada em %s. A instalacao exige confirmacao manual; nao altera a versao ativa automaticamente.", native)
			return errors.New("alternativa nativa disponivel; instalacao ainda nao confirmada")
		}
		return e
	}
	exe, e := installPortable(p, src, root, work, runtime.GOOS)
	if e != nil {
		return e
	}

	if strings.HasPrefix(src, work+string(os.PathSeparator)) {
		os.Remove(src)
	}
	if e = recordActive(root, exe); e != nil {
		return e
	}
	logf("INSTALACAO VERIFICADA: %s", exe)
	if !*noLaunch {
		return exec.Command(exe).Start()
	}
	return nil
}
func main() {
	if e := execute(); e != nil {
		fmt.Fprintln(os.Stderr, "Falha:", e)
		os.Exit(1)
	}
}
