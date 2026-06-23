# Topologie procesorow kwantowych jako sieci zlozone

Projekt bada, jak rozmieszczenie tej samej liczby polaczen miedzy qubitami
wplywa na metryki sieciowe i koszt mapowania obwodow kwantowych.

## Stale zalozenia

- `N = 36` wezlow, czyli qubitow fizycznych.
- `E = 72` krawedzi, czyli bezposrednich polaczen dwukubitowych.
- Sredni stopien kazdej glownej topologii: `<k> = 4`.
- Grafy niespojne nie wchodza do glownych wynikow.
- Dla modeli losowych wyniki sa liczone po seedach, a nie z jednej realizacji.

## Struktura projektu

- `src/` - kod zrodlowy projektu.
- `tests/` - testy automatyczne.
- `data/graphs/` - zapisane topologie grafowe.
- `data/circuits/` - wygenerowane obwody testowe.
- `results/metrics/` - tabele walidacji, metryk i kosztow.
- `results/plots/` - wykresy porownawcze.
- `notebooks/` - analiza eksploracyjna.
- `report/` - raport koncowy.
- `docs/superpowers/` - specyfikacje i plany pracy.

## Srodowisko

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Weryfikacja

```powershell
python -m pytest
```

## Decyzje techniczne etapu 1

- Format grafow: GraphML.
- Format tabel wynikowych: CSV.
- Nazwy artefaktow: `{topology}_{variant}_seed{seed}_{artifact}.{ext}`.
- Domyslny seed: `42`.
- Seedy dla realizacji losowych: `0..49`.
- Framework kwantowy do kolejnych etapow: Qiskit.

## Pelny pipeline projektu

```powershell
python -m src.pipeline
```

Pipeline generuje pelny zestaw grafow, tabele walidacji i metryk, obwody interakcji, estymowane koszty mapowania, krzywe odpornosci, korelacje, scatter ploty, wykresy w `results/plots/`, reprezentatywna probke transpilacji Qiskit w `results/metrics/qiskit_mapping_sample.csv`, obwody QPY w `data/circuits/compiled_qiskit/` oraz raport `report/final_report.md`.

Uwaga: koszt mapowania jest liczony deterministycznym estymatorem najkrotszych sciezek/SWAP. Pelna transpilacja Qiskit jest opisana jako ograniczenie w raporcie, bo dla calego zestawu realizacji bylaby zbyt kosztowna czasowo.
