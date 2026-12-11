# Rule Factory — MRE 31.6.0

[Português](README.md) · [English presentation](index.en.html) · [GitHub](https://github.com/douglascorreacavasso/F-brica-de-Regras)

![Logo](assets/icone.svg)

Concept and development: **Douglas Corrêa Cavasso**, with AI assistance. Contact: douglas.cavasso@opet.edu.br.

## Purpose
A local desktop knowledge-engineering application. Discover and store candidate propositional, numerical, graph and temporal rules from text and structured examples, plus technical profiles of image, audio and video files. Export candidate evidence as JSON; no automatic authority or completed NERAEL integration. The database is local SQLite.

## Windows x64
Extract the complete repository ZIP, then run `Instalar_Windows.exe` at its root (or `INSTALAR_WINDOWS.bat`). This is an online installer with the application source embedded, not a fully offline frozen package. It discovers or downloads an official Python runtime, prepares an isolated environment, installs compatible libraries, runs tests, and activates the candidate. No manual developer-tool installation is required. Use `ABRIR_WINDOWS.bat` to start and `VERIFICAR_WINDOWS.bat` to verify. [SHA-256](downloads/SHA256-Windows.txt).

Installation and verification were successful on a GitHub Windows runner for the existing binary. This is not clean consumer Windows 10/11 certification, nor a guarantee of success on every computer. No final Linux/macOS package or offline Windows installer is currently approved. Do not bypass security protections. See [validation status](documentos/HOMOLOGACAO.md).

## Usage
Open the workspace, import files (maximum 64 MiB each), choose a target field for tables when applicable, inspect rules and evidence, and export the local database. The optional help and lesson buttons provide eight isolated real test scenarios. The current application UI and lessons are in Portuguese; complete English localization is outstanding.

![Historical real workspace screenshot](docs/capturas/mre31_2_normal.png)

[Architecture (Portuguese)](docs/ARQUITETURA.md) · [User guide](docs/USO.md) · [Beta tester guide](docs/BETA_TESTER.md) · [Changelog](CHANGELOG.md) · [Rights](DIREITOS.md).

## Development
Source: PROGRAMA; packaging: instalador and scripts; CI: .github/workflows; historical evidence: docs. Do not treat build scripts as end-user installers. No new license is assigned without the owner's authorization.
