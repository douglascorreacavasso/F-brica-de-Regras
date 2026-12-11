package main

import (
	"os"
	"strings"
	"syscall"
	"unsafe"
)

func fail(err error) {
	msg, _ := syscall.UTF16PtrFromString(err.Error())
	title, _ := syscall.UTF16PtrFromString("Fábrica de Regras")
	syscall.NewLazyDLL("user32.dll").NewProc("MessageBoxW").Call(0, uintptr(unsafe.Pointer(msg)), uintptr(unsafe.Pointer(title)), 0x10)
	os.Exit(1)
}
func cleanEnv() []string {
	e := []string{}
	for _, v := range os.Environ() {
		k := strings.ToUpper(strings.SplitN(v, "=", 2)[0])
		if k != "PYTHONHOME" && k != "PYTHONPATH" && k != "PYTHONOPTIMIZE" {
			e = append(e, v)
		}
	}
	return append(e, "PYTHONUTF8=1", "PYTHONNOUSERSITE=1")
}
