# System automatycznej pseudonimizacji materiałów wideo i audio - Dokumentacja inżynierii wymagań

## Spis treści

- [1. Wstęp](#1-wstęp)
    - [1.1. Cel projektu](#11-cel-projektu)
    - [1.2. Treść zamówienia klienta](#12-treść-zamówienia-klienta)
    - [1.3. Zakres systemu](#13-zakres-systemu)
    - [1.4. Założenia przyjęte przy interpretacji ustaleń](#14-założenia-przyjęte-przy-interpretacji-ustaleń)
- [2. Macierz kompetencji zespołu](#2-macierz-kompetencji-zespołu)
- [3. Pytania do klienta i uzyskane odpowiedzi](#3-pytania-do-klienta-i-uzyskane-odpowiedzi)
    - [Czy wszystkie wymagania klienta są możliwe do spełnienia?](#czy-wszystkie-wymagania-klienta-są-możliwe-do-spełnienia)
- [4. Wymagania systemowe](#4-wymagania-systemowe)
    - [4.1. Wymagania funkcjonalne](#41-wymagania-funkcjonalne)
    - [4.2. Wymagania niefunkcjonalne](#42-wymagania-niefunkcjonalne)
- [5. Ustalony format danych](#5-ustalony-format-danych)
    - [5.1. Struktury danych (encje)](#51-struktury-danych-encje)
    - [5.2. Formaty multimediów i parametry przetwarzania](#52-formaty-multimediów-i-parametry-przetwarzania)
    - [5.3. Warunki sterujące](#53-warunki-sterujące)
- [6. Model systemu](#6-model-systemu)
    - [6.1. Opis tabelaryczny](#61-opis-tabelaryczny)
    - [6.2. Propozycja interfejsu użytkownika](#62-propozycja-interfejsu-użytkownika)
    - [6.3. Diagram przypadków użycia (UML)](#63-diagram-przypadków-użycia-uml)
    - [6.4. Diagram przepływu danych (DFD)](#64-diagram-przepływu-danych-dfd)
- [7. Diagram sekwencji UML](#7-diagram-sekwencji-uml)
    - [7.1. Scenariusz 1: Wgranie materiału, automatyczna pseudonimizacja, przegląd i akceptacja redaktora oraz udostępnienie do publikacji/pobrania](#71-scenariusz-1-wgranie-materiału-automatyczna-pseudonimizacja-przegląd-i-akceptacja-redaktora-oraz-udostępnienie-do-publikacji-pobrania)
    - [7.2. Scenariusz 2: Żądanie dostępu do oryginału przez osobę uprawnioną, weryfikacja uprawnień, zapis w dzienniku audytowym i udostępnienie pliku źródłowego](#72-scenariusz-2-żądanie-dostępu-do-oryginału-przez-osobę-uprawnioną-weryfikacja-uprawnień-zapis-w-dzienniku-audytowym-i-udostępnienie-pliku-źródłowego)
- [8. Projekt architektury systemu](#8-projekt-architektury-systemu)
    - [8.1. Wysokopoziomowa architektura i opis komponentów](#81-wysokopoziomowa-architektura-i-opis-komponentów)
    - [8.2. Diagram komponentów (PlantUML)](#82-diagram-komponentów-plantuml)
    - [8.3. Komponenty krytyczne dla bezpieczeństwa, wydajności i niezawodności](#83-komponenty-krytyczne-dla-bezpieczeństwa-wydajności-i-niezawodności)
- [9. Sugerowany język i technologie implementacji](#9-sugerowany-język-i-technologie-implementacji)
    - [9.1. Tabela doboru technologii dla poszczególnych warstw](#91-tabela-doboru-technologii-dla-poszczególnych-warstw)
    - [9.2. Uzasadnienie wyboru technologii w kontekście wymagań i czasu realizacji projektu](#92-uzasadnienie-wyboru-technologii-w-kontekście-wymagań-i-czasu-realizacji-projektu)

## 1. Wstęp

### 1.1. Cel projektu

Celem projektu jest stworzenie systemu informatycznego automatyzującego proces **pseudonimizacji** materiałów wideo oraz audio (zarówno nagrań plikowych, jak i transmisji na żywo) w celu ochrony wizerunku i danych osobowych osób pojawiających się w materiałach przed ich publikacją.

Główne zadania realizowane przez projekt obejmują:

- **Automatyczne wykrywanie i ukrywanie danych wrażliwych w obrazie i dźwięku** – eliminacja czasochłonnego i podatnego na błędy ręcznego maskowania twarzy, tablic rejestracyjnych, danych widocznych na ekranie, wypowiadanych danych osobowych oraz biometrycznych cech głosu.
- **Zapewnienie odwracalności procesu (pseudonimizacja)** – przetworzenie materiału w taki sposób, aby w wersji publikowanej odtworzenie tożsamości osób przez odbiorców było niemożliwe, przy jednoczesnym zachowaniu możliwości kontrolowanego odzyskania oryginalnego nagrania przez osoby posiadające odpowiednie uprawnienia.
- **Obsługę transmisji na żywo (Live)** – przetwarzanie strumieni wideo i audio w czasie zbliżonym do rzeczywistego z zastosowaniem bufora bezpieczeństwa.
- **Zapewnienie kontroli redaktorskiej przed wydaniem materiału** – umożliwienie weryfikacji wyniku pseudonimizacji, modyfikacji parametrów konfiguracji przetwarzania oraz formalnej akceptacji nagrania przed jego udostępnieniem do pobrania.

### 1.2. Treść zamówienia klienta

Klient zajmuje się produkcją i dystrybucją materiałów wideo – w tym nagrań reporterskich, materiałów szkoleniowych oraz transmisji wydarzeń na żywo. W związku z rosnącą liczbą publikacji zawierających wizerunki osób postronnych oraz dane osobowe, dotychczasowa ręczna obróbka stała się zbyt czasochłonna i podatna na błędy ludzkie.

Klient poszukuje wykonawcy systemu, który automatycznie usunie z nagrań informacje pozwalające na identyfikację osób zarówno w warstwie wizualnej (twarze, tablice rejestracyjne, dane widoczne na ekranie), jak i dźwiękowej (wypowiadane przez rozmówców dane osobowe oraz sam głos). Rozwiązanie musi być skuteczne wobec prób nieuprawnionego odtworzenia tożsamości, a jednocześnie umożliwiać w uzasadnionych przypadkach kontrolowane odzyskanie oryginalnego materiału przez osoby uprawnione. System ma obsługiwać również transmisje na żywo, a ostateczną decyzję o publikacji zawsze podejmuje redaktor, który musi mieć możliwość przejrzenia wyników i skorygowania konfiguracji przed wydaniem materiału.

### 1.3. Zakres systemu

System jest aplikacją webową dostępną z poziomu przeglądarki internetowej, obsługującą trzy hierarchiczne role użytkowników:

1. **Pracownik** – wgrywa pliki wideo do przetwarzania (lub inicjuje strumień), przegląda przetworzone materiały oraz pobiera wyłącznie te nagrania, które zostały uprzednio zaakceptowane przez Redaktora.
2. **Redaktor** – posiada wszystkie uprawnienia Pracownika oraz może dokonywać ostatecznej akceptacji nagrań do publikacji.
3. **Administrator** – posiada pełen zakres uprawnień Pracownika i Redaktora, a dodatkowo zarządza kontami użytkowników w systemie oraz przypisuje im odpowiednie role oraz odczytuje dane z dziennika audytowego przechowywanego w bazie danych.

W ramach systemu realizowane są następujące obszary funkcjonalne:

1. **Przetwarzanie materiałów nagranych (VOD / pliki):** przesyłanie plików przez użytkowników, automatyczna pseudonimizacja obrazu (twarze, tablice rejestracyjne, dane tekstowe na ekranie) oraz dźwięku (wypowiadane dane osobowe, modulacja barwy głosu) zgodnie z wybranym profilem konfiguracji.
2. **Obsługa transmisji na żywo (Live):** odbiór strumienia wejściowego, automatyczna pseudonimizacja w locie z wykorzystaniem bufora opóźnienia oraz udostępnienie spseudonimizowanego strumienia wyjściowego.
3. **Weryfikacja i akceptacja redaktorska:** odtwarzanie przetworzonego materiału w przeglądarce, zmiana ustawień konfiguracji pseudonimizacji (bez ręcznej edycji klatek wideo) oraz nadawanie statusu akceptacji odblokowującego możliwość pobrania pliku wynikowego.
4. **Sejf oryginałów i kontrolowany odzysk:** zaszyfrowane przechowywanie plików źródłowych oraz mechanizm kontrolowanego odzyskiwania oryginału przez upoważnionych użytkowników wraz z rejestrowaniem każdego dostępu w dzienniku audytowym.

**Poza zakresem projektu znajdują się:**

- ręczna edycja obrazu i dźwięku na osi czasu przez użytkownika (ręczne rysowanie, przesuwanie czy wycinanie masek i rozmyć wideo),
- zaawansowany montaż nieliniowy wideo (cięcie scen, korekcja barwna, dodawanie napisów i oprawy graficznej),
- długoterminowy system archiwizacji zasobów redakcyjnych (MAM – _Media Asset Management_) dla materiałów niezwiązanych z procesem pseudonimizacji,
- natywne aplikacje mobilne (iOS/Android) instalowane ze sklepów,
- obsługa języków innych niż język polski lub angielski przy rozpoznawaniu wypowiadanych danych osobowych.

### 1.4. Założenia przyjęte przy interpretacji ustaleń

Zapytanie ofertowe przesłane przez klienta miało charakter ogólny. W miejscach wymagających doprecyzowania zespół przyjął poniższe założenia projektowe, które zostaną potwierdzone z klientem na kolejnym spotkaniu.

| Ustalenie z zapytania klienta                                               | Przyjęta interpretacja                                                                                                                                                                                                                                                                                                                                                                          |
| :-------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Obraz: twarze, tablice rejestracyjne i dane widoczne na ekranie**         | System automatycznie wykrywa twarze ludzkie, tablice rejestracyjne pojazdów oraz widoczne na ekranie ciągi tekstowe odpowiadające danym wrażliwym (numery PESEL, dowodów osobistych, numery telefonów, adresy e-mail, imiona i nazwiska na identyfikatorach/dokumentach). Domyślną metodą maskowania jest rozmycie Gaussa lub pikselizacja.                                                     |
| **Dźwięk: dane osobowe wypowiadane przez rozmówców oraz sam głos**          | Wypowiadane dane osobowe (imiona, nazwiska, adresy, numery identyfikacyjne) są wykrywane na podstawie transkrypcji mowy (ASR) i zastępowane sygnałem dźwiękowym (_beep_) lub ciszą. Barwa głosu rozmówcy jest modyfikowana (zmiana wysokości tonu – _pitch shifting_ oraz parametrów spektralnych), aby uniemożliwić identyfikację biometryczną głosu przy zachowaniu zrozumiałości wypowiedzi. |
| **Pseudonimizacja i skuteczność wobec prób odtworzenia tożsamości**         | W publikowanym pliku wynikowym (wideo i audio) maskowanie pikseli i próbek dźwięku ma charakter destrukcyjny – z samego pliku wyjściowego nie da się odtworzyć oryginalnych danych. Odwracalność operacji (pseudonimizacja) realizowana jest po stronie systemu poprzez powiązanie identyfikatora materiału z zaszyfrowanym oryginałem w Sejfie Oryginałów.                                     |
| **Kontrolowane odzyskiwanie oryginalnego materiału przez osoby uprawnione** | Oryginalny plik źródłowy jest szyfrowany (szyfrowany lokalnie algorytmem AES-256) i przechowywany w odizolowanym magazynie (Sejfie Oryginałów) przez określony czas retencji. Odzyskanie oryginału dostępne jest wyłącznie dla użytkowników z odpowiednim uprawnieniem nadanym przez Administratora, wymaga podania pisemnego uzasadnienia oraz jest rejestrowane w dzienniku.                  |
| **Obsługa transmisji na żywo**                                              | Transmisja na żywo (protokół RTMP/SRT na wejściu i wyjściu) przetwarzana jest z buforem opóźnienia (domyślnie 10–15 sekund), co pozwala na bieżącą detekcję i pseudonimizację obrazu oraz mowy.                                                                                                                                                                                                 |
| **Przejrzenie i poprawienie wyników przez redaktora przed publikacją**      | Pobranie przetworzonego pliku przez Pracownika jest zablokowane do czasu zatwierdzenia nagrania przez Redaktora. Redaktor nie edytuje wideo ręcznie.                                                                                                                                                                                                                                            |
| **Platforma i język działania**                                             | Aplikacja webowa przystosowana do komputerów stacjonarnych i laptopów. Interfejs użytkownika w języku polskim, rozpoznawanie danych w mowie obsługują język polski i angielski.                                                                                                                                                                                                                 |

## 2. Macierz kompetencji zespołu

Macierz obejmuje technologie przyjęte dla projektu w sekcji 9.1. Jest to **wstępna propozycja podziału kompetencji**, przygotowana na potrzeby planowania prac; przed rozpoczęciem implementacji każdy członek zespołu powinien potwierdzić swoją samoocenę. Dzięki temu zadania w każdym obszarze mają co najmniej jedną osobę o poziomie zaawansowanym, a pozostałe osoby mogą rozwijać kompetencje przez pracę w parach i przegląd zmian.

| Poziom           | Znaczenie                                                                                          |
| ---------------- | -------------------------------------------------------------------------------------------------- |
| **Brak**         | Brak praktycznego doświadczenia; zadania wymagają wprowadzenia i pracy pod opieką.                 |
| **Podstawowe**   | Umożliwia realizację typowych, wyraźnie zdefiniowanych zadań z dokumentacją lub wsparciem zespołu. |
| **Zaawansowane** | Umożliwia samodzielne projektowanie rozwiązania, realizację zadań oraz przegląd zmian innych osób. |

| Obszar / technologia         | Filip Trzciński | Maciej Babral | Michał Firek |
| ---------------------------- | --------------- | ------------- | ------------ |
| **Python**                   | Podstawowe      | Podstawowe    | Zaawansowane |
| **FastAPI**                  | Podstawowe      | Podstawowe    | Podstawowe   |
| **SQLAlchemy**               | Zaawansowane    | Podstawowe    | Zaawansowane |
| **SQLite**                   | Zaawansowane    | Zaawansowane  | Zaawansowane |
| **TypeScript**               | Podstawowe      | Zaawansowane  | Podstawowe   |
| **React**                    | Podstawowe      | Zaawansowane  | Podstawowe   |
| **Vite + Tailwind CSS**      | Podstawowe      | Zaawansowane  | Zaawansowane |
| **OpenCV + FFmpeg**          | Zaawansowane    | Brak          | Brak         |
| **YOLO**                     | Podstawowe      | Brak          | Brak         |
| **PaddleOCR**                | Podstawowe      | Brak          | Brak         |
| **ASR i przetwarzanie mowy** | Podstawowe      | Podstawowe    | Podstawowe   |
| **2FAS Auth + AES-256**      | Zaawansowane    | Podstawowe    | Zaawansowane |

## 3. Pytania do klienta i uzyskane odpowiedzi

Pierwotne zapytanie od klienta nie wystarczało do rozpoczęcia prac projektowych ani wdrożeniowych. Nie precyzowało ono m.in. obsługiwanych formatów plików, kodeków i strumieni, maksymalnego czasu trwania materiałów oraz rozdzielczości, dopuszczalnego opóźnienia transmisji na żywo, zasad wykluczania reportera z pseudonimizacji, zakresu konfiguracji, progów jakości rozpoznawania/detekcji, polityki retencji danych, zasad uwierzytelniania ani sposobu szyfrowania i kontrolowanego odzyskiwania oryginałów.

Poniżej zestawiono pytania sformułowane w celu uszczegółowienia wymagań funkcjonalnych i niefunkcjonalnych wraz z odpowiedziami oraz przyjętymi założeniami wymagającymi potwierdzenia z klientem.

| Lp. | Pytanie do klienta                                                      | Odpowiedź / Uzyskane ustalenie                                                                                                                                      | Uwagi                                                                                              |
| --- | ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| 1   | W jakiej formie dostarczana ma być aplikacja?                           | Dowolna forma (`web`, `standalone`).                                                                                                                                | Dopuszczalna forma webowa lub samodzielna (`standalone`).                                          |
| 2   | Jakie są źródła i formaty wejścia/wyjścia materiałów?                   | Pliki (`FILE(S)`) oraz strumienie `RTSP`; formaty `MP4`, `MOV`, `MP3`, kodeki `H.264` / `H.265`.                                                                    | Obsługa przetwarzania wsadowego/wieloplikowego oraz transmisji strumieniowych `RTSP`.              |
| 3   | Jakie są ograniczenia długości i rozdzielczości materiałów?             | Maksymalna długość nagrania: do $30\text{ min}$; rozdzielczości: od `720p` do `4K`.                                                                                 | Górny limit czasu materiału oraz zakres obsługiwanych rozdzielczości wideo.                        |
| 4   | Jakie jest dopuszczalne opóźnienie w transmisji na żywo?                | Do $15\text{ s}$.                                                                                                                                                   | Maksymalne opóźnienie strumienia na żywo od wejścia do wyjścia.                                    |
| 5   | Jakie języki ma wspierać system i w jakim języku jest interfejs?        | Obsługa języków polskiego i angielskiego; interfejs w języku polskim.                                                                                               | Wsparcie przetwarzania/obsługi PL/EN oraz polski interfejs użytkownika.                            |
| 6   | Czy wszystkie osoby w materiale podlegają pseudonimizacji?              | Tożsamość wszystkich osób poza reporterem; modyfikacja głosu również poza reporterem. Reporter identyfikowany na podstawie zdjęć.                                   | Wykluczenie reportera z maskowania twarzy i modyfikacji głosu na podstawie wzorców zdjęciowych.    |
| 7   | Jakie elementy obrazu i dźwięku są traktowane jako dane osobowe (RODO)? | Twarze (`FACE`), tekst w kadrze (`TXT`), głos (`VOICE`) oraz tablice rejestracyjne, z ciągłym śledzeniem obiektów do maskowania.                                    | Elementy wymagające ochrony jako dane osobowe zgodnie z RODO wraz ze śledzeniem obiektów w czasie. |
| 8   | Czy użytkownik/redaktor może wybierać, co jest pseudonimizowane?        | Tak – konfiguracja wyboru zakresu pseudonimizacji: `FACE`, `TXT`, `VOICE` (bez ręcznej edycji masek wideo).                                                         | Przełączniki wyboru zakresu pseudonimizacji; brak ręcznego rysowania masek przez redaktora.        |
| 9   | Jak realizowana jest odwracalność pseudonimizacji?                      | Pseudonimizacja odwracalna z lokalnym szyfrowaniem danych (`AES-256`).                                                                                              | Lokalny algorytm szyfrowania symetrycznego `AES-256` zapewniający kontrolowaną odwracalność.       |
| 10  | Jakie są wymagane progi jakości detekcji i rozpoznawania mowy?          | Wykrywanie twarzy (`FACE DETECT`): $\ge 97\%$, tablice rejestracyjne: $\ge 95\%$, tekst w kadrze: $\ge 95\%$, `WER`: $\le 10\%$ (skuteczność rozpoznawania $90\%$). | Mierzalne progi jakościowe dla modeli wizyjnych oraz rozpoznawania mowy (`WER` – Word Error Rate). |
| 11  | Jakie statystyki ma udostępniać system?                                 | Statystyki dla pliku oraz globalne: ile słów usunięto, wydajność oraz ilość przetworzonych danych.                                                                  | Widoki statystyk na poziomie pojedynczego pliku oraz zestawienia globalne.                         |
| 12  | Jak ma działać retencja danych i mechanizm logowania?                   | Retencja danych konfigurowalna (od $5\text{ dni}$ do $7\text{ dni}$); logowanie z uwierzytelnianiem dwuskładnikowym (`2FA`).                                        | Zakres czasu przechowywania danych ustawiany w konfiguracji oraz wymóg `2FA` przy logowaniu.       |
| 13  | Jakie standardy dostępności ma spełniać interfejs GUI?                  | Zgodność z `WCAG 2.1` na poziomie `AA`.                                                                                                                             | Wymóg dostępności interfejsu graficznego zgodny ze standardem `WCAG 2.1 AA`.                       |

### Czy wszystkie wymagania klienta są możliwe do spełnienia?

**TAK, z zastrzeżeniami.** Potwierdzone przez klienta parametry określają konkretne ramy techniczne, jednak należy uwzględnić następujące zastrzeżenia, które należy przekazać klientowi:

1. **Brak 100% skuteczności modeli AI i przetwarzania multimediów** – potwierdzone progi jakości (`FACE DETECT` $\ge 97\%$, tablice rejestracyjne $\ge 95\%$, tekst w kadrze $\ge 95\%$, `WER` $\le 10\%$) oznaczają, że w trudnych warunkach oświetleniowych, przy szybkim ruchu, zakłóceniach akustycznych lub nietypowych akcentach mogą zdarzać się pojedyncze błędy. Niezbędna jest weryfikacja i akceptacja materiału przez Redaktora przed publikacją.

2. **Bufor opóźnienia w transmisji na żywo** – utrzymanie opóźnienia do $15\text{ s}$ wymaga odpowiedniego buforowania strumienia `RTSP` oraz wydajności obliczeniowej zapewniającej przetwarzanie w czasie zbliżonym do rzeczywistego dla rozdzielczości od `720p` do `4K`.

3. **Bezpieczeństwo lokalnego szyfrowania `AES-256` i odzyskiwania oryginałów** – odwracalność pseudonimizacji i odzyskiwanie oryginałów przez Redaktora lub Administratora wymagają bezpiecznego zarządzania kluczami szyfrowania, egzekwowania `2FA` oraz kontroli uprawnień i dziennika zdarzeń.

4. **Identyfikacja reportera na podstawie zdjęć** – wykluczenie reportera z pseudonimizacji twarzy i głosu na podstawie zdjęć referencyjnych może wymagać aktualizacji wzorców przy zmianie wyglądu lub warunków nagrania.

## 4. Wymagania systemowe

Wymagania systemowe uszczegóławiają oczekiwania biznesowe i użytkowe w formie mierzalnych specyfikacji dla zespołu projektowego, architektów, programistów i testerów.

### 4.1. Wymagania funkcjonalne

| ID      | Opis wymagania                                                                                                                                                                                                                                                                                                                                                          |
| :------ | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `WF-01` | System umożliwia logowanie z użyciem uwierzytelniania dwuskładnikowego (`2FA`) oraz obsługuje trzy role: **Pracownik**, **Redaktor** i **Administrator**.                                                                                                                                                                                                               |
| `WF-02` | **Administrator** może tworzyć konta użytkowników oraz przypisywać i zmieniać ich role (**Pracownik**, **Redaktor**, **Administrator**).                                                                                                                                                                                                                                |
| `WF-03` | System egzekwuje uprawnienia ról: **Pracownik** wrzuca pliki do przetwarzania, zmienia konfigurację pseudonimizacji, przegląda przetworzone materiały i pobiera wyłącznie zaakceptowane przez **Redaktora** nagrania; **Redaktor** wykonuje operacje **Pracownika** i akceptuje nagrania; **Administrator** ma pełen zakres funkcji, w tym odczyt dziennika audytowego. |
| `WF-04` | System przyjmuje pliki multimedialne (`FILE(S)`) w formatach `MP4`, `MOV` i `MP3` (kodeki wideo `H.264` / `H.265`) o długości do $30\text{ min}$ i rozdzielczości od `720p` do `4K`.                                                                                                                                                                                    |
| `WF-05` | System przyjmuje transmisje na żywo ze strumieni `RTSP` (rozdzielczość `720p`–`4K`, kodeki `H.264` / `H.265`) i poddaje je pseudonimizacji.                                                                                                                                                                                                                             |
| `WF-06` | System umożliwia użytkownikowi zmianę konfiguracji zakresu pseudonimizacji (`FACE`, `TXT`, `VOICE`) podczas przesyłania materiałów do przetworzenia.                                                                                                                                                                                                                    |
| `WF-07` | System identyfikuje reportera na podstawie wgranych zdjęć referencyjnych i wyklucza go z maskowania twarzy oraz modyfikacji głosu, pseudonimizując pozostałe osoby w materiale.                                                                                                                                                                                         |
| `WF-08` | System wykonuje pseudonimizację obrazu (twarze `FACE`, tablice rejestracyjne, tekst w kadrze `TXT`) oraz ścieżki dźwiękowej (modyfikacja głosu `VOICE` poza reporterem oraz usuwanie/maskowanie wypowiadanych danych osobowych) z obsługą języków polskiego i angielskiego.                                                                                             |
| `WF-09` | System szyfruje oryginalne nagrania lokalnie algorytmem `AES-256` oraz umożliwia ich odszyfrowanie i odzyskanie wyłącznie użytkownikowi z rolą **Redaktor** lub **Administrator**.                                                                                                                                                                                      |
| `WF-10` | System egzekwuje konfigurowalny okres retencji danych w zakresie od $5\text{ dni}$ do $7\text{ dni}$.                                                                                                                                                                                                                                                                   |
| `WF-11` | System generuje i prezentuje statystyki dla pojedynczego pliku oraz statystyki globalne, obejmujące liczbę usuniętych słów, wydajność przetwarzania oraz ilość przetworzonych danych.                                                                                                                                                                                   |
| `WF-12` | System zapisuje żądania dostępu do oryginałów w tabeli dziennika audytowego w bazie danych (kto, kiedy, powód dostępu) oraz umożliwia **Administratorowi** odczyt danych z tego dziennika.                                                                                                                                                                              |

### 4.2. Wymagania niefunkcjonalne

| ID      | Typ                                         | Wymaganie                                                                                                                                 | Miara / kryterium weryfikacji                                                                                                                                                                     |
| :------ | :------------------------------------------ | :---------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `NF-01` | Produktowe (skuteczność detekcji)           | Skuteczność wykrywania twarzy (`FACE DETECT`) w materiale wideo.                                                                          | Co najmniej $97\%$ poprawnych wykryć na zestawie testowym dla rozdzielczości `720p`–`4K`.                                                                                                         |
| `NF-02` | Produktowe (skuteczność detekcji)           | Skuteczność wykrywania tablic rejestracyjnych oraz tekstu w kadrze (`TXT`).                                                               | Co najmniej $95\%$ poprawnych wykryć dla tablic rejestracyjnych i co najmniej $95\%$ dla tekstu w kadrze na zestawie testowym.                                                                    |
| `NF-03` | Produktowe (rozpoznawanie mowy)             | Jakość rozpoznawania mowy mierzona współczynnikiem błędu słów (`WER` – _Word Error Rate_) dla języka polskiego i angielskiego.            | `WER` $\le 10\%$ (skuteczność rozpoznawania na poziomie co najmniej $90\%$) na zestawie testowym nagrań.                                                                                          |
| `NF-04` | Produktowe (wydajność / czas rzeczywisty)   | Maksymalne opóźnienie przetwarzania transmisji na żywo (`RTSP`) od wejścia strumienia do wyjścia po pseudonimizacji.                      | Opóźnienie nie większe niż $15\text{ s}$ dla $95\%$ próbek w strumieniu `720p`–`4K` (`H.264` / `H.265`).                                                                                          |
| `NF-05` | Produktowe (ciągłość przetwarzania)         | Ciągłe śledzenie obiektów do maskowania w kadrze oraz zapewnienie jakości przetwarzania (weryfikacja wyników modeli i spójności wyjścia). | Stabilne śledzenie wykrytych obiektów w czasie oraz pozytywny wynik testów jakościowych na zestawach testowych obrazu i mowy.                                                                     |
| `NF-06` | Produktowe (odporność i odwracalność)       | Odporność spseudonimizowanego materiału wyjściowego na nieuprawnione odtworzenie tożsamości przy zachowaniu kontrolowanej odwracalności.  | Brak możliwości odtworzenia zamaskowanych twarzy, tablic, tekstu i głosu z samego materiału wynikowego; poprawne odzyskanie oryginału przez **Redaktora** lub **Administratora**.                 |
| `NF-07` | Produktowe (bezpieczeństwo kryptograficzne) | Szyfrowanie oryginalnych nagrań w spoczynku oraz uwierzytelnianie użytkowników i kontrola uprawnień.                                      | Szyfrowanie lokalne algorytmem `AES-256`; wymóg przejścia `2FA`; próba pobrania niezaakceptowanego pliku przez **Pracownika** lub odzyskania oryginału bez uprawnień zwraca błąd dostępu (`403`). |
| `NF-08` | Produktowe (użyteczność i dostępność)       | Zgodność interfejsu graficznego (`GUI` w języku polskim) ze standardem dostępności `WCAG 2.1`.                                            | Zgodność z `WCAG 2.1` na poziomie `AA` zweryfikowana audytem dostępności oraz testem z użytkownikami.                                                                                             |
| `NF-09` | Zewnętrzne (prawne – RODO)                  | Przetwarzanie danych osobowych i nagrań zgodnie z RODO oraz egzekwowanie konfigurowalnej retencji (`5 dni` – `7 dni`).                    | Poprawne usuwanie/wygaszanie danych w skonfigurowanym okresie $5\text{ dni}$ – $7\text{ dni}$ oraz spełnienie wymogów RODO.                                                                       |

### 5.1. Struktury danych (encje)

Wszystkie nazwy tabel i atrybutów w relacyjnej bazie danych **SQLite** zapisywane są w konwencji `snake_case`. W przypadku transmisji na żywo (`RTSP`) strumień jest automatycznie dzielony na segmenty o maksymalnym czasie trwania $30\text{ min}$, a dla każdego segmentu tworzony jest odrębny obiekt `media` wraz z powiązanymi rekordami plików i statystyk.

#### 1. `users` (Użytkownicy systemu)

| Nazwa pola      | Typ danych                                       | Ograniczenia              | Wartość domyślna    | Opis                                 |
| --------------- | ------------------------------------------------ | ------------------------- | ------------------- | ------------------------------------ |
| `id`            | `UUID`                                           | `PRIMARY KEY`, `NOT NULL` | generowany `UUIDv4` | Unikalny identyfikator użytkownika   |
| `email`         | `VARCHAR(255)`                                   | `UNIQUE`, `NOT NULL`      | brak                | Adres e-mail pełniący funkcję loginu |
| `password_hash` | `VARCHAR(255)`                                   | `NOT NULL`                | brak                | Skrót (hash) hasła użytkownika       |
| `role`          | `ENUM('PRACOWNIK', 'REDAKTOR', 'ADMINISTRATOR')` | `NOT NULL`                | `'PRACOWNIK'`       | Rola użytkownika w systemie          |
| `is_active`     | `BOOLEAN`                                        | `NOT NULL`                | `TRUE`              | Flaga aktywności konta użytkownika   |
| `created_at`    | `DATETIME`                                       | `NOT NULL`                | `CURRENT_TIMESTAMP` | Data i czas utworzenia konta         |

#### 2. `media` (Materiał / projekt)

| Nazwa pola      | Typ danych                                | Ograniczenia                                           | Wartość domyślna    | Opis                                                                       |
| --------------- | ----------------------------------------- | ------------------------------------------------------ | ------------------- | -------------------------------------------------------------------------- |
| `id`            | `UUID`                                    | `PRIMARY KEY`, `NOT NULL`                              | generowany `UUIDv4` | Unikalny identyfikator materiału (projektu)                                |
| `created_by`    | `UUID`                                    | `FOREIGN KEY -> users(id)`, `NOT NULL`                 | brak                | Użytkownik, który utworzył/przesłał materiał                               |
| `media_file_id` | `UUID`                                    | `FOREIGN KEY -> media_files(id)`, `UNIQUE`, `NOT NULL` | brak                | Relacja `1:1` do metadanych pliku/segmentu multimedialnego                 |
| `name`          | `VARCHAR(255)`                            | `NOT NULL`                                             | brak                | Nazwa materiału (lub nazwa segmentu $30\text{ min}$ dla strumienia `RTSP`) |
| `status`        | `ENUM('NIEZATWIERDZONY', 'ZATWIERDZONY')` | `NOT NULL`                                             | `'NIEZATWIERDZONY'` | Stan akceptacji materiału przez Redaktora                                  |
| `created_at`    | `DATETIME`                                | `NOT NULL`                                             | `CURRENT_TIMESTAMP` | Data i czas utworzenia materiału                                           |

#### 3. `media_files` (Metadane pliku / segmentu multimedialnego)

| Nazwa pola               | Typ danych                          | Ograniczenia                                                    | Wartość domyślna    | Opis                                                                             |
| ------------------------ | ----------------------------------- | --------------------------------------------------------------- | ------------------- | -------------------------------------------------------------------------------- |
| `id`                     | `UUID`                              | `PRIMARY KEY`, `NOT NULL`                                       | generowany `UUIDv4` | Unikalny identyfikator pliku multimedialnego                                     |
| `duration`               | `INTEGER`                           | `NOT NULL`, `CHECK (duration > 0 AND duration <= 1800)`         | brak                | Czas trwania materiału w sekundach (maksymalnie $30\text{ min} = 1800\text{ s}$) |
| `format`                 | `ENUM('MP4', 'MOV', 'MP3', 'RTSP')` | `NOT NULL`                                                      | brak                | Format pliku wejściowego lub źródła strumieniowego                               |
| `codec`                  | `VARCHAR(32)`                       | `NULL`                                                          | `NULL`              | Kodek multimedialny (np. `H.264`, `H.265`, `MP3`)                                |
| `resolution`             | `VARCHAR(16)`                       | `NULL`                                                          | `NULL`              | Rozdzielczość wideo (np. `720p`, `1080p`, `4K`; `NULL` dla plików `MP3`)         |
| `uploaded_at`            | `DATETIME`                          | `NOT NULL`                                                      | `CURRENT_TIMESTAMP` | Data i czas przesłania lub zarejestrowania segmentu                              |
| `original_file_id`       | `UUID`                              | `FOREIGN KEY -> original_files(id)`, `UNIQUE`, `NOT NULL`       | brak                | Relacja `1:1` do zaszyfrowanego pliku źródłowego                                 |
| `processed_file_id`      | `UUID`                              | `FOREIGN KEY -> processed_files(id)`, `UNIQUE`, `NULL`          | `NULL`              | Relacja `1:1` do pliku wynikowego po pseudonimizacji                             |
| `media_configuration_id` | `UUID`                              | `FOREIGN KEY -> media_configurations(id)`, `UNIQUE`, `NOT NULL` | brak                | Relacja `1:1` do konfiguracji zakresu pseudonimizacji                            |
| `reporter_id`            | `UUID`                              | `FOREIGN KEY -> reporters(id)`, `NULL`                          | `NULL`              | Relacja opcjonalna do wzorców reportera wykluczonego z maskowania                |
| `media_statistics_id`    | `UUID`                              | `FOREIGN KEY -> media_statistics(id)`, `UNIQUE`, `NULL`         | `NULL`              | Relacja `1:1` do statystyk przetworzenia materiału                               |

#### 4. `original_files` (Pliki źródłowe w Sejfie Oryginałów)

| Nazwa pola       | Typ danych     | Ograniczenia                                             | Wartość domyślna    | Opis                                                   |
| ---------------- | -------------- | -------------------------------------------------------- | ------------------- | ------------------------------------------------------ |
| `id`             | `UUID`         | `PRIMARY KEY`, `NOT NULL`                                | generowany `UUIDv4` | Unikalny identyfikator pliku oryginalnego              |
| `name`           | `VARCHAR(255)` | `NOT NULL`                                               | brak                | Oryginalna nazwa pliku źródłowego                      |
| `path`           | `VARCHAR(512)` | `UNIQUE`, `NOT NULL`                                     | brak                | Ścieżka do zaszyfrowanego pliku w Sejfie Oryginałów    |
| `vault_entry_id` | `UUID`         | `FOREIGN KEY -> vault_entries(id)`, `UNIQUE`, `NOT NULL` | brak                | Relacja `1:1` do wpisu z kluczem szyfrującym `AES-256` |

#### 5. `processed_files` (Pliki wynikowe po pseudonimizacji)

| Nazwa pola | Typ danych     | Ograniczenia              | Wartość domyślna    | Opis                                                                                           |
| ---------- | -------------- | ------------------------- | ------------------- | ---------------------------------------------------------------------------------------------- |
| `id`       | `UUID`         | `PRIMARY KEY`, `NOT NULL` | generowany `UUIDv4` | Unikalny identyfikator pliku przetworzonego                                                    |
| `name`     | `VARCHAR(255)` | `NOT NULL`                | brak                | Nazwa wygenerowanego pliku wynikowego                                                          |
| `path`     | `VARCHAR(512)` | `UNIQUE`, `NOT NULL`      | brak                | Ścieżka do pliku wynikowego w magazynie multimediów (status akceptacji określa `media.status`) |

#### 6. `media_configurations` (Konfiguracja pseudonimizacji)

| Nazwa pola | Typ danych | Ograniczenia                                     | Wartość domyślna    | Opis                                                                                |
| ---------- | ---------- | ------------------------------------------------ | ------------------- | ----------------------------------------------------------------------------------- |
| `id`       | `UUID`     | `PRIMARY KEY`, `NOT NULL`                        | generowany `UUIDv4` | Unikalny identyfikator konfiguracji przetwarzania                                   |
| `media_id` | `UUID`     | `FOREIGN KEY -> media(id)`, `UNIQUE`, `NOT NULL` | brak                | Relacja `1:1` do materiału (projektu)                                               |
| `text`     | `BOOLEAN`  | `NOT NULL`                                       | `TRUE`              | Flaga aktywacji pseudonimizacji tekstu w kadrze (`TXT`) oraz tablic rejestracyjnych |
| `voice`    | `BOOLEAN`  | `NOT NULL`                                       | `TRUE`              | Flaga aktywacji pseudonimizacji głosu i wypowiadanych danych osobowych (`VOICE`)    |
| `face`     | `BOOLEAN`  | `NOT NULL`                                       | `TRUE`              | Flaga aktywacji pseudonimizacji twarzy (`FACE`)                                     |

#### 7. `reporters` (Wzorce referencyjne reportera)

| Nazwa pola   | Typ danych     | Ograniczenia              | Wartość domyślna    | Opis                                                       |
| ------------ | -------------- | ------------------------- | ------------------- | ---------------------------------------------------------- |
| `id`         | `UUID`         | `PRIMARY KEY`, `NOT NULL` | generowany `UUIDv4` | Unikalny identyfikator profilu wzorców reportera           |
| `image_path` | `VARCHAR(512)` | `NULL`                    | `NULL`              | Ścieżka do zdjęcia referencyjnego reportera (`JPG`, `PNG`) |
| `voice_path` | `VARCHAR(512)` | `NULL`                    | `NULL`              | Ścieżka do próbki głosu reportera (`MP3`)                  |

#### 8. `media_statistics` (Statystyki przetwarzania materiału)

| Nazwa pola           | Typ danych | Ograniczenia                                     | Wartość domyślna    | Opis                                                   |
| -------------------- | ---------- | ------------------------------------------------ | ------------------- | ------------------------------------------------------ |
| `id`                 | `UUID`     | `PRIMARY KEY`, `NOT NULL`                        | generowany `UUIDv4` | Unikalny identyfikator rekordu statystyk               |
| `media_id`           | `UUID`     | `FOREIGN KEY -> media(id)`, `UNIQUE`, `NOT NULL` | brak                | Relacja `1:1` do materiału (projektu)                  |
| `removed_words`      | `INTEGER`  | `NOT NULL`, `CHECK (removed_words >= 0)`         | `0`                 | Liczba usuniętych/zamaskowanych słów wrażliwych        |
| `detected_faces`     | `INTEGER`  | `NOT NULL`, `CHECK (detected_faces >= 0)`        | `0`                 | Liczba wykrytych i zamaskowanych twarzy                |
| `detected_texts`     | `INTEGER`  | `NOT NULL`, `CHECK (detected_texts >= 0)`        | `0`                 | Liczba wykrytych fragmentów tekstu w kadrze            |
| `detected_plates`    | `INTEGER`  | `NOT NULL`, `CHECK (detected_plates >= 0)`       | `0`                 | Liczba wykrytych tablic rejestracyjnych                |
| `processing_time_ms` | `BIGINT`   | `NOT NULL`, `CHECK (processing_time_ms >= 0)`    | `0`                 | Całkowity czas przetwarzania materiału w milisekundach |
| `processed_bytes`    | `BIGINT`   | `NOT NULL`, `CHECK (processed_bytes >= 0)`       | `0`                 | Wielkość przetworzonych danych w bajtach               |

#### 9. `vault_entries` (Klucze szyfrujące Sejfu Oryginałów)

| Nazwa pola       | Typ danych     | Ograniczenia              | Wartość domyślna    | Opis                                                             |
| ---------------- | -------------- | ------------------------- | ------------------- | ---------------------------------------------------------------- |
| `id`             | `UUID`         | `PRIMARY KEY`, `NOT NULL` | generowany `UUIDv4` | Unikalny identyfikator wpisu w Sejfie Oryginałów                 |
| `encryption_key` | `VARCHAR(512)` | `NOT NULL`                | brak                | Klucz szyfrowania symetrycznego przypisany do oryginalnego pliku |
| `algorithm`      | `VARCHAR(32)`  | `NOT NULL`                | `'AES-256'`         | Zastosowany algorytm szyfrowania                                 |
| `created_at`     | `DATETIME`     | `NOT NULL`                | `CURRENT_TIMESTAMP` | Data i czas wygenerowania klucza                                 |

#### 10. `encrypted_data_access_logs` (Dziennik dostępu do zaszyfrowanych danych)

| Nazwa pola    | Typ danych | Ograniczenia                           | Wartość domyślna    | Opis                                                                                         |
| ------------- | ---------- | -------------------------------------- | ------------------- | -------------------------------------------------------------------------------------------- |
| `id`          | `UUID`     | `PRIMARY KEY`, `NOT NULL`              | generowany `UUIDv4` | Unikalny identyfikator zdarzenia dostępu do zaszyfrowanych danych                            |
| `user_id`     | `UUID`     | `FOREIGN KEY -> users(id)`, `NOT NULL` | brak                | Użytkownik (**Redaktor** lub **Administrator**) żądający dostępu do zaszyfrowanego oryginału |
| `media_id`    | `UUID`     | `FOREIGN KEY -> media(id)`, `NOT NULL` | brak                | Materiał, którego zaszyfrowany oryginał został udostępniony                                  |
| `description` | `TEXT`     | `NOT NULL`                             | brak                | Uzasadnienie (powód) żądania dostępu do zaszyfrowanych danych                                |
| `created_at`  | `DATETIME` | `NOT NULL`                             | `CURRENT_TIMESTAMP` | Dokładny znacznik czasu uzyskania dostępu do zaszyfrowanych danych                           |

#### 11. `retention_policies` (Konfiguracja retencji danych)

| Nazwa pola       | Typ danych | Ograniczenia                                                      | Wartość domyślna    | Opis                                                                              |
| ---------------- | ---------- | ----------------------------------------------------------------- | ------------------- | --------------------------------------------------------------------------------- |
| `id`             | `UUID`     | `PRIMARY KEY`, `NOT NULL`                                         | generowany `UUIDv4` | Unikalny identyfikator konfiguracji retencji                                      |
| `retention_days` | `INTEGER`  | `NOT NULL`, `CHECK (retention_days >= 5 AND retention_days <= 7)` | `7`                 | Liczba dni przechowywania materiałów w systemie ($5\text{ dni}$ – $7\text{ dni}$) |
| `updated_by`     | `UUID`     | `FOREIGN KEY -> users(id)`, `NOT NULL`                            | brak                | **Administrator**, który dokonał ostatniej zmiany ustawień retencji               |
| `updated_at`     | `DATETIME` | `NOT NULL`                                                        | `CURRENT_TIMESTAMP` | Data i czas ostatniej aktualizacji polityki retencji                              |

### 5.2. Formaty multimediów i parametry przetwarzania

| Rodzaj źródła / kanału             | Formaty / protokoły                         | Kodeki i parametry techniczne                                                         | Uwagi                                                                                   |
| ---------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **Pliki wideo**                    | `MP4`, `MOV`                                | Kodeki `H.264` / `H.265`, rozdzielczości `720p`–`4K`, czas trwania do $30\text{ min}$ | Przetwarzanie wsadowe wielu plików (`FILE(S)`).                                         |
| **Pliki audio**                    | `MP3`                                       | Kodek `MP3`, czas trwania do $30\text{ min}$                                          | Pseudonimizacja głosu (`VOICE`, poza reporterem) oraz danych osobowych w mowie (PL/EN). |
| **Transmisja na żywo**             | Strumień `RTSP`                             | Kodeki `H.264` / `H.265`, rozdzielczości `720p`–`4K`                                  | Przetwarzanie strumieniowe z opóźnieniem do $15\text{ s}$.                              |
| **Zdjęcia referencyjne reportera** | Popularne formaty graficzne ( `JPG`, `PNG`) | Wykorzystywane do identyfikacji reportera                                             | Wykluczenie reportera z maskowania twarzy.                                              |
| **Próbka głosu reportera**         | `MP3`                                       | Wykorzystywane do identyfikacji reportera                                             | Wykluczenie reportera z modyfikacji głosu.                                              |

### 5.3. Warunki sterujące

- **Zakres pseudonimizacji (`FACE`, `TXT`, `VOICE`)** jest wybierany podczas przesyłania materiału oraz może być modyfikowany przez użytkownika.

- **Wykluczenie reportera** następuje na podstawie zdefiniowanych zdjęć referencyjnych i próbki głosu – twarz oraz głos reportera nie podlegają pseudonimizacji, natomiast pozostałe osoby, tablice rejestracyjne oraz dane na ekranie są przetwarzane zgodnie z konfiguracją.

- **Szyfrowanie i odzyskiwanie oryginału** odbywa się z wykorzystaniem lokalnego szyfrowania `AES-256`; dostęp do odzyskania oryginalnego nagrania ma wyłącznie użytkownik z rolą **Redaktor** lub **Administrator** po uwierzytelnieniu `2FA`.

- **Dziennik audytowy i logi systemowe** – dziennik audytowy jest przechowywany jako tabela w bazie danych i rejestruje żądania dostępu do oryginałów (kto, kiedy, powód dostępu), z możliwością odczytu danych z tego dziennika przez **Administratora**; odmowy dostępu zapisywane są w logach systemowych.

- **Retencja danych** podlega konfiguracji w zakresie od 5 dni do 7 dni – po upływie skonfigurowanego okresu dane/materiały są usuwane zgodnie z polityką retencji.

- **Rejestrowanie statystyk** obejmuje dane dla pojedynczego pliku oraz statystyki globalne (liczba usuniętych słów, wydajność przetwarzania, ilość przetworzonych danych).

## 6. Model systemu

### 6.1. Opis tabelaryczny

| Element modelu          | Opis                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Aktorzy**             | **Pracownik**, **Redaktor**, **Administrator**, zewnętrzne źródło strumienia `RTSP` / plików multimedialnych, moduły przetwarzania AI/CV/mowy oraz mechanizm retencji/zegar systemowy.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Opis ogólny**         | System zapewnia automatyczną, odwracalną pseudonimizację danych osobowych (twarze `FACE`, tablice rejestracyjne, tekst w kadrze `TXT`, głos i wypowiadane dane osobowe `VOICE`, z wyłączeniem reportera identyfikowanego po zdjęciach) dla plików (`MP4`, `MOV`, `MP3`) oraz transmisji na żywo (`RTSP`), według konfiguracji podanej przez użytkownika przy przesyłaniu materiału. Umożliwia akceptację materiałów przez **Redaktora**, pobieranie zaakceptowanych wyników przez **Pracownika**, kontrolowane odzyskiwanie zaszyfrowanych (`AES-256`) oryginałów przez **Redaktora** lub **Administratora**, odczyt dziennika audytowego (tabela w bazie danych) przez **Administratora** oraz prezentację statystyk dla pliku i globalnych. |
| **Przetwarzane dane**   | Konta i role użytkowników (`2FA`), pliki wideo/audio (`MP4`, `MOV`, `MP3`, `H.264`/`H.265`, `720p`–`4K`, do $30\text{ min}$), strumienie `RTSP`, zdjęcia referencyjne reportera, konfiguracja zakresu pseudonimizacji (`FACE`, `TXT`, `VOICE`) podana przy przesyłaniu materiału, zaszyfrowane (`AES-256`) oryginały, materiały po pseudonimizacji, status akceptacji, wpisy dziennika audytowego w bazie danych (kto, kiedy, powód dostępu), logi odmów dostępu oraz statystyki (dla pliku i globalne).                                                                                                                                                                                                                                      |
| **Wyzwalacze procesów** | Przesłanie plików lub uruchomienie strumienia `RTSP` wraz z konfiguracją zakresu pseudonimizacji zdefiniowaną przez użytkownika; akceptacja materiału przez **Redaktora**; żądanie pobrania przetworzonego materiału, odzyskania oryginału lub odczytu dziennika audytowego przez **Administratora**; upływ skonfigurowanego czasu retencji ($5\text{ dni}$ – $7\text{ dni}$).                                                                                                                                                                                                                                                                                                                                                                |
| **Odpowiedzi systemu**  | Przetworzony materiał z zamaskowanymi danymi i zachowanym obrazem/głosem reportera, udostępnienie zaakceptowanego pliku do pobrania, odszyfrowanie oryginału dla **Redaktora**/**Administratora**, zapis w tabeli dziennika audytowego i udostępnienie jego odczytu **Administratorowi**, aktualizacja statystyk oraz usunięcie danych po upływie retencji.                                                                                                                                                                                                                                                                                                                                                                                   |
| **Uwagi**               | Konfigurację działania systemu definiuje użytkownik podczas przesyłania pliku/materiału do przetwarzania; **Redaktor** nie wykonuje ręcznego nakładania masek ani rozmyć wideo; **Pracownik** pobiera wyłącznie materiały zaakceptowane przez **Redaktora**; odzyskanie oryginału przysługuje wyłącznie **Redaktorowi** lub **Administratorowi**; dziennik audytowy to tabela w bazie danych odczytywana przez **Administratora**; retencja wynosi $5\text{ dni}$ – $7\text{ dni}$, a opóźnienie strumienia na żywo nie przekracza $15\text{ s}$.                                                                                                                                                                                             |

### 6.2. Propozycja interfejsu użytkownika

Proponowany roboczy widok jest inspirowany układem narzędzi realizacyjnych, takim jak OBS Studio: najważniejszy jest duży podgląd materiału, a panele pomocnicze są dostępne bez przechodzenia między wieloma ekranami. Interfejs jest jednak wyraźnie uproszczony i dostosowany do pseudonimizacji, a nie do montażu wideo. Użytkownik nie rysuje masek ani nie edytuje osi czasu; system prezentuje wynik automatycznej detekcji, a Redaktor wybiera zakres przetwarzania i zatwierdza wynik.

![Wizualizacja GUI](images/GUI_Wizualizacja.png)

_Rysunek 1. Propozycja głównego widoku aplikacji dla Pracownika i Redaktora._

Widok obejmuje następujące elementy:

1. **Bibliotekę materiałów** po lewej stronie, z przyciskiem dodania pliku oraz listą materiałów wraz z podstawowymi metadanymi.
2. **Centralny podgląd wyniku** z odtwarzaczem.
3. **Panel konfiguracji pseudonimizacji** po prawej stronie z przełącznikami `Twarze`, `Tekst i tablice` i `Głos` oraz opcją wykluczenia reportera z maskowania.
4. **Panel statusu** przedstawiający postęp zadania, liczbę wykrytych danych wrażliwych oraz szacowany czas ukończenia przetwarzania.
5. **Kontrolę publikacji**: podgląd wyniku jest dostępny przed decyzją, zaś przycisk zatwierdzenia do publikacji pozostaje akcją Redaktora. Materiał niezatwierdzony jest oznaczony widocznym komunikatem.

Układ należy implementować z zachowaniem wymagań `WCAG 2.1 AA`: kontrast nie może być przekazywany wyłącznie kolorem, przełączniki muszą mieć etykiety dostępne dla czytników ekranu, a wszystkie funkcje muszą być obsługiwalne z klawiatury.

### 6.3. Diagram przypadków użycia (UML)

```plantuml
@startuml
left to right direction
skinparam packageStyle rectangle

actor "Pracownik" as Worker
actor "Redaktor" as Editor
actor "Administrator" as Admin
actor "Źródło RTSP" as RtspSource

Worker <|-- Editor
Editor <|-- Admin

rectangle "System pseudonimizacji wideo i audio" {
  usecase "Zaloguj się (2FA)" as UC_Login
  usecase "Zarządzaj kontami i rolami" as UC_Users
  usecase "Prześlij pliki do przetwarzania\n(z konfiguracją FACE, TXT, VOICE)" as UC_Upload
  usecase "Przetwarzaj strumień na żywo (RTSP)" as UC_Live
  usecase "Wykonaj pseudonimizację\nobrazu i dźwięku" as UC_Pseudo
  usecase "Wyklucz reportera\n(zdjęcia referencyjne)" as UC_Reporter
  usecase "Przeglądaj przetworzone materiały" as UC_Browse
  usecase "Zaakceptuj nagranie" as UC_Approve
  usecase "Pobierz zaakceptowany materiał" as UC_Download
  usecase "Odzyskaj oryginalne nagranie\n(AES-256)" as UC_Recover
  usecase "Odczytaj dziennik audytowy\n(tabela w bazie danych)" as UC_Audit
  usecase "Przeglądaj statystyki\n(dla pliku i globalne)" as UC_Stats
  usecase "Skonfiguruj retencję danych\n(5-7 dni)" as UC_Retention
}

Worker --> UC_Login
Worker --> UC_Upload
Worker --> UC_Browse
Worker --> UC_Download
Worker --> UC_Stats

Editor --> UC_Live
Editor --> UC_Approve
Editor --> UC_Recover

Admin --> UC_Users
Admin --> UC_Audit
Admin --> UC_Retention

RtspSource --> UC_Live

UC_Upload ..> UC_Pseudo : <<include>>
UC_Live ..> UC_Pseudo : <<include>>
UC_Pseudo ..> UC_Reporter : <<extend>>
UC_Download ..> UC_Login : <<include>>
UC_Recover ..> UC_Login : <<include>>
UC_Audit ..> UC_Login : <<include>>
@enduml
```

### 6.4. Diagram przepływu danych (DFD)

```plantuml
@startuml
left to right direction

actor "Pracownik" as Worker
actor "Redaktor" as Editor
actor "Administrator" as Admin
actor "Źródło RTSP" as RtspSource

rectangle "1. Uwierzytelnianie,\nrole i retencja" as P1
rectangle "2. Przyjmowanie plików\ni konfiguracji przetwarzania" as P2
rectangle "3. Silnik pseudonimizacji\n(FACE, TXT, VOICE,\nidentyfikacja reportera)" as P3
rectangle "4. Akceptacja,\npobieranie, odzysk\noryginału i audyt" as P4
rectangle "5. Statystyki i retencja\n(5-7 dni)" as P5

database "D1: Użytkownicy,\nrole i ustawienia" as D1
database "D2: Magazyn oryginałów\n(szyfrowanie AES-256)" as D2
database "D3: Materiały przetworzone\ni status akceptacji" as D3
database "D4: Baza danych\n(dziennik audytowy i statystyki)" as D4

Worker --> P1 : poświadczenia, 2FA
Admin --> P1 : konta, role, retencja (5-7 dni)
P1 <--> D1 : dane kont, ról i retencji

Worker --> P2 : pliki MP4, MOV, MP3,\nkonfiguracja (FACE, TXT, VOICE),\nzdjęcia reportera
Editor --> P2 : pliki, konfiguracja,\nzdjęcia reportera
Admin --> P2 : pliki, konfiguracja,\nzdjęcia reportera
RtspSource --> P2 : strumień RTSP (720p-4K)

P2 --> D2 : oryginał (szyfrowanie AES-256)
P2 --> P3 : materiał wejściowy, konfiguracja\ni wzorce reportera

P3 <--> D1 : wzorce reportera
P3 --> D3 : materiał po pseudonimizacji
P3 --> P4 : wynik do przeglądu / emisji
P3 --> P5 : słowa usunięte, czas, wolumen

Editor --> P4 : akceptacja nagrania /\nżądanie oryginału
Admin --> P4 : akceptacja nagrania /\nżądanie oryginału /\nodczyt dziennika audytowego
Worker --> P4 : pobranie zaakceptowanego\nmateriału

D2 --> P4 : zaszyfrowany oryginał
D3 <--> P4 : przetworzone pliki i status
P4 <--> D4 : zapis i odczyt tabeli\ndziennika audytowego
P4 --> Editor : zaakceptowany plik / oryginał
P4 --> Admin : zaakceptowany plik / oryginał /\ndane z dziennika audytowego
P4 --> Worker : zaakceptowany plik

P5 <--> D4 : statystyki pliku i globalne
P5 --> Editor : statystyki
P5 --> Admin : statystyki
P5 --> Worker : statystyki
P5 --> D2 : usuwanie po retencji (5-7 dni)
P5 --> D3 : usuwanie po retencji (5-7 dni)
@enduml
```

## 7. Diagram sekwencji UML

### 7.1. Scenariusz 1: Wgranie materiału, automatyczna pseudonimizacja, przegląd i akceptacja redaktora oraz udostępnienie do publikacji/pobrania

Użytkownik (np. **Pracownik**) podczas przesyłania pliku określa konfigurację zakresu pseudonimizacji (`FACE`, `TXT`, `VOICE`) oraz opcjonalne zdjęcia referencyjne reportera. System zapisuje zaszyfrowany oryginał (`AES-256`), uruchamia automatyczną pseudonimizację, rejestruje statystyki, a następnie **Redaktor** przegląda wynik i zatwierdza nagranie (bez ręcznej edycji masek wideo). Po akceptacji materiał jest dostępny do pobrania/publikacji.

```plantuml
@startuml
autonumber
actor "Użytkownik\n(np. Pracownik)" as User
participant "Interfejs GUI" as UI
participant "Moduł przyjmowania\ni konfiguracji" as Ingest
participant "Magazyn oryginałów\n(AES-256)" as Vault
participant "Silnik pseudonimizacji\n(AI / CV / Audio)" as Engine
participant "Magazyn wyników\ni statystyk" as Store
actor "Redaktor" as Editor

User -> UI : Wybiera plik(i) (MP4/MOV/MP3),\nkonfigurację (FACE, TXT, VOICE)\ni zdjęcia reportera
UI -> Ingest : Przesyła plik, konfigurację i wzorce
Ingest -> Vault : Zapisuje zaszyfrowany oryginał (AES-256)
Vault --> Ingest : Potwierdzenie zapisu

Ingest -> Engine : Uruchamia przetwarzanie\n(plik, konfiguracja, zdjęcia reportera)
activate Engine
Engine -> Engine : Wykrywa/śledzi obiekty (FACE, TXT, tablice)\ni identyfikuje reportera
Engine -> Engine : Modyfikuje głos/dane w mowie (VOICE)\npoza reporterem (PL/EN)
Engine -> Store : Zapisuje materiał po pseudonimizacji\n(status: oczekuje na akceptację)
Engine -> Store : Zapisuje statystyki pliku i globalne\n(usunięte słowa, wydajność, wolumen)
deactivate Engine

Store --> UI : Powiadomienie o gotowości do przeglądu
Editor -> UI : Otwiera materiał do przeglądu
UI -> Store : Pobiera przetworzony materiał i statystyki
Store --> UI : Materiał wynikowy oraz statystyki
Editor -> UI : Akceptuje nagranie (bez ręcznej edycji masek)
UI -> Store : Ustawia status: zaakceptowany

alt Żądanie pobrania przez Pracownika
  User -> UI : Żąda pobrania materiału
  UI -> Store : Sprawdza status akceptacji i rolę
  alt Materiał zaakceptowany
    Store --> UI : Udostępnia plik do pobrania
    UI --> User : Pobranie zaakceptowanego materiału
  else Materiał niezaakceptowany
    Store --> UI : Odmowa pobrania (brak akceptacji Redaktora)
    UI --> User : Komunikat o braku akceptacji
  end
end
@enduml
```

### 7.2. Scenariusz 2: Żądanie dostępu do oryginału przez osobę uprawnioną, weryfikacja uprawnień, zapis w dzienniku audytowym i udostępnienie pliku źródłowego

Odzyskanie oryginalnego nagrania jest możliwe wyłącznie dla osoby posiadającej rolę **Redaktor** lub **Administrator** po przejściu uwierzytelnienia dwuskładnikowego (`2FA`) oraz podaniu powodu dostępu. Odmowy dostępu są rejestrowane w logach systemowych, natomiast w dzienniku audytowym zapisywane są informacje o tym, kto żąda dostępu do oryginału, kiedy oraz z jakiego powodu.

```plantuml
@startuml
autonumber
actor "Osoba żądająca\n(Redaktor / Administrator\nlub inny użytkownik)" as Requester
participant "Interfejs GUI" as UI
participant "Moduł uwierzytelniania\ni autoryzacji (2FA / RBAC)" as Auth
participant "Logi systemowe" as Logs
participant "Baza danych\n(tabela dziennika audytowego)" as AuditDb
participant "Magazyn oryginałów\n(AES-256)" as Vault

Requester -> UI : Żąda dostępu do oryginalnego nagrania\n(podaje powód dostępu)
UI -> Auth : Weryfikuje sesję, 2FA, rolę\noraz powód dostępu
Auth -> Auth : Sprawdza, czy rola to Redaktor lub Administrator

alt Brak uprawnień lub brak ważnego 2FA
  Auth --> Logs : Zapisuje informację o odmowie dostępu\n(użytkownik, rola, czas, zasób, powód odmowy)
  Auth --> UI : Odmowa dostępu (403 Forbidden)
  UI --> Requester : Komunikat o braku uprawnień
else Uprawnienia potwierdzone (Redaktor lub Administrator + 2FA)
  Auth --> AuditDb : INSERT do tabeli dziennika audytowego\n(kto żąda, kiedy, powód dostępu, ID nagrania)
  Auth -> Vault : Żąda odszyfrowania i pobrania oryginału
  Vault -> Vault : Odszyfrowuje plik źródłowy (klucz AES-256)
  Vault --> UI : Przekazuje oryginalny plik źródłowy
  UI --> Requester : Udostępnia oryginalny plik źródłowy
end
@enduml
```

## 8. Projekt architektury systemu

### 8.1. Wysokopoziomowa architektura i opis komponentów

Architektura systemu została zaprojektowana z podziałem na warstwy odpowiedzialne za interakcję z użytkownikiem, orkiestrację zadań i kontrolę dostępu, przetwarzanie multimediów (`AI` / `CV` / `Audio`), bezpieczne przechowywanie zaszyfrowanych oryginałów oraz rejestrowanie statystyk, logów i retencji danych.

- **Interfejs użytkownika (`GUI`)** – zapewnia obsługę w języku polskim zgodnie ze standardem dostępności `WCAG 2.1 AA`. Umożliwia uwierzytelnianie z użyciem `2FA`, przesyłanie plików (`MP4`, `MOV`, `MP3`) oraz strumieni `RTSP` wraz z wyborem konfiguracji (`FACE`, `TXT`, `VOICE`) i zdjęć referencyjnych reportera, przegląd i akceptację materiałów przez **Redaktora**, pobieranie zaakceptowanych plików przez **Pracownika**, odzyskiwanie oryginałów przez **Redaktora** lub **Administratora**, zarządzanie kontami/rolami, odczyt tabeli dziennika audytowego w bazie danych oraz konfigurację retencji ($5\text{ dni}$ – $7\text{ dni}$) przez **Administratora**, a także podgląd statystyk dla pliku i globalnych.

- **API i Orkiestrator** – centralny punkt koordynacji procesów w systemie. Realizuje uwierzytelnianie (`2FA`), autoryzację opartą na rolach (**Pracownik**, **Redaktor**, **Administrator**), walidację parametrów wejściowych (formaty, kodeki `H.264`/`H.265`, rozdzielczości `720p`–`4K`, czas do $30\text{ min}$), sterowanie kolejkowaniem zadań wsadowych oraz strumieniowych (`RTSP` z buforem opóźnienia do $15\text{ s}$), egzekwowanie statusu akceptacji przed pobraniem materiału oraz obsługę zapisu i odczytu tabeli dziennika audytowego w bazie danych.

- **Potok pseudonimizacji obrazu i dźwięku** – moduł obliczeniowy realizujący automatyczną pseudonimizację zgodnie z konfiguracją wybraną przez użytkownika podczas przesyłania materiału:
    - **moduł wizyjny (`CV` / `Tracking`)** – wykrywa i śledzi w czasie twarze (`FACE`), tablice rejestracyjne oraz tekst w kadrze (`TXT`) (z zachowaniem progów skuteczności $\ge 97\%$ dla twarzy oraz $\ge 95\%$ dla tablic i tekstu), a także rozpoznaje reportera na podstawie zdjęć referencyjnych w celu wykluczenia go z maskowania twarzy;

    - **moduł audio (`ASR` / modyfikacja głosu)** – obsługuje języki polski i angielski (z `WER` $\le 10\%$), wykrywa i usuwa/maskuje wypowiadane dane osobowe oraz modyfikuje głos (`VOICE`) osób innych niż reporter;

    - **moduł metryk i statystyk** – zlicza liczbę usuniętych słów, czas/wydajność przetwarzania oraz wolumen przetworzonych danych (dla pliku oraz globalnie).

- **Sejf oryginałów, dziennik audytowy w bazie danych i logi systemowe** – odpowiada za bezpieczeństwo danych źródłowych oraz rozliczalność działań. Oryginały są szyfrowane lokalnie algorytmem `AES-256`. Odszyfrowanie i udostępnienie oryginału następuje wyłącznie dla **Redaktora** lub **Administratora** po `2FA`, przy czym każdy taki dostęp jest rejestrowany w **tabeli dziennika audytowego w bazie danych** (kto żąda dostępu, kiedy oraz z jakiego powodu), **Administrator** może odczytywać dane z tej tabeli, a wszelkie odmowy dostępu trafiają do **logów systemowych**.

- **Baza danych, magazyn obiektowy i mechanizm retencji** – przechowuje dane użytkowników i role, tabelę dziennika audytowego, konfigurację retencji ($5\text{ dni}$ – $7\text{ dni}$), statusy akceptacji, statystyki (dla pliku i globalne), zaszyfrowane oryginały (`AES-256`), zdjęcia referencyjne reportera oraz materiały po pseudonimizacji. Mechanizm retencji cyklicznie usuwa dane po upływie skonfigurowanego okresu $5\text{ dni}$ – $7\text{ dni}$.

### 8.2. Diagram komponentów (PlantUML)

```plantuml
@startuml
left to right direction
skinparam componentStyle rectangle
skinparam packageStyle rectangle

actor "Pracownik" as Worker
actor "Redaktor" as Editor
actor "Administrator" as Admin
actor "Źródło RTSP" as RtspSource

package "Warstwa prezentacji" {
  [Interfejs użytkownika GUI\n(PL, WCAG 2.1 AA, 2FA)] as UI
}

package "Warstwa aplikacji i orkiestracji" {
  [API i Orkiestrator\n(RBAC, walidacja, bufor RTSP <= 15s)] as Orchestrator
  [Moduł retencji danych\n(5-7 dni)] as Retention
}

package "Potok pseudonimizacji (AI / CV / Audio)" {
  [Analiza wizyjna i śledzenie\n(FACE, tablice, TXT,\nidentyfikacja reportera)] as Vision
  [Analiza mowy i modyfikacja głosu\n(VOICE, ASR PL/EN,\nusuwanie danych osobowych)] as Audio
  [Kolektor statystyk\n(plik i globalne)] as StatsCol
}

package "Bezpieczeństwo i rozliczalność" {
  [Sejf oryginałów\n(szyfrowanie lokalne AES-256)] as Vault
  [Logi systemowe\n(odmowy dostępu, błędy)] as SysLogs
}

database "Baza danych i magazyn obiektowy\n(konta, tabela dziennika audytowego,\nstatusy, wzorce reportera, pliki, statystyki)" as Storage

Worker --> UI
Editor --> UI
Admin --> UI
RtspSource --> Orchestrator : strumień RTSP (720p-4K)

UI <--> Orchestrator : żądania, konfiguracja,\nprzegląd, akceptacja, pobranie,\nodczyt dziennika audytowego (Admin)

Orchestrator --> Vision : klatki wideo, konfiguracja,\nzdjęcia reportera
Orchestrator --> Audio : ścieżka audio, konfiguracja,\nwzorce reportera
Vision --> Audio : kontekst identyfikacji reportera
Vision --> StatsCol : metryki obrazu i wydajności
Audio --> StatsCol : liczba usuniętych słów,\nmetryki audio

Orchestrator <--> Vault : zapis i odczyt oryginałów (AES-256)
Orchestrator <--> Storage : zapis i odczyt tabeli dziennika\naudytowego (kto, kiedy, powód),\nodczyt/zapis danych, statusów i plików
Orchestrator --> SysLogs : zapis odmów dostępu i zdarzeń

StatsCol --> Storage : statystyki pliku i globalne
Retention --> Storage : usuwanie danych po 5-7 dniach
Retention --> Vault : usuwanie oryginałów po 5-7 dniach
@enduml
```

### 8.3. Komponenty krytyczne dla bezpieczeństwa, wydajności i niezawodności

| Obszar krytyczny   | Komponenty kluczowe                                                                                                                                    | Uzasadnienie krytyczności i ryzyka                                                                                                                                                                                                                                                                                                                                                                                                     |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Bezpieczeństwo** | **Sejf oryginałów (`AES-256`)**, **API i Orkiestrator (moduł `2FA` i `RBAC`)**, **Tabela dziennika audytowego w bazie danych** oraz **Logi systemowe** | Chronią poufność oryginalnych nagrań zawierających dane osobowe przed nieuprawnionym odtworzeniem tożsamości. Błąd w weryfikacji ról (`RBAC`), pominięcie `2FA` lub kompromitacja kluczy `AES-256` mogłaby doprowadzić do wycieku danych wrażliwych, a brak rzetelnego zapisu w tabeli dziennika audytowego (kto, kiedy, powód), ograniczenia jego odczytu do **Administratora** lub logów odmów dostępu uniemożliwiłby rozliczalność. |
| **Wydajność**      | **Potok pseudonimizacji (moduł wizyjny i audio)** oraz **API i Orkiestrator (buforowanie strumienia `RTSP`)**                                          | Decydują o dotrzymaniu progu opóźnienia do $15\text{ s}$ dla transmisji na żywo (`RTSP` `720p`–`4K`, `H.264`/`H.265`), sprawnym przetwarzaniu plików do $30\text{ min}$ oraz utrzymaniu wymaganych progów jakości (`FACE DETECT` $\ge 97\%$, tablice i `TXT` $\ge 95\%$, `WER` $\le 10\%$). Przeciążenie obliczeniowe spowoduje wzrost opóźnień lub spadek przepustowości.                                                             |
| **Niezawodność**   | **API i Orkiestrator**, **Baza danych i magazyn obiektowy** oraz **Moduł retencji danych ($5\text{ dni}$ – $7\text{ dni}$)**                           | Zapewniają ciągłość przetwarzania, spójność statusów akceptacji (blokada pobierania niezaakceptowanych materiałów przez **Pracownika**), poprawny zapis i odczyt tabeli dziennika audytowego oraz terminowe usuwanie danych zgodnie z polityką retencji ($5\text{ dni}$ – $7\text{ dni}$).                                                                                                                                             |

## 9. Sugerowany język i technologie implementacji

### 9.1. Tabela doboru technologii dla poszczególnych warstw

| Warstwa / obszar systemu                         | Wybrane technologie i narzędzia                                                                                                                                         | Zastosowanie w systemie **ReportersWatch**                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Języki programowania**                         | **Python**, **TypeScript**                                                                                                                                              | **Python** w warstwie backendu oraz przetwarzania multimediów/AI/CV; **TypeScript** w warstwie frontendowej.                                                                                                                                                                                                                                                                                                                                                                       |
| **Frontend (`GUI`)**                             | **React** + **TypeScript** + **Vite** + **Tailwind CSS** (z zachowaniem `WCAG 2.1 AA`, interfejs w języku polskim)                                                      | Środowisko **Vite** do szybkiego uruchamiania i budowania aplikacji **React** z **TypeScript**, stylizacja interfejsu w **Tailwind CSS**; widoki logowania i obsługi `2FA`, przesyłania plików i strumieni `RTSP`, wyboru konfiguracji (`FACE`, `TXT`, `VOICE`) oraz próbki głosu i zdjęć reportera, podglądu i akceptacji materiałów, odzyskiwania oryginałów, zarządzania użytkownikami/retencją, odczytu dziennika audytowego oraz podglądu statystyk (dla pliku i globalnych). |
| **Backend i API**                                | **FastAPI** + **SQLAlchemy** (`Python`)                                                                                                                                 | Obsługa żądań API, autoryzacja i kontrola ról, orkiestracja przetwarzania plików oraz strumieni `RTSP` (z buforem opóźnienia do $15\text{ s}$), egzekwowanie retencji ($5\text{ dni}$ – $7\text{ dni}$), mapowanie encji i obsługa tabel w bazie danych **SQLite** (w tym dziennika audytowego oraz kluczy przypisanych do zaszyfrowanych oryginałów).                                                                                                                             |
| **Przetwarzanie wideo, CV i śledzenie obiektów** | **OpenCV**, **FFmpeg**, **YOLO**, **PaddleOCR**                                                                                                                         | **OpenCV** i **FFmpeg** do dekodowania/kodowania (`MP4`, `MOV`, `MP3`, `H.264`/`H.265`, `720p`–`4K`, strumień `RTSP`), nakładania masek/rozmyć oraz ciągłego śledzenia obiektów w kadrze; **YOLO** do detekcji obiektów (w tym tablic rejestracyjnych i twarzy); **PaddleOCR** do wykrywania i odczytu tekstu na ekranie (`TXT`).                                                                                                                                                  |
| **Przetwarzanie audio / ASR / głos**             | Moduły `ASR` i przetwarzania mowy w ekosystemie **Python** (obsługa `PL` i `EN`, `WER` $\le 10\%$, modyfikacja głosu `VOICE` i identyfikacja po próbce głosu reportera) | Rozpoznawanie mowy w językach polskim i angielskim, wykrywanie/usuwanie danych osobowych w mowie, zliczanie usuniętych słów do statystyk oraz modyfikacja głosu (`VOICE`) z wyłączeniem reportera na podstawie próbki głosu.                                                                                                                                                                                                                                                       |
| **Bezpieczeństwo i szyfrowanie**                 | **2FAS Auth** (`2FA`), szyfrowanie symetryczne **AES-256** (klucze powiązane z zaszyfrowanym plikiem w bazie danych **SQLite**)                                         | Uwierzytelnianie dwuskładnikowe (`2FAS Auth`), tworzenie zaszyfrowanej kopii oryginalnego materiału (`AES-256`), przechowywanie klucza przypisanego do każdego zaszyfrowanego pliku w bazie danych **SQLite** oraz kontrola dostępu do oryginałów i rejestracja zdarzeń.                                                                                                                                                                                                           |
| **Baza danych i magazyn plików**                 | **SQLite** (obsługiwane przez **SQLAlchemy**) + **Magazyn plików/wideo**                                                                                                | Przechowywanie w bazie **SQLite** kont i ról użytkowników, kluczy przypisanych do zaszyfrowanych oryginałów, statusów akceptacji, konfiguracji retencji ($5\text{ dni}$ – $7\text{ dni}$), statystyk oraz tabeli dziennika audytowego; przechowywanie zaszyfrowanych oryginałów i materiałów przetworzonych w magazynie wideo/plików.                                                                                                                                              |

### 9.2. Uzasadnienie wyboru technologii w kontekście wymagań i czasu realizacji projektu

- **Połączenie Python i TypeScript oraz React + Vite + Tailwind CSS** – pozwala wykorzystać bogaty ekosystem **Pythona** dla algorytmów komputerowego widzenia (`OpenCV`, `YOLO`, `PaddleOCR`), przetwarzania strumieni (`FFmpeg`) i mowy, przy jednoczesnym zapewnieniu silnego typowania i czytelnej architektury **TypeScript** + **React** w środowisku **Vite** (szybki start serwera deweloperskiego i sprawna budowa paczki produkcyjnej). Wykorzystanie **Tailwind CSS** ułatwia spójne ostylowanie widoków **GUI** w języku polskim oraz kontrolę kontrastu i dostępności zgodnie z `WCAG 2.1 AA` bez konieczności pisania rozbudowanych arkuszy stylów od podstaw.

- **FastAPI, SQLAlchemy oraz SQLite** – **FastAPI** zapewnia szybkie tworzenie asynchronicznych endpointów REST/strumieniowych oraz automatyczną walidację danych wejściowych, natomiast połączenie **SQLAlchemy** z lekką, osadzoną bazą danych **SQLite** ułatwia szybkie uruchomienie, testowanie i utrzymanie struktur danych (w tym użytkowników, statystyk, tabeli dziennika audytowego oraz kluczy przypisanych do zaszyfrowanych oryginałów) bez narzutu administracyjnego zewnętrznego serwera bazodanowego.

- **OpenCV, FFmpeg, YOLO i PaddleOCR** – zestaw sprawdzonych narzędzi otwartych/popularnych w **Pythonie**, pozwalający zrealizować przetwarzanie plików (`MP4`, `MOV`, `MP3`) i strumieni `RTSP` (`720p`–`4K`, `H.264`/`H.265`, opóźnienie do $15\text{ s}$), ciągłe śledzenie obiektów w kadrze oraz detekcję twarzy, tablic rejestracyjnych i tekstu na ekranie bez pisania modułów wizyjnych od podstaw.

- **2FAS Auth oraz szyfrowanie z kluczem w bazie danych** – integracja **2FAS Auth** umożliwia sprawne wdrożenie wymaganego uwierzytelniania `2FA`, a szyfrowanie każdego oryginalnego pliku z kluczem zapisanym w bazie danych **SQLite** pozwala zrealizować odwracalną pseudonimizację i kontrolowany dostęp do oryginałów w ramach harmonogramu projektu.
