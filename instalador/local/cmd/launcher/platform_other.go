//go:build !windows

package main

import (
	"fmt"
	"os"
)

func fail(err error)     { fmt.Fprintln(os.Stderr, err); os.Exit(1) }
func cleanEnv() []string { return os.Environ() }
