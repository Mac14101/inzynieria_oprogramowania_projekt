# Backend: maskowanie obrazu

Moduł przetwarza pliki MP4/MOV klatka po klatce. Wykryte tablice są trwale maskowane przez uśrednienie pikseli; opcjonalnie wykrywane są twarze frontalne. Ścieżki audio są zachowywane i kodowane do AAC. Wymagany jest FFmpeg z kodekiem libx264 dostępny w PATH oraz Python 3.11+.

1. `python -m venv .venv` i `source .venv/bin/activate`
2. `pip install -r backend/requirements.txt`
3. Przygotuj lokalny plik wag YOLO wytrenowany **wyłącznie do wykrywania tablic rejestracyjnych** i ustaw `export PLATE_MODEL_PATH=/ścieżka/do/wag.pt`. Wagi nie są dołączone; zwykły model COCO nie wykrywa tablic. Model ładuje się z zaufanego źródła.
4. Z katalogu głównego projektu uruchom `uvicorn backend.app.main:app --reload`.
5. Wyślij `curl -F 'file=@film.mp4' -F 'blur_faces=true' http://127.0.0.1:8000/api/video/blur -o wynik.mp4` lub użyj `/docs`.

To podstawowy moduł przetwarzania, a nie kompletny system opisany w dokumentacji: nie obejmuje autoryzacji, akceptacji redaktora, sejfu, przetwarzania dźwięku ani RTSP. Audio pozostaje bez pseudonimizacji. Skuteczność detekcji (w tym wymagane 95% dla tablic i 97% dla twarzy) nie została zmierzona; detektor twarzy Haar jest ograniczony głównie do twarzy frontalnych. Wynik wymaga przeglądu przed udostępnieniem. Nie uruchamiaj tego API publicznie bez zabezpieczeń i kontroli dostępu.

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
