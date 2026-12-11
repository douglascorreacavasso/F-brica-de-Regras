# Validação da distribuição

Registros históricos: `PROGRAMA/RESULTADOS/` e `docs/historico/LEIA_ME_V31.md`. A bancada MRE31 registrou 100.000 ciclos e 1.700.000 verificações aprovadas. A reorganização não repete essa contagem: ela testa a distribuição e as regressões relevantes.

Reproduzir a suíte de motores (da raiz):

```sh
cd PROGRAMA
python -m unittest test_evidencia test_descoberta test_fabrica_v29 test_motores_v28_1 test_laboratorio
```

GUI virtual Linux: `cd PROGRAMA && xvfb-run -a python test_interface_virtual.py`.
Smoke test do código: `cd PROGRAMA && xvfb-run -a python desktop.py --self-test /tmp/mre-smoke.json`.
Bancada longa: `cd PROGRAMA && python bancada_v31.py --ciclos 100000 --workers 4 --saida RESULTADOS/nova_rodada_v31.json`.

A automação Windows faz teste adicional do pacote congelado e da instalação/desinstalação; consultar `docs/GITHUB.md`. Não confundir aprovação do código em Linux com homologação de instalador Windows. Resultados efetivamente obtidos nesta reorganização estão em `PROGRAMA/RESULTADOS/distribuicao_31_0_1.txt`.

## Atualização 31.1.0

58 testes unitários/de integração, oito cenários sintéticos, teste da interface e smoke test local aprovados. Os motores históricos permanecem inalterados; não foi repetida a bancada de 100 mil ciclos nesta atualização de interface. Veja `PROGRAMA/RESULTADOS/distribuicao_31_1_0.json`. Windows real e ícone da barra de tarefas pendentes de homologação.

## Atualização 31.2.0

58 testes unitários/de integração aprovados. Teste da GUI por acionamento real de botões: abertura direta, ajuda e aula opcionais, retorno à tela anterior, importação durante consulta à ajuda, preservação de resultados, oito cenários, relatório e isolamento. Capturas reais em Linux virtual 1240×800 e 960×680 em `docs/capturas/`. Veja `PROGRAMA/RESULTADOS/testes_v31_2.txt` e `interface_v31_2.txt`. Motores preservados, sem nova bancada massiva. A compilação e a barra de tarefas no Windows permanecem pendentes.
