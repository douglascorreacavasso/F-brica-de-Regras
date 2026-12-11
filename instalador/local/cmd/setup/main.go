// Standalone Windows online setup. No dependency on a GitHub Release.
package main

import (
	"archive/zip"
	"bytes"
	"context"
	"crypto/sha256"
	_ "embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"time"
)

//go:embed payload.zip
var payload []byte

//go:embed launcher.exe
var launcher []byte

const version = "31.6.0"
const runtimeURL = "https://www.python.org/ftp/python/3.13.17/python-3.13.17-amd64.exe"
const runtimeHash = "5da012101ba2e17113a9a1cd901e9ce1441086f2b7ecb5de06ec94163899a190"

var profiles = [][]string{
	{"numpy==2.2.6", "scipy==1.15.3", "Pillow==11.3.0", "opencv-python-headless==4.12.0.88", "soundfile==0.13.1"},
	{"numpy==1.26.4", "scipy==1.13.1", "Pillow==11.3.0", "opencv-python-headless==4.11.0.86", "soundfile==0.13.1"},
}
var tests = []string{"test_evidencia", "test_descoberta", "test_fabrica_v29", "test_motores_v28_1", "test_laboratorio"}

type state struct {
	Python  string `json:"python"`
	App     string `json:"app"`
	Version string `json:"version"`
	Profile int    `json:"profile"`
}
type probeResult struct {
	Exe     string `json:"exe"`
	Version []int  `json:"version"`
	Bits    int    `json:"bits"`
	Tk      bool   `json:"tk"`
}
type runner func(string, string, []string, time.Duration) error

func envClean() []string {
	e := []string{}
	for _, v := range os.Environ() {
		k := strings.ToUpper(strings.SplitN(v, "=", 2)[0])
		if strings.HasPrefix(k, "PIP_") || strings.HasPrefix(k, "PYTHON") {
			continue
		}
		e = append(e, v)
	}
	return append(e, "PYTHONUTF8=1", "PYTHONIOENCODING=utf-8", "PYTHONNOUSERSITE=1", "PIP_CONFIG_FILE="+os.DevNull, "PIP_DISABLE_PIP_VERSION_CHECK=1", "PIP_NO_INPUT=1")
}
func execute(log io.Writer) runner {
	return func(dir, file string, args []string, timeout time.Duration) error {
		fmt.Fprintf(log, "\n>>> %s %q\n", file, args)
		ctx, cancel := context.WithTimeout(context.Background(), timeout)
		defer cancel()
		c := exec.CommandContext(ctx, file, args...)
		c.Dir = dir
		c.Env = envClean()
		c.Stdout = log
		c.Stderr = log
		err := c.Run()
		if ctx.Err() != nil {
			return fmt.Errorf("tempo limite: %s: %w", file, ctx.Err())
		}
		if err != nil {
			return fmt.Errorf("%s: %w", file, err)
		}
		return nil
	}
}
func probe(file string, args ...string) (probeResult, error) {
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	code := "import sys,struct,json,tkinter,sqlite3,venv;print(json.dumps(dict(exe=sys.executable,version=list(sys.version_info[:3]),bits=struct.calcsize('P')*8,tk=True)))"
	c := exec.CommandContext(ctx, file, append(args, "-I", "-c", code)...)
	c.Env = envClean()
	b, e := c.Output()
	var p probeResult
	if e != nil {
		return p, e
	}
	if e = json.Unmarshal(bytes.TrimSpace(b), &p); e != nil {
		return p, e
	}
	if len(p.Version) != 3 || p.Version[0] != 3 || p.Version[1] < 11 || p.Version[1] > 13 || p.Bits != 64 || !p.Tk || !filepath.IsAbs(p.Exe) {
		return p, errors.New("runtime incompatível")
	}
	return p, nil
}
func discover(root string) []probeResult {
	var found []probeResult
	seen := map[string]bool{}
	add := func(file string, args ...string) {
		if p, e := probe(file, args...); e == nil && !seen[strings.ToLower(p.Exe)] {
			seen[strings.ToLower(p.Exe)] = true
			found = append(found, p)
		}
	}
	add(filepath.Join(root, "runtime-3.13.17", "python.exe"))
	for _, minor := range []string{"313", "312", "311"} {
		for _, base := range []string{filepath.Join(os.Getenv("LOCALAPPDATA"), "Programs", "Python"), os.Getenv("ProgramFiles"), os.Getenv("ProgramW6432")} {
			if base != "" {
				add(filepath.Join(base, "Python"+minor, "python.exe"))
			}
		}
	}
	if py, e := exec.LookPath("py.exe"); e == nil && !strings.Contains(strings.ToLower(py), "windowsapps") {
		for _, v := range []string{"-3.13", "-3.12", "-3.11"} {
			add(py, v)
		}
	}
	if py, e := exec.LookPath("python.exe"); e == nil && !strings.Contains(strings.ToLower(py), "windowsapps") {
		add(py)
	}
	return found
}
func verifiedDownload(client *http.Client, url, expected, dest string, attempts int, wait func(time.Duration)) error {
	var last error
	for i := 0; i < attempts; i++ {
		if i > 0 {
			wait(time.Duration(i) * time.Second)
		}
		err := func() error {
			resp, e := client.Get(url)
			if e != nil {
				return e
			}
			defer resp.Body.Close()
			if resp.StatusCode != 200 {
				return fmt.Errorf("HTTP %d", resp.StatusCode)
			}
			f, e := os.CreateTemp(filepath.Dir(dest), "download-*.tmp")
			if e != nil {
				return e
			}
			tmp := f.Name()
			defer os.Remove(tmp)
			h := sha256.New()
			n, e := io.Copy(io.MultiWriter(f, h), io.LimitReader(resp.Body, 100<<20))
			ce := f.Close()
			if e != nil {
				return e
			}
			if ce != nil {
				return ce
			}
			if n >= 100<<20 {
				return errors.New("arquivo excessivo")
			}
			if hex.EncodeToString(h.Sum(nil)) != expected {
				return errIntegrity
			}
			return os.Rename(tmp, dest)
		}()
		if err == nil {
			return nil
		}
		last = err
		if errors.Is(err, errIntegrity) {
			return err
		}
	}
	return fmt.Errorf("download falhou após %d tentativas: %w", attempts, last)
}

var errIntegrity = errors.New("SHA-256 incorreto: arquivo não executado")

func installPython(root string, run runner, log io.Writer) (probeResult, error) {
	dest := filepath.Join(root, "runtime-3.13.17")
	exe := filepath.Join(root, "python-3.13.17-amd64.exe")
	if p, e := probe(filepath.Join(dest, "python.exe")); e == nil {
		return p, nil
	}
	if b, e := os.ReadFile(exe); e != nil || fmt.Sprintf("%x", sha256.Sum256(b)) != runtimeHash {
		os.Remove(exe)
		fmt.Fprintln(log, "Baixando Python oficial 3.13.17 (com SHA-256 fixo)...")
		client := &http.Client{Timeout: 3 * time.Minute, CheckRedirect: func(req *http.Request, via []*http.Request) error {
			if req.URL.Scheme != "https" || req.URL.Hostname() != "www.python.org" || len(via) > 5 {
				return errors.New("redirecionamento não autorizado")
			}
			return nil
		}}
		if e = verifiedDownload(client, runtimeURL, runtimeHash, exe, 3, time.Sleep); e != nil {
			return probeResult{}, e
		}
	}
	args := []string{"/quiet", "InstallAllUsers=0", "PrependPath=0", "Include_launcher=0", "Include_test=0", "Include_doc=0", "Include_pip=1", "Include_tcltk=1", "Include_exe=1", "Include_lib=1", "Shortcuts=0", "TargetDir=" + dest, "/log", filepath.Join(root, "python-setup.log")}
	err := run(root, exe, args, 15*time.Minute)
	// Python's installer may return a reboot/maintenance code. Require an actual usable runtime, not an empty exit code.
	if p, e := probe(filepath.Join(dest, "python.exe")); e == nil {
		return p, nil
	}
	if err != nil {
		return probeResult{}, err
	}
	return probeResult{}, errors.New("Python instalado sem runtime funcional no destino esperado; consulte python-setup.log")
}
func unpack(data []byte, dest string) error {
	z, e := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if e != nil {
		return e
	}
	for _, f := range z.File {
		if !filepath.IsLocal(filepath.FromSlash(f.Name)) || strings.Contains(f.Name, "\\") || f.Mode()&os.ModeSymlink != 0 {
			return errors.New("entrada inválida no pacote")
		}
		target := filepath.Join(dest, filepath.FromSlash(f.Name))
		if f.FileInfo().IsDir() {
			if e = os.MkdirAll(target, 0755); e != nil {
				return e
			}
			continue
		}
		if e = os.MkdirAll(filepath.Dir(target), 0755); e != nil {
			return e
		}
		in, e := f.Open()
		if e != nil {
			return e
		}
		out, e := os.OpenFile(target, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0644)
		if e != nil {
			in.Close()
			return e
		}
		_, e = io.Copy(out, in)
		c1 := out.Close()
		c2 := in.Close()
		if e != nil {
			return e
		}
		if c1 != nil {
			return c1
		}
		if c2 != nil {
			return c2
		}
	}
	return nil
}
func verify(s state, run runner, full bool) error {
	app := filepath.Join(s.App, "PROGRAMA")
	if full {
		args := append([]string{"-X", "utf8", "-m", "unittest"}, tests...)
		if e := run(app, s.Python, args, 5*time.Minute); e != nil {
			return e
		}
	}
	report := filepath.Join(s.App, "autoteste.json")
	os.Remove(report)
	if e := run(app, s.Python, []string{"-X", "utf8", filepath.Join(app, "desktop.py"), "--self-test", report}, 5*time.Minute); e != nil {
		return e
	}
	b, e := os.ReadFile(report)
	if e != nil {
		return e
	}
	var r struct {
		Ok          bool              `json:"ok"`
		Analises    int               `json:"analises"`
		Laboratorio map[string]string `json:"laboratorio"`
	}
	if e = json.Unmarshal(b, &r); e != nil {
		return e
	}
	if !r.Ok || r.Analises != 5 || len(r.Laboratorio) != 8 {
		return errors.New("autoteste incompleto")
	}
	for _, v := range r.Laboratorio {
		if v != "aprovado" {
			return errors.New("cenário didático reprovado")
		}
	}
	return nil
}
func attempt(root string, p probeResult, index int, run runner) (s state, err error) {
	stage, e := os.MkdirTemp(filepath.Join(root, "versoes"), version+"-")
	if e != nil {
		return s, e
	}
	defer func() {
		if err != nil {
			os.RemoveAll(stage)
		}
	}()
	if err = unpack(payload, stage); err != nil {
		return s, err
	}
	venv := filepath.Join(stage, "env")
	if err = run(stage, p.Exe, []string{"-X", "utf8", "-m", "venv", venv}, 5*time.Minute); err != nil {
		return s, err
	}
	py := filepath.Join(venv, "Scripts", "python.exe")
	if runtime.GOOS != "windows" {
		py = filepath.Join(venv, "bin", "python")
	}
	wheels := filepath.Join(stage, "wheels")
	if err = os.Mkdir(wheels, 0755); err != nil {
		return s, err
	}
	download := append([]string{"-m", "pip", "--isolated", "download", "--index-url", "https://pypi.org/simple", "--only-binary=:all:", "--retries", "3", "--timeout", "30", "-d", wheels}, profiles[index]...)
	if err = run(stage, py, download, 20*time.Minute); err != nil {
		return s, err
	}
	args := append([]string{"-m", "pip", "--isolated", "install", "--no-index", "--find-links", wheels, "--only-binary=:all:"}, profiles[index]...)
	if err = run(stage, py, args, 10*time.Minute); err != nil {
		return s, err
	}
	if err = run(stage, py, []string{"-m", "pip", "check"}, time.Minute); err != nil {
		return s, err
	}
	s = state{py, stage, version, index}
	if err = verify(s, run, true); err != nil {
		return s, err
	}
	if err = verify(s, run, false); err != nil {
		return s, err
	}
	os.RemoveAll(wheels)
	return s, nil
}
func selectProfile(root string, p probeResult, run runner, log io.Writer) (state, error) {
	var last error
	for i := range profiles {
		if p.Version[1] == 13 && i == 1 {
			continue
		}
		fmt.Fprintf(log, "Testando Python %v, perfil %d\n", p.Version, i+1)
		s, e := attempt(root, p, i, run)
		if e == nil {
			return s, nil
		}
		fmt.Fprintf(log, "Perfil reprovado: %v\n", e)
		last = e
	}
	return state{}, last
}
func atomicWrite(path string, b []byte) error {
	f, e := os.CreateTemp(filepath.Dir(path), ".novo-")
	if e != nil {
		return e
	}
	tmp := f.Name()
	defer os.Remove(tmp)
	if _, e = f.Write(b); e != nil {
		f.Close()
		return e
	}
	if e = f.Sync(); e != nil {
		f.Close()
		return e
	}
	if e = f.Close(); e != nil {
		return e
	}
	return os.Rename(tmp, path)
}
func activate(root string, s state) error {
	// Keep the active state unchanged until the validated candidate is ready.
	path := filepath.Join(root, "FabricaDeRegras.exe")
	if _, e := os.Stat(path); os.IsNotExist(e) {
		if e = atomicWrite(path, launcher); e != nil {
			return e
		}
	} else if e != nil {
		return e
	}
	b, e := json.MarshalIndent(s, "", "  ")
	if e != nil {
		return e
	}
	return atomicWrite(filepath.Join(root, "ativo.json"), b)
}
func current(root string) (state, error) {
	var s state
	b, e := os.ReadFile(filepath.Join(root, "ativo.json"))
	if e != nil {
		return s, e
	}
	e = json.Unmarshal(b, &s)
	return s, e
}
func shortcut(root string, log io.Writer) {
	// Shortcut creation does not decide whether the functional installation is valid.
	ps := `$ErrorActionPreference='Stop'; $w=New-Object -ComObject WScript.Shell; $dir=[Environment]::GetFolderPath('Programs'); $s=$w.CreateShortcut((Join-Path $dir 'Fabrica de Regras.lnk')); $s.TargetPath=$env:MRE_SETUP_LAUNCHER; $s.WorkingDirectory=$env:MRE_SETUP_ROOT; $s.IconLocation=$env:MRE_SETUP_ICON; $s.Save()`
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, "powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps)
	cmd.Env = append(envClean(), "MRE_SETUP_LAUNCHER="+filepath.Join(root, "FabricaDeRegras.exe"), "MRE_SETUP_ROOT="+root, "MRE_SETUP_ICON="+filepath.Join(root, "icone.ico")+",0")
	cmd.Stdout = log
	cmd.Stderr = log
	if e := cmd.Run(); e != nil {
		fmt.Fprintf(log, "Atalho não criado: %v. Abra o executável instalado diretamente.\n", e)
	}
}
func install(root string, run runner, log io.Writer, privateOnly bool) (state, error) {
	if e := os.MkdirAll(filepath.Join(root, "versoes"), 0755); e != nil {
		return state{}, e
	}
	var last error
	tried := map[string]bool{}
	var candidates []probeResult
	if !privateOnly {
		candidates = discover(root)
	}
	for _, p := range candidates {
		tried[strings.ToLower(p.Exe)] = true
		s, e := selectProfile(root, p, run, log)
		if e == nil {
			return s, nil
		}
		last = e
	}
	fmt.Fprintln(log, "Preparando runtime oficial privado...")
	p, e := installPython(root, run, log)
	if e != nil {
		return state{}, fmt.Errorf("runtime oficial: %w; ambiente anterior: %v", e, last)
	}
	if tried[strings.ToLower(p.Exe)] {
		return state{}, fmt.Errorf("runtime privado já testado; nenhum perfil aprovado: %v", last)
	}
	s, e := selectProfile(root, p, run, log)
	if e != nil {
		return state{}, fmt.Errorf("nenhum perfil aprovado: %w", e)
	}
	return s, nil
}
func main() {
	noLaunch := flag.Bool("no-launch", false, "instalar sem abrir")
	check := flag.Bool("verify", false, "verificar a versão instalada")
	privateOnly := flag.Bool("private-runtime", false, "usar apenas o runtime privado oficial")
	flag.Parse()
	if runtime.GOOS != "windows" || runtime.GOARCH != "amd64" {
		fmt.Fprintln(os.Stderr, "Este instalador é para Windows x64.")
		os.Exit(2)
	}
	root := filepath.Join(os.Getenv("LOCALAPPDATA"), "FabricaDeRegras", "instalacao-local")
	if os.Getenv("LOCALAPPDATA") == "" {
		fmt.Fprintln(os.Stderr, "LOCALAPPDATA ausente")
		os.Exit(2)
	}
	if e := os.MkdirAll(root, 0755); e != nil {
		fmt.Fprintln(os.Stderr, e)
		os.Exit(1)
	}
	f, e := os.OpenFile(filepath.Join(root, "instalacao.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0600)
	if e != nil {
		fmt.Fprintln(os.Stderr, e)
		os.Exit(1)
	}
	defer f.Close()
	log := io.MultiWriter(os.Stdout, f)
	fmt.Fprintf(log, "Fábrica de Regras %s | %s\n", version, time.Now().Format(time.RFC3339))
	fmt.Fprintln(log, "Log:", f.Name())
	run := execute(log)
	if *check {
		s, e := current(root)
		if e == nil {
			e = verify(s, run, true)
		}
		if e != nil {
			fmt.Fprintln(log, "Verificação reprovada:", e)
			os.Exit(1)
		}
		fmt.Fprintln(log, "Verificação aprovada.")
		return
	}
	// Lock directory prevents two concurrent installers from racing the active pointer.
	lock := filepath.Join(root, "instalando.lock")
	if e = os.Mkdir(lock, 0700); e != nil {
		fmt.Fprintln(log, "Instalação concorrente ou interrompida. Feche outros instaladores; se nenhum estiver aberto, remova:", lock)
		os.Exit(1)
	}
	code := func() int {
		defer os.Remove(lock)
		s, e := install(root, run, log, *privateOnly)
		if e != nil {
			fmt.Fprintln(log, "Instalação não concluída:", e)
			return 1
		}
		ico, e := os.ReadFile(filepath.Join(s.App, "assets", "icone.ico"))
		if e == nil {
			e = atomicWrite(filepath.Join(root, "icone.ico"), ico)
		}
		if e == nil {
			e = activate(root, s)
		}
		if e != nil {
			fmt.Fprintln(log, "Falha ao ativar:", e)
			return 1
		}
		shortcut(root, log)
		fmt.Fprintln(log, "Instalação concluída e autoteste aprovado. Programa:", filepath.Join(root, "FabricaDeRegras.exe"))
		if !*noLaunch {
			cmd := exec.Command(filepath.Join(root, "FabricaDeRegras.exe"))
			if e = cmd.Start(); e != nil {
				fmt.Fprintln(log, "Falha ao abrir:", e)
				return 1
			}
			cmd.Process.Release()
		}
		return 0
	}()
	if code != 0 && !*noLaunch {
		fmt.Fprintln(log, "Consulte o log de instalação indicado acima. Pressione Enter para fechar.")
		fmt.Scanln()
	}
	os.Exit(code)
}
