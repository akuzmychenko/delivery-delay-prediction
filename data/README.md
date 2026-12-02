# Dane źródłowe

**DataCo SMART Supply Chain for Big Data Analysis**, Fabian Constante, Fernando Silva i António Pereira, 2019, wersja 5, DOI 10.17632/8gx2fvg2k6.5. [Rekord Mendeley Data](https://data.mendeley.com/datasets/8gx2fvg2k6/5) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

1. Pobierz [DataCoSupplyChainDataset.csv](https://data.mendeley.com/public-files/datasets/8gx2fvg2k6/files/72784be5-36d3-44fe-b75d-0edbf1999f65/file_downloaded) oraz [DescriptionDataCoSupplyChain.csv](https://data.mendeley.com/public-files/datasets/8gx2fvg2k6/files/29dc7b05-dda6-4834-8354-5b5cc44430df/file_downloaded).
2. Umieść oba pliki w folderze `data/raw/` w projekcie. Dziennik clickstream nie jest potrzebny.
3. Otwórz notebook EDA. Czyta on oryginalny plik w kodowaniu Latin-1 i zapisuje zagregowane wyniki w `results/`.

| Plik oryginalny | SHA-256 |
|---|---|
| DataCoSupplyChainDataset.csv | `fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6` |
| DescriptionDataCoSupplyChain.csv | `9828e34669bd6d77e3b4463364cc44a5d52446b5e246fc258758cfe592566c4b` |

Oryginalny plik obejmuje 180 519 pozycji, 53 kolumny i 65 752 zamówienia. Notebook dzieli zamówienia według dat, weryfikuje schemat i agreguje kwalifikowane pozycje do poziomu zamówienia. Udostępniane tabele obejmują wartości zagregowane. Foldery `data/raw/` i `data/processed/` są wykluczone z kontroli wersji.

Notebook 02 korzysta z granic zapisanych w `split_config.json`. Tworzy lokalnie cztery CSV w `data/processed/`. Nazwy zaczynają się od `train_` lub `threshold_validation_` i kończą na `with_plan.csv` lub `without_plan.csv`. Każdy ma jeden wiersz na zamówienie. Zestawy używają etykiety `is_late`, a `feature_sets.json` rozdziela cechy, etykietę i metadane. Notebook 04 odczytuje test z oryginalnego CSV i zapisuje wyniki zbiorcze w `results/`.
