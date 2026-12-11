package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
)

type state struct {
	Python string `json:"python"`
	App    string `json:"app"`
}

func main() {
	exe, err := os.Executable()
	if err != nil {
		fail(err)
		return
	}
	raw, err := os.ReadFile(filepath.Join(filepath.Dir(exe), "ativo.json"))
	if err != nil {
		fail(err)
		return
	}
	var s state
	if err = json.Unmarshal(raw, &s); err != nil {
		fail(err)
		return
	}
	script := filepath.Join(s.App, "PROGRAMA", "desktop.py")
	if _, err = os.Stat(script); err != nil {
		fail(err)
		return
	}
	py := filepath.Join(filepath.Dir(s.Python), "pythonw.exe")
	if _, err = os.Stat(py); err != nil {
		py = s.Python
	}
	log, err := os.OpenFile(filepath.Join(filepath.Dir(exe), "execucao.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0600)
	if err != nil {
		fail(err)
		return
	}
	defer log.Close()
	cmd := exec.Command(py, "-X", "utf8", script)
	cmd.Dir = s.App
	cmd.Env = cleanEnv()
	cmd.Stdout = log
	cmd.Stderr = log
	if err = cmd.Run(); err != nil {
		fail(fmt.Errorf("Falha ao abrir a Fabrica de Regras: %w. Consulte execucao.log.", err))
	}
}
