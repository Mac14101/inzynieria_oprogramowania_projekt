# Backend: maskowanie obrazu i eksperymentalne przetwarzanie dźwięku

Moduł przetwarza pliki MP4/MOV klatka po klatce. Wykryte tablice i opcjonalnie twarze są maskowane. Opcja `blur_voice` zmienia wysokość głosu i filtruje całą ścieżkę audio, również muzykę i głos reportera. Obsługiwane są też pliki MP3. Wymagany jest FFmpeg z kodekami libx264, AAC i libmp3lame oraz Python 3.11+.

1. `python -m venv .venv` i `source .venv/bin/activate`
2. `pip install -r backend/requirements.txt`
3. Przygotuj lokalny plik wag YOLO wytrenowany **wyłącznie do wykrywania tablic rejestracyjnych** i ustaw `export PLATE_MODEL_PATH=/ścieżka/do/wag.pt`. Wagi nie są dołączone; zwykły model COCO nie wykrywa tablic. Model ładuje się z zaufanego źródła.
4. Z katalogu głównego projektu uruchom `uvicorn backend.app.main:app --reload`.
5. Wyślij `curl -F 'file=@film.mp4' -F 'blur_faces=true' http://127.0.0.1:8000/api/video/blur -o wynik.mp4` lub użyj `/docs`.

To prototyp, a nie kompletny system opisany w dokumentacji: nie obejmuje autoryzacji, akceptacji redaktora, sejfu ani RTSP. Skuteczność detekcji i ochrony tożsamości głosu nie została potwierdzona. Wynik wymaga przeglądu przed udostępnieniem. Nie uruchamiaj tego API publicznie bez zabezpieczeń i kontroli dostępu.

## Eksperymentalne maskowanie danych w mowie

API przyjmuje `redact_speech=true` dla plików MP3, razem z `blur_voice=true`. Przetwarza nagranie lokalnie: transkrybuje mowę ze znacznikami czasu słów, wyszukuje encje osób i lokalizacji modelem NER, numery i adresy e-mail zapisane w transkrypcji cyframi i znakami oraz sekwencje co najmniej siedmiu pojedynczo dyktowanych cyfr po polsku lub angielsku. Wykryte przedziały są wyciszane przed modyfikacją głosu. Przy braku konfiguracji modeli żądanie kończy się błędem 503; żądanie dla wideo jest odrzucane.

Zainstaluj opcjonalne zależności `pip install -r backend/requirements-speech.txt` i ustaw `ASR_MODEL_PATH` na lokalny katalog modelu faster-whisper w formacie CTranslate2, a `NER_MODEL_PATH` na lokalny katalog modelu token-classification Transformers z tokenizerem. Model NER musi obsługiwać polski i angielski oraz zwracać etykiety `PER`/`PERSON` i `LOC`/`LOCATION`. Modele trzeba dobrać, pobrać i zweryfikować osobno; automatyczne pobieranie przy uruchomieniu nie jest wymagane. Przykład: `curl -F 'file=@nagranie.mp3' -F 'blur_voice=true' -F 'redact_speech=true' http://127.0.0.1:8000/api/video/blur -o wynik.mp3`.

Lokalnie sprawdzono eksperymentalnie [Systran/faster-whisper-small](https://huggingface.co/Systran/faster-whisper-small), rewizja `536b0662742c02347bc0e980a01041f333bce120`, i [Davlan/xlm-roberta-base-wikiann-ner](https://huggingface.co/Davlan/xlm-roberta-base-wikiann-ner), rewizja `642b9a14e71df124c43c67e47703a91341576dfb`. Modele są w ignorowanym katalogu `backend/models/`; należy osobno zweryfikować warunki ich użycia. Ustaw `ASR_MODEL_PATH=backend/models/faster-whisper-small` oraz `NER_MODEL_PATH=backend/models/xlm-roberta-base-wikiann-ner` przed uruchomieniem backendu.

Próba z dwoma krótkimi nagraniami syntetycznymi (jedno PL i jedno EN, fikcyjne dane) wykryła w obu przypadkach imię i nazwisko, miejscowość i dziewięciocyfrowy numer. Dla polskiego MP3 żądanie API zwróciło plik, a ponowna transkrypcja nie zawierała tych trzech danych. Nie przeprowadzono odsłuchu ani oceny na szumie, różnych mówcach, adresach czy numerach wypowiadanych jako liczby. Wynik nie stanowi pomiaru skuteczności ani potwierdzenia progu WER.

Dodatkowo sprawdzono trzy krótkie nagrania ludzkiego głosu ze zbioru [The MC Speech Dataset](https://github.com/czyzi0/the-mc-speech-dataset) (Mateusz Czyżnikiewicz, 2022, CC0; wszystkie nagrania są od jednego lektora). Fragment bez imienia nie wywołał maskowania. We fragmencie zawierającym „Klementyno” ASR zapisał imię błędnie jako „Noclementyno”, a NER wskazał je jako osobę; bez odsłuchu nie potwierdzono dokładnego pokrycia. Przed poprawką we fragmencie z imieniem „Celina” ASR rozpoznał je małą literą, ale NER nie wykrył osoby i niczego nie zamaskowano. Są to pojedyncze przykłady, a nie miarodajny pomiar; drugi przypadek pokazuje, że danych nie można uznawać za skutecznie zamaskowane bez dalszej poprawy i weryfikacji.

Po tej próbie dodano dla języka polskiego drugi przebieg NER na tekście zapisanym wielkimi literami. Przedział obejmujący „Celinę” został po zmianie wskazany; nadal nie potwierdzono go odsłuchem. Na dziesięciu transkrypcjach ze zbioru sprowadzonych do małych liter drugi przebieg wykrył „Celinę”, nie wykrył „Klementyno” i nie wskazał osób ani miejsc w ośmiu pozostałych zdaniach. W oddzielnych ręcznie ułożonych przykładach wskazywał też słowa sąsiadujące z imieniem. To bardzo mała próba; mechanizm może zarówno pominąć imiona, jak i niepotrzebnie wyciszyć inne słowa. Rozszerzenie stosuje się tylko wtedy, gdy zamiana wielkości liter zachowuje pozycje znaków.

Dla pliku MP3 z „Celiną” ASR wyznaczył czas słowa 3,18–3,48 s, a maska objęła 3,03–3,63 s. Ponowna transkrypcja wynikowego pliku nie zawierała tego imienia. Nie jest to ręczny odsłuch ani dowód, że nie pozostał żaden fragment głosu. Dodano także regułę obejmującą słowo po polskich formach grzecznościowych, np. „panno Klementyno”. W tych samych dziesięciu transkrypcjach reguła pozwoliła wskazać „Klementyno”; osiem zdań bez imion nadal nie miało wykryć. Reguła może wyciszać także zwykłe słowa, np. „doktor” po słowie „pani”, i nie rozwiązuje wszystkich przypadków odmiany imion.

To rozwiązanie nie gwarantuje wykrycia wszystkich danych: ASR może się pomylić, NER może przeoczyć imiona i adresy, a numery wypowiedziane inaczej niż pojedynczymi cyframi i adresy e-mail mogą nie zostać poprawnie zapisane. Nie ma jeszcze oceny jakości na nagraniach PL/EN, wykluczenia reportera ani obsługi wideo i transmisji na żywo dla tej funkcji. Przełącznik w demonstracyjnym interfejsie uruchamia jedynie zmianę głosu, a nie `redact_speech`.

## Ocena skuteczności detekcji tablic

Zbierz niezależne klatki z różnych nagrań, warunków oświetlenia i odległości. Nie dziel klatek z tego samego nagrania między zbiory treningowy i testowy. Przygotuj katalogi `images/` oraz `labels/`: dla każdego obrazu musi istnieć plik o tej samej nazwie z rozszerzeniem `.txt` (pusty dla obrazu bez tablic). Każda linia oznacza jedną tablicę w formacie YOLO: `0 środek_x środek_y szerokość wysokość`, gdzie współrzędne są znormalizowane do 0–1.

```
python -m backend.app.evaluate --images dane/images --labels dane/labels --weights /ścieżka/do/wag.pt > raport.json
```

Raport podaje odsetek anotowanych tablic pokrytych maską w co najmniej 99% ich powierzchni oraz listę pominięć. Próg pokrycia można zmienić przez `--coverage`, próg detekcji przez `--confidence`. Jest to metryka dla osobnych obrazów, bez śledzenia; nie mierzy czasu, fałszywych alarmów ani czytelności numerów po kodowaniu. Weryfikuj również całe filmy klatka po klatce, szczególnie sceny z ruchem i częściowymi zasłonięciami. Żaden wynik nie został jeszcze zmierzony na polskich nagraniach; 95% pozostaje wymaganiem do weryfikacji.

Wykryte maski mają 15% marginesu i są krótko podtrzymywane za pomocą przepływu optycznego przez maksymalnie trzy kolejne klatki bez dopasowanej detekcji. Śledzenie nie gwarantuje zachowania maski, np. przy braku tekstury lub nagłym ruchu. Liczba dekodowanych i wyjściowych klatek jest sprawdzana przez `ffprobe`; nie jest to pełna walidacja znaczników czasu ani synchronizacji dźwięku. Wideo o nieregularnych odstępach klatek lub przesuniętym początku jest odrzucane, ponieważ potok zapisuje stały FPS. Sama kontrola nie gwarantuje synchronizacji wszystkich ścieżek audio.

Dla kontroli integralności można ustawić `PLATE_MODEL_SHA256` na znaną, niezależnie zweryfikowaną sumę SHA-256 pliku wag. Suma wykrywa zmianę pliku, ale nie potwierdza bezpieczeństwa ani jakości samego modelu. Pliki `.pt` mogą wykonać kod podczas ładowania: korzystaj wyłącznie z zaufanych i sprawdzonych wag.

## Lokalne nagrania testowe AGH

W `backend/data/agh/` pobrano trzy sekwencje źródłowe SRC1, SRC4 i SRC5 z [Parking Database AGH](https://qoe.agh.edu.pl/parking-database/), udostępnionej społeczności badawczej; autorzy proszą o wskazanie strony i publikacji podanych na niej. Katalog danych jest wyłączony z repozytorium. Nagrania pochodzą z podobnego ujęcia kamery parkingowej, dlatego nie stanowią reprezentatywnego zestawu dla różnych warunków drogowych. Pobierany z tej strony plik CSV zawiera treść numerów, nie współrzędne obszarów; osobne współrzędne z 2023 r. są udostępniane odsyłaczem Google Drive. Adnotacje SRC1 pobrano i dopasowano do 513 klatek. Wskazane nagrania AVI należy przekonwertować do MP4 przed wysłaniem do aktualnego API.

## Lokalny model testowy

Pobrano eksperymentalne wagi [Koushim/yolov8-license-plate-detection](https://huggingface.co/Koushim/yolov8-license-plate-detection/blob/83c98fb/best.pt), rewizja `83c98fb`, do `backend/models/plate-koushim.pt` (plik ignorowany przez Git). SHA-256: `2d95861825bb4184404344c9cf809f40fd31dba785fe54e8ba5b9a3583789822`. Model ma jedną klasę `license_plate`; licencja modelu wg strony to MIT, biblioteka Ultralytics ma odrębne warunki. To model testowy, niezweryfikowany pod kątem skuteczności ani bezpieczeństwa w produkcji.

```
export PLATE_MODEL_PATH="$PWD/backend/models/plate-koushim.pt"
export PLATE_MODEL_SHA256=2d95861825bb4184404344c9cf809f40fd31dba785fe54e8ba5b9a3583789822
```

Ocena SRC1: `python -m backend.app.evaluate_agh --video backend/data/agh/agh_src1_hrc0.avi --annotations backend/data/agh/src1_annotations.txt --weights backend/models/plate-koushim.pt --output backend/data/agh/src1_report.json`. Dla progu 99% pokrycia wielokąta uzyskano 513/513 klatek (jedna anotowana tablica, żadne pełne zasłonięcia). Jest to wynik dla jednego statycznego ujęcia; nie dowodzi ogólnej skuteczności systemu. Test porównuje maski wyznaczone ponownie z adnotacjami; nie jest to ręczny przegląd ani dowód nieczytelności numerów po kodowaniu.

Dodatkowe pomiary tych samych warunków: SRC4 — 441/479 widocznych klatek (92,1%, 34 klatki z pełnym zasłonięciem wyłączono), SRC5 — 236/460 (51,3%, 21 wyłączono). Łącznie SRC1/4/5: 1190/1452 (82,0%) przy progu pokrycia 99%. Adnotacje dotyczą tylko głównej tablicy, a na wybranych klatkach SRC1 widoczna jest niezamaskowana tablica pojazdu w tle. Zatem wyniki nie obejmują wszystkich tablic w kadrze. Pliki z wynikami znajdują się w ignorowanym przez Git katalogu `backend/data/agh/`.

## Interfejs lokalny

Po ustawieniu zmiennych modelu uruchom backend `uvicorn backend.app.main:app --reload`, a w drugim terminalu `cd frontend && npm install && npm run dev`. Vite kieruje żądania `/api` do backendu na porcie 8000. Ekran jest prototypem i nie zapewnia akceptacji redaktora ani kontroli dostępu.

Detektor używa obrazu 1280 pikseli i progu 0,05; zwiększa to obciążenie i liczbę możliwych fałszywych detekcji. Na tych samych anotacjach SRC4 wynik zmienił się z 441/479 na 476/479, a SRC5 z 236/460 na 348/460. W szczególności częściowe zasłonięcie tablicy nadal powoduje pominięcia. Anotacje nie obejmują wszystkich tablic w kadrze.
