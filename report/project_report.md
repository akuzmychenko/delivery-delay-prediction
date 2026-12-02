# Predykcja opóźnień dostaw z wykorzystaniem metod uczenia maszynowego w zarządzaniu łańcuchem dostaw

**Zakres empiryczny** — predykcja opóźnionej wysyłki na podstawie danych DataCo  
**Tytuł angielski** — Delivery Delay Prediction – Machine Learning for Supply Chain & ERP Analytics  
**Przedmiot** — Podstawy sztucznej inteligencji, Uniwersytet Ekonomiczny w Poznaniu

## Autorzy projektu

**Andrii Kuzmychenko · projekt indywidualny** — określenie tematu, źródła danych, wymagań i zakresu analizy oraz decyzje o przejściu między etapami projektu. W przygotowaniu notebooków, uruchomieniu eksperymentów, weryfikacji wyników i redakcji raportu wykorzystano pomoc Codex.

## Opis problemu

Pracownik logistyki może zweryfikować tylko część zamówień przed rozpoczęciem realizacji. Spóźniona reakcja zmniejsza czas na sprawdzenie dostępności towaru, zmianę planu wysyłki lub uzgodnienie terminu z klientem. Zbyt duża liczba alertów zwiększa nakład pracy. Celem jest uporządkowanie zamówień według ryzyka przekroczenia planowanego czasu wysyłki i wskazanie tych, które warto sprawdzić w pierwszej kolejności.

Projekt traktuje to zadanie jako **nadzorowaną klasyfikację binarną**. Jednostką predykcji jest zamówienie. Przy potwierdzeniu można wykorzystać informacje o pozycjach, ilości, kierunku i pierwotnym planie wysyłki, o ile stan tych informacji da się odtworzyć z chwili predykcji. W DataCo czas złożenia zamówienia stanowi przybliżenie chwili potwierdzenia. Wynikiem jest ocena ryzyka i decyzja o alercie przy ustalonym progu.

**Pytanie badawcze.** Czy na podstawie informacji dostępnych przed rozpoczęciem realizacji zamówienia można wskazać ryzyko wysyłki po planowanym terminie z jakością użyteczną przy ograniczonej przepustowości zespołu?

Pytania szczegółowe:

1. Które cechy zamówienia w największym stopniu wspierają ranking ryzyka?
2. Który klasyfikator najlepiej porządkuje zamówienia, a który wykrywa najwięcej opóźnień przy zadanym limicie alertów?
3. Czy drzewo lub las losowy dają praktyczną przewagę względem regresji logistycznej?
4. Jak włączyć taki wynik do ręcznej weryfikacji zamówień w procesie ERP?

## Eksploracyjna analiza danych (EDA)

### Źródło i znaczenie etykiety

Wykorzystano **DataCo SMART Supply Chain for Big Data Analysis**, wersję 5, opublikowaną przez Fabiana Constante, Fernanda Silvę i Antónia Pereirę w 2019 r. Dane źródłowe obejmują **180 519 pozycji, 53 kolumny oraz 65 752 unikalne zamówienia** złożone od 1 stycznia 2015 r. do 31 stycznia 2018 r. Słownik zmiennych pochodzi z tego samego wydania. Licencja zbioru to CC BY 4.0. Oryginalny plik zawiera pola osobowe, dlatego surowe CSV pozostają lokalnie. Wyniki udostępnia się w postaci zbiorczej. [DataCo v5, DOI 10.17632/8gx2fvg2k6.5](https://data.mendeley.com/datasets/8gx2fvg2k6/5) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

W kwalifikowanych zamówieniach `Late_delivery_risk = 1`, gdy rzeczywista liczba dni do wysyłki przekracza planowaną liczbę dni. Wartość `0` obejmuje wysyłkę w planie lub przed planem. Zbiór zawiera znacznik czasu wysyłki. Data doręczenia do odbiorcy jest niedostępna. W oryginalnym pliku anulowania również mogą mieć etykietę `0`. Anulowanie rozpoznawano po `Delivery Status = Shipping canceled` lub `Order Status = CANCELED`. Wykluczenie tych zamówień ustala populację, dla której można ocenić terminowość wysyłki.

### Najważniejsze obserwacje z okresu uczącego

- **Jakość i jednostka obserwacji.** W 118 245 pozycjach sprzed pierwszej granicy czasowej było 39 451 zamówień. Liczba pełnych duplikatów i powtórzonych identyfikatorów pozycji wyniosła zero. Pola nagłówka i etykieta były spójne między pozycjami zamówienia. Brakowało wszystkich opisów produktów i 78,99% kodów pocztowych zamówień. Pole stanu produktu miało jedną obserwowaną wartość. Te pola wyłączono z modelu. [Profil 53 kolumn](../results/tables/column_profile.csv) · [Kontrola jakości](../results/tables/data_quality.csv)
- **Rozkład klasy i wielkość koszyka.** W 37 531 kwalifikowanych zamówieniach stwierdzono 21 505 opóźnień (57,30%). Obie klasy miały średnio około trzech pozycji i 6,6 sztuki na zamówienie. Średni plan wysyłki wynosił około 2,48 dnia w klasie opóźnionej i 3,54 dnia w klasie 0. Ta różnica uzasadniła sprawdzenie wpływu planu w osobnym wariancie. [Rozkład etykiety](../results/tables/target_distribution.csv) · [Koszyk według klasy](../results/tables/basket_by_target.csv)
- **Tryb i plan wysyłki.** Plany wynosiły 0 dni dla Same Day, 1 dzień dla First Class, 2 dni dla Second Class i 4 dni dla Standard Class. Udział opóźnień wyniósł odpowiednio 46,20%, 100%, 79,97% i 39,95%. W First Class opóźniono wszystkie 5 742 zamówienia w okresie uczącym. Plan współdefiniuje etykietę. Różnice tych odsetków mogą wiązać się z długością planu, charakterystyką zamówień i sposobem zapisu danych. [Zestawienie trybów](../results/tables/shipping_mode_delay.csv)
- **Geografia, asortyment i czas.** W czterech największych rynkach opóźnienia stanowiły około 57–58% zamówień, a w Afryce 54,92% z 2 156 zamówień. Najliczniejsze kategorie produktów były blisko odsetka ogólnego. W pełnych miesiącach okresu uczącego odsetek mieścił się między 55,48% a 59,86%. Porównania opisują współwystępowanie cech i wyników. Zamówienie może obejmować kilka kategorii, dlatego mianowniki kategorii się nakładają. [Rynki](../results/tables/market_delay.csv) · [Regiony](../results/tables/region_delay.csv) · [Kategorie](../results/tables/category_delay.csv) · [Miesiące](../results/tables/monthly_delay.csv)

![Liczba zamówień i udział opóźnień według planowanego czasu wysyłki w okresie uczącym](../results/figures/planned_days_and_delay.png)

**Wykres 1.** Plan czterodniowy ma najniższy odsetek opóźnień i największą ich liczbę — 8 953. Ta grupa ma znaczenie dla planowania pracy zespołu ze względu na wolumen zamówień.

### Przygotowanie danych i kontrola wycieku

Granicę testu wyznaczono według czasu złożenia zamówienia przed właściwą EDA. Wszystkie pozycje jednego `Order Id` pozostały w tym samym okresie. W każdym zamówieniu sprawdzono zgodność pól nagłówkowych, zsumowano ilości i zapisano liczbę pozycji oraz zbiór kategorii. Dla wcześniejszych okresów wymagano, aby zdarzenie ustalające etykietę było znane przed następną granicą. W ocenie końcowej uwzględniono obserwowalne wysyłki zamówień testowych, również wysłane po ostatniej dacie złożenia zamówienia w pliku (do 6 lutego 2018 r.).

| Okres | Początek włącznie | Przed kwalifikacją | Anulowania | Wynik znany za późno | Zakwalifikowane |
|---|---|---:|---:|---:|---:|
| Trening | 01.01.2015, 00:00 | 39 451 | 1 715 | 205 | 37 531 |
| Walidacja progu | 21.11.2016, 10:14 | 13 150 | 572 | 176 | 12 402 |
| Test końcowy | 09.07.2017, 23:14 | 13 151 | 568 | — | 12 583 |

W każdym okresie zamówienia bez obserwowalnej wysyłki liczono osobno. Poza przypadkami anulowanymi liczba takich zamówień wyniosła zero. W treningu i walidacji kolumna „wynik znany za późno” odnosi się do granicy kolejnego okresu. Test miał charakter retrospektywny. [Granice okresów](../results/tables/split_summary.csv) · [Kwalifikacja danych rozwojowych](../results/tables/preparation_summary.csv) · [Kwalifikacja testu](../results/tables/test_cohort.csv)

Wspólne cechy to liczba pozycji, łączna ilość, liczba i zestaw kategorii, rynek, region, miesiąc i dzień tygodnia. Wariant **z planem** dodaje `planned_shipping_days`. Wariant **bez planu** pomija to pole, a tryb wysyłki pominięto w obu wariantach ze względu na zgodność z planem w okresie uczącym. Rzeczywista data i czas wysyłki, statusy i etykieta służą wyłącznie audytowi, kwalifikacji, podziałowi lub ocenie. Identyfikator zamówienia służy do grupowania i sprawdzenia rozłączności. Dane osobowe, szczegółowe adresy i pola finansowe bez udokumentowanej dostępności przy potwierdzaniu wyłączono z listy cech. [Tabela decyzji dla 53 pól](../results/tables/feature_decisions.csv) · [Notebook przygotowania](../notebooks/02_data_preparation.ipynb)

## Ocena wyników

Macierz pomyłek podaje cztery liczebności. **TP** oznacza wykryte opóźnienie, **TN** poprawnie pominiętą wysyłkę bez opóźnienia, **FP** zbędny alert, a **FN** przeoczone opóźnienie. Wiersze odpowiadają klasie rzeczywistej, a kolumny przewidywanej. FN może skrócić czas na interwencję. FP zajmuje czas pracownika, który mógłby sprawdzić inne zamówienie.

| Miara | Definicja | Znaczenie w projekcie |
|---|---|---|
| Accuracy | `(TP + TN) / (TP + TN + FP + FN)` | Udział poprawnych decyzji. Wynika także z rozkładu obu klas. |
| Precision | `TP / (TP + FP)` | Udział prawdziwych opóźnień wśród alertów, istotny dla obciążenia pracownika. |
| Recall (pełność) | `TP / (TP + FN)` | Udział wszystkich opóźnień, które trafiły do kolejki. |
| F1 | `2 × TP / (2 × TP + FP + FN)` | Średnia harmoniczna Precision i Recall. Pokazuje ich kompromis przy danym progu. |
| ROC-AUC | Pole pod krzywą zależności `Recall` od `FP / (FP + TN)` | Ocena zdolności rozróżniania klas na podstawie rankingu ryzyka. Stały wynik daje 0,5. |
| Krzywa PR i Average Precision (AP) | Krzywa łączy Precision z Recall dla kolejnych progów. `AP = Σₙ (Rₙ − Rₙ₋₁) × Pₙ`, gdzie R oznacza Recall, a P oznacza Precision. | Pokazuje jakość uszeregowania kolejki. AP klasyfikatora o stałym wyniku równa się udziałowi klasy pozytywnej w danej próbie. |
| Udział alertów | `(TP + FP) / (TP + TN + FP + FN)` | Określa, jaką część zamówień pracownicy musieliby zweryfikować. |

W praktyce szczególnie ważna jest **pełność przy kontrolowanym udziale alertów**. Przyjęto dydaktyczny limit do 30 zamówień na 100 w walidacji progu. AP wykorzystano do strojenia konfiguracji, ponieważ mierzy ranking przed wyborem reguły alertowania. Dla konfiguracji z zerową liczbą alertów precyzja jest matematycznie niezdefiniowana. W tabeli przyjęto konwencję `zero_division=0`. [Definicje miar w scikit-learn](https://scikit-learn.org/stable/modules/model_evaluation.html#classification-metrics) · [Average Precision](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)

## Opis zastosowanych metod

| Metoda | Zasada, założenia i rola |
|---|---|
| DummyClassifier | Przypisuje każdemu zamówieniu jednakowy wynik, równy częstości klasy pozytywnej w treningu. Stanowi punkt odniesienia do oceny rankingu. |
| Regresja logistyczna | Modeluje logarytm szans klasy pozytywnej jako funkcję addytywną zakodowanych cech. Parametr `C` kontroluje siłę regularyzacji. Metoda daje czytelny punkt odniesienia, a złożone interakcje wymagają dodatkowych cech. |
| Drzewo decyzyjne | Dzieli obserwacje według cech, aby uzyskać w węzłach bardziej jednorodne klasy. Wychwytuje zależności nieliniowe i umożliwia prześledzenie reguł. Maksymalna głębokość i minimalna liczba przykładów w liściu ograniczają przeuczenie. |
| Las losowy | Uśrednia wyniki drzew dopasowanych do prób losowych i korzystających z losowych podzbiorów cech przy podziałach. Ogranicza wrażliwość na pojedyncze drzewo, kosztem większych obliczeń i trudniejszej interpretacji. |

Modele uczące się połączono z `Pipeline` i `ColumnTransformer`. Braki liczb uzupełniano medianą, a braki kategorii najczęstszą wartością. Kategorie kodowano one-hot, a kategorie koszyka jako wskaźniki wystąpienia. Skalowanie liczb zastosowano w regresji. Planowane dni zakodowano kategorycznie ze względu na niemonotoniczne zależności w EDA. Wszystkie zależne od danych transformacje dopasowano w bieżącym oknie uczącym. [Notebook treningowy](../notebooks/03_model_training.ipynb) · [Metody nadzorowane w scikit-learn](https://scikit-learn.org/stable/supervised_learning.html) · [Zapobieganie wyciekowi danych](https://scikit-learn.org/stable/common_pitfalls.html)

## Eksperymenty

1. **Punkt odniesienia.** DummyClassifier ze strategią `prior` pokazuje wynik stałego rankingu.
2. **Porównanie konfiguracji startowych.** Regresję, drzewo i las porównano w obu wariantach w tych samych pięciu chronologicznych podziałach. Każdy blok walidacyjny obejmował trzy miesiące. Okresy uczące rosły od 12 528 do 32 475 zamówień. Z każdego treningu odfiltrowano etykiety jeszcze nieznane na początku jego bloku walidacyjnego.
3. **Strojenie.** `GridSearchCV` obejmował 28 konfiguracji w obu wariantach, łącznie z punktami odniesienia. Sprawdzono wartości `C` równe 0,1, 1 i 10. Dla drzew sprawdzono głębokość 3, 6 i 10 oraz minimum 30 lub 100 obserwacji w liściu. Dla lasu sprawdzono głębokość 6 lub 12 oraz minimum 20 lub 80 obserwacji w liściu przy 60 drzewach. Konfiguracje wybrano według średniej AP. Drzewo z planem poprawiło AP z 0,8055 do 0,8237. Las z planem poprawił AP z 0,8339 do 0,8356, a dla regresji z planem pozostało `C = 1`.
4. **Dobór progu.** Dla 12 402 późniejszych zamówień sprawdzono kompromis między Precision, Recall, F1 i liczbą alertów. Maksymalizowano Recall w ramach 3 720 alertów. Równe oceny ryzyka traktowano jako grupy, a remisy pełności rozstrzygano precyzją i wyższym progiem. Dla drzewa z planem zmiana progu z 0,5 na 0,7615 zmniejszyła liczbę alertów z 4 758 do 3 714, przy 89,96% precyzji i 47,44% pełności. Drzewo wykryło o jedno opóźnienie więcej od regresji logistycznej z planem przy tym samym limicie i zostało głównym kandydatem.
5. **Ocena końcowa.** Zapisane potoki i progi zastosowano do 12 583 kwalifikowanych zamówień testowych, z czego 7 228 miało opóźnioną wysyłkę. Konfiguracje, cechy i progi zamrożono przed odczytem testu. Użyto tych samych zamówień w obu wariantach. Ważność cech kandydata zbadano przez dziesięć permutacji każdej cechy na wcześniejszej walidacji, mierząc średni spadek AP.

[Podziały chronologiczne](../results/tables/chronological_cv_folds.csv) · [Siatka strojenia](../results/tables/tuning_grid_results.csv) · [Wyniki walidacji progu](../results/tables/threshold_validation_metrics.csv) · [Protokół oceny końcowej](../results/tables/test_evaluation_protocol.json) · [Dobór progu w scikit-learn](https://scikit-learn.org/stable/modules/classification_threshold.html)

## Analiza uzyskanych wyników

### Walidacja krzyżowa

| Model | Średnia AP z planem | Średnia AP bez planu |
|---|---:|---:|
| DummyClassifier | 0,5745 | 0,5745 |
| Regresja logistyczna | 0,8355 | 0,5793 |
| Drzewo decyzyjne | 0,8237 | 0,5759 |
| Las losowy | 0,8356 | 0,5790 |

Ranking z planem wyraźnie poprawił się względem stałego wyniku. Las i regresja uzyskały z planem niemal taką samą średnią AP. Bez planu wszystkie wyniki były blisko punktu odniesienia. [Wyniki konfiguracji startowych i dostrojonych](../results/tables/model_cv_comparison.csv)

### Dodatkowy punkt odniesienia na walidacji progu

Po ocenie głównej sprawdzono, ile daje sama znajomość planu. Każdemu zamówieniu walidacyjnemu przypisano historyczny odsetek opóźnień z grupy o tej samej liczbie planowanych dni w treningu. Na 12 402 zamówieniach reguła uzyskała **AP 0,7811 i ROC-AUC 0,7409**. Drzewo z planem w tym samym okresie uzyskało **AP 0,8251 i ROC-AUC 0,7438**. Przewaga drzewa zależy od miary. Wiele zamówień ma identyczną ocenę według reguły i tworzy w rankingu wspólną grupę. Kontrola miała charakter opisowy. Użyto wyłącznie danych rozwojowych i zachowano wybór modelu, progi oraz wyniki testu.

Regułę można odtworzyć po uruchomieniu notebooka 02. W pliku `train_with_plan.csv` należy policzyć średnią `is_late` według `planned_shipping_days`, a następnie przypisać tę średnią do odpowiadających grup w `threshold_validation_with_plan.csv`. Oba pliki powstają w `data/processed/`. [Metryki drzewa w walidacji](../results/tables/threshold_validation_metrics.csv)

### Odłożony test przy zamrożonych progach

| Wariant | Model | Próg | Accuracy | Precision | Recall | F1 | ROC-AUC | AP | Alerty |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Z planem | DummyClassifier | > 1 | 0,4256 | 0,0000 | 0,0000 | 0,0000 | 0,5000 | 0,5744 | 0,00% |
| Z planem | Regresja logistyczna | 0,7879 | 0,6518 | 0,9075 | 0,4386 | 0,5914 | 0,7471 | 0,8371 | 27,76% |
| Z planem | Drzewo decyzyjne | 0,7615 | 0,6817 | 0,8968 | 0,5039 | 0,6452 | 0,7407 | 0,8221 | 32,27% |
| Z planem | Las losowy | 0,7508 | 0,6835 | 0,8968 | 0,5073 | 0,6481 | 0,7482 | 0,8380 | 32,50% |
| Bez planu | DummyClassifier | > 1 | 0,4256 | 0,0000 | 0,0000 | 0,0000 | 0,5000 | 0,5744 | 0,00% |
| Bez planu | Regresja logistyczna | 0,5793 | 0,4926 | 0,5797 | 0,4243 | 0,4900 | 0,5043 | 0,5765 | 42,05% |
| Bez planu | Drzewo decyzyjne | 0,5892 | 0,5188 | 0,5748 | 0,6238 | 0,5983 | 0,5004 | 0,5733 | 62,35% |
| Bez planu | Las losowy | 0,5777 | 0,5005 | 0,5741 | 0,5051 | 0,5374 | 0,5013 | 0,5769 | 50,54% |

W tabeli zaokrąglono wyniki i progi. Obliczenia wykonano z pełną precyzją zapisanych wartości. Próg powyżej 1 przy stałym wyniku Dummy oznacza brak alertów. [Metryki i liczebności wszystkich macierzy](../results/model_metrics.csv) · [Krzywe ROC i PR](../results/figures/test_ranking_curves.png) · [Macierze pomyłek](../results/figures/test_confusion_matrices.png)

**Ranking a decyzja.** Las z planem miał najwyższą testową AP (0,8380), bliską wyniku regresji z planem (0,8371). Las wykrył 25 opóźnień więcej niż wybrane drzewo przy 28 dodatkowych alertach. Oba przekroczyły orientacyjny limit 30%. Regresja z planem zmieściła się w limicie przy zapisanym progu, wykrywając 3 170 opóźnień z precyzją 90,75%. To o 472 mniej wykryć niż drzewo. Porównanie opisuje historyczny kompromis. Głównym kandydatem pozostaje model ustalony na walidacji.

**Macierz pomyłek drzewa z planem**

| Klasa rzeczywista | Bez alertu | Alert |
|---|---:|---:|
| Wysyłka bez opóźnienia | 4 936 (TN) | 419 (FP) |
| Opóźniona wysyłka | 3 586 (FN) | 3 642 (TP) |

Drzewo wygenerowało 4 061 alertów. Zamówienia z planem 4 dni odpowiadały za 2 971 przeoczeń, około 83% wszystkich FN. Drzewo przy zapisanym progu nie oznaczyło żadnego zamówienia z planem 4 ani 0 dni. Wszystkie FP pochodziły z grupy z planem 2 dni, gdzie 419 z 488 wysyłek bez opóźnienia otrzymało alert (85,86%). Wysoka precyzja ogółem współistniała z nierównym pokryciem poszczególnych planów. [Analiza błędów według planu, regionu, rynku, okresu i kategorii](../results/tables/test_error_segments.csv)

**Znaczenie planu.** Na wcześniejszej walidacji przetasowanie planowanych dni obniżyło AP drzewa średnio o 0,2549, a przetasowanie kategorii koszyka o 0,0020. Na teście warianty bez planu miały ROC-AUC bliską 0,50. Pełność 62,38% drzewa bez planu odpowiadała alertom dla 62,35% zamówień. Wyższy Recall odzwierciedla tu dużą liczbę alarmów. Wyniki wskazują, że plan napędza większość jakości rankingu w badanych konfiguracjach. Permutacja opisuje zależność konkretnego modelu od cechy. [Ważność cech na walidacji](../results/tables/validation_permutation_importance.csv) · [Dokumentacja permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html)

## Rekomendacja

**Wyniki uzasadniają pilotaż wspomagający ręczną weryfikację, pod warunkiem potwierdzenia dostępności pierwotnego planu wysyłki.** Drzewo jest kandydatem wybranym zgodnie z protokołem projektu. Na odłożonym teście wykryło 50,39% opóźnień przy 89,68% precyzji. Przekroczyło założoną przepustowość o 2,27 punktu procentowego. Do pilotażu należy porównać obciążenie i liczbę wykryć na nowszych danych oraz utrzymać nadzór pracownika. Regresja z planem jest wartościowym punktem odniesienia przy ograniczonej kolejce. Las uzyskał podobną jakość rankingu przy większej złożoności. Wyniki bez planu dają słabe podstawy do priorytetyzacji.

### Scenariusz wykorzystania w ERP

W procesie **Order-to-Cash** sprzedaż rejestruje zamówienie w **SAP SD**. Przy potwierdzeniu dostępne informacje o pozycjach, ilości, kierunku i planie stanowią wejście do oceny ryzyka. Uzgodniony tryb transportu może dostarczyć informacji do wyznaczenia planu. Zamówienie z wysokim wynikiem trafia do kolejki **Order Fulfillment**. Zespół logistyki może skonsultować z zespołem **SAP MM** dostępność materiału i terminy uzupełnień, a z **Outbound Logistics** gotowość do wysyłki i możliwości transportowe. Pracownik decyduje o priorytecie lub kontakcie ze sprzedażą w sprawie terminu. Obszar **Supply Chain Management** może monitorować terminowość wysyłek, wolumen kolejki i skuteczność jej obsługi. Projekt przedstawia ten proces koncepcyjnie na podstawie DataCo i publicznej dokumentacji SAP. [Kontrola dostępności w SAP SD](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/7b24a64d9d0941bda1afa753263d9e39/5c43b953495bb44ce10000000a174cb4.html?locale=en-US) · [Tworzenie dostawy wychodzącej w SAP S/4HANA](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/c7894a248ca14f74aca67f97528e5ad7/c81fbf53f106b44ce10000000a174cb4.html)

### Ograniczenia

- **Moment dostępności cech.** DataCo jest eksportem historycznym. Brak zapisu zmian planu i odrębnego znacznika potwierdzenia zamówienia. Plan współtworzy etykietę, więc późniejsza aktualizacja planu użyta jako wejście w chwili potwierdzenia oznaczałaby wyciek danych. Porównanie bez planu pokazuje siłę tego ograniczenia.
- **Zakres etykiety i populacji.** Wynik dotyczy wysyłki w relacji do planu. Próby obejmują zamówienia z możliwym do ustalenia wynikiem wysyłki. Przyszłe anulowanie jest na etapie potwierdzenia jeszcze nieznane. Dane o doręczeniu i koszcie interwencji pozostają poza pomiarem.
- **Reprezentatywność.** Zbiór pochodzi z jednego źródła historycznego. Udział zamówień z jedną pozycją wzrósł z 20,15% w walidacji progu do 70,81% w teście. Kwalifikowany okres uczący obejmował pięć rynków, a test obejmował Europę i Pacific Asia. Przeniesienie wyników na inne rynki, okresy lub przedsiębiorstwa wymaga oddzielnej oceny. [Porównanie okresów](../results/tables/validation_test_cohort_comparison.csv) · [Rynki w teście](../results/tables/test_error_segments.csv)
- **Reguła operacyjna.** 30% to założenie dydaktyczne. Udział alertów przy stałym progu może się zmieniać z rozkładem zamówień. W projekcie oceniono ranking i decyzje progowe, a wiarygodność liczbowych prawdopodobieństw wymagałaby oceny kalibracji.
- **Porównanie modeli.** Przewaga lasu w AP nad regresją logistyczną jest mała i pochodzi z jednego testu czasowego. Porównanie z prostą regułą opartą na planie dotyczy walidacji. Powtórzenie go w nowym okresie oraz formalna ocena niepewności pomogłyby stwierdzić, czy przewaga jest stabilna.

### Dalsze prace

1. Zachować w ERP datę i wersję pierwszego potwierdzonego planu. Zebrać informacje o stanie materiału i mocy magazynu w chwili decyzji, a jeżeli celem będzie doręczenie, pozyskać potwierdzony czas odbioru.
2. Przeprowadzić pilotaż na nowym okresie. Uzgodnić przepustowość kolejki, sprawdzić liczbę wykryć i alarmów na 100 zamówień oraz porównać model z prostą regułą opartą na planie. Można osobno zwalidować politykę przeglądu określonej liczby najwyżej ocenionych zamówień na zmianę.
3. W przyszłej wersji portfolio rozważyć relacyjny model danych i SQL, dashboard terminowości i KPI w Power BI, opis procesu AS-IS i TO-BE w BPMN, kontrolowaną kolejkę alertów oraz predykcję dla nowych danych.

## Odtworzenie eksperymentu

Repozytorium zawiera cztery notebooki Jupyter z zapisanymi wynikami. Kolejność uruchamiania obejmuje EDA, przygotowanie danych, trening z walidacją i ocenę. Kod wykorzystuje Python, Pandas, NumPy, scikit-learn i Matplotlib. W treningu ustawiono ziarno 42 tam, gdzie model wykorzystuje losowość. Kontrola jakości obejmowała rozłączność zamówień, pochodzenie etykiety, zgodność wariantów, uzgodnienie metryk z macierzami pomyłek i kontrolę sum SHA-256 zamrożonych modeli oraz wyboru z walidacji. Środowisko testowe korzystało ze scikit-learn 1.9.1. [Instrukcja uruchomienia](../README.md) · [Źródło danych i sumy kontrolne](../data/README.md) · [Notebook oceny końcowej](../notebooks/04_model_evaluation.ipynb)

## Bibliografia

1. Constante, F., Silva, F. i Pereira, A. (2019). *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS*, wersja 5. Mendeley Data. [DOI 10.17632/8gx2fvg2k6.5](https://doi.org/10.17632/8gx2fvg2k6.5)
2. Filipowska, A. *Uczenie maszynowe* oraz *Uczenie nadzorowane. Jak je przeprowadzić? Proces budowy modelu krok po kroku*. Materiały wykładowe do przedmiotu Podstawy sztucznej inteligencji, Uniwersytet Ekonomiczny w Poznaniu. Dla metodyki oceny szczególnie istotne są slajdy 4–8, 13–21 i 46 drugiego wykładu.
3. Uniwersytet Ekonomiczny w Poznaniu. *Raport z realizacji projektu. Przedmiot Podstawy sztucznej inteligencji*. Szablon zaliczeniowy Raport_z_projektu.pptx.
4. Scikit-learn. *Metrics and scoring: quantifying the quality of predictions* oraz *average_precision_score*. [Miary klasyfikacji](https://scikit-learn.org/stable/modules/model_evaluation.html#classification-metrics) · [Average Precision](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)
5. Scikit-learn. *Supervised learning*, *GridSearchCV*, *Tuning the decision threshold for class prediction* i *Permutation feature importance*. [Modele](https://scikit-learn.org/stable/supervised_learning.html) · [GridSearchCV](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GridSearchCV.html) · [Dobór progu](https://scikit-learn.org/stable/modules/classification_threshold.html) · [Ważność permutacyjna](https://scikit-learn.org/stable/modules/permutation_importance.html)
6. SAP Help Portal. *Availability Check in Sales and Distribution Processing* oraz *Outbound Delivery Creation*. [Dostępność w SAP SD](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/7b24a64d9d0941bda1afa753263d9e39/5c43b953495bb44ce10000000a174cb4.html?locale=en-US) · [Dostawa wychodząca](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/c7894a248ca14f74aca67f97528e5ad7/c81fbf53f106b44ce10000000a174cb4.html)
