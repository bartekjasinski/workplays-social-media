# WorkPlays: obowiązujący styl grafik (czytaj PRZED zrobieniem czegokolwiek)

Zatwierdzone przez Bartka 7.12.2026 („bardzo dobre memy, super są”). Ten plik jest ważniejszy niż
każdy starszy opis w promptach zadań. Jeśli prompt każe użyć `meme_v2.py` w trybie „ui”, **ignoruj to**:
Bartek wprost tego nie chce („znów zrobiłeś identyczne jak poprzednie”).

## Wzorce do skopiowania

| Typ posta | Szablon | Zatwierdzony przykład |
| --- | --- | --- |
| Mem (pon, czw, pt) | `templates/pose_memes_v9.py` (nowa funkcja na każdy mem) | `media/2026-12-07/pon-mem-v9b.png`, `czw-mem-v9.png`, `pt-mem-v9.png` |
| Oferta tygodnia | `templates/oferta_template.py --url <adres oferty>` (kod w `templates/oferta/`) | `media/2026-12-21/wzor-oferta-{klawisze,bilet}-{jasny,ciemny}_*.png` – zatwierdzone 23.12.2026 |
| Pytanie (czw 10:00) | `templates/plansza_template.py` | `media/2026-12-07/czw-pytanie.png` |

**NIE używać do memów:** `meme_v2.py` (tryb „ui”, granatowy gradient + biała karta UI + maskotka wklejona z `assets/`),
`meme_v3.py`, `meme_v4.py`, `pose_memes.py`. To stary styl, Bartek go odrzucił.

## Memy: przepis krok po kroku

1. **Temat**: tylko szukanie pracy w gamedevie/IT (wymagania, widełki, CV, portfolio, ghosting, rozmowy, junior,
   rekruterzy, formularze). Krótka, absurdalna obserwacja; bez tłumaczenia puenty.
   **Ton (uwaga Bartka 22.12.2026):** śmiejemy się z absurdów rekrutacji, nie z ludzi, którzy nie mogą znaleźć pracy.
   Unikaj żartów, po których komuś bez pracy może zrobić się przykro (np. „kiedy znajdziesz prawdziwą pracę”).
   W święta i okazjonalnie: ciepły humor z życia gamedevu (gry pod choinką, gamedevowe myślenie przy stole),
   nie ból szukania pracy.
2. **Nowa poza maskotki z ElevenLabs** dla KAŻDEGO mema (Bartek na to pozwolił i tego chce):
   - konektor `MCP_server_ElevenLabs`: `creative_create_flow` → `creative_attach_reference_file`
     (oryginał z `assets/` przez `https://raw.githubusercontent.com/bartekjasinski/workplays-social-media/main/assets/<plik>.png`)
     → `creative_generate_image`, model `gemini-3-pro-image`, `generations_count: 2`, `connect_from: [node referencji]`;
   - koszt ok. 1 830 kredytów za wariant (3 memy × 2 warianty ≈ 11 tys.);
   - wzór promptu (po angielsku):
     > Use the reference character exactly: same face, same hair, same outfit, same chibi proportions (very big head,
     > short small body), same rendering style. New pose: full body, standing, holding <REKWIZYT> facing the viewer,
     > the <powierzchnia rekwizytu> is completely plain white and empty, no text. Expression: <emocja>.
     > Mitten-like simple hands as in the reference, no detailed fingers. Plain flat light-grey background,
     > no shadow on the background, no text anywhere. Horizontal 16:9 frame, character centered with some space around.
   - pobierz wynik do `assets/generated/RRRR-MM-DD/<dzien>-<rekwizyt>-N.png`;
   - **sprawdź** zgodność z oryginałem: twarz, włosy, ubranie, proporcje chibi i styl rysunku
     (np. `czw-clipboard-1` z 7.12 odrzucony, bo miał płaski komiksowy kontur zamiast stylu 3D z oryginału).
3. **Rekwizyt niesie żart** i jest za każdym razem inny. Już użyte (nie powtarzać): telefon (11-23, 11-30), zwój wymagań,
   miecz + CV, kubek kawy, kartka, laptop, clipboard z formularzem, złota rama obrazu,
   tabliczka na kiju + czapka Mikołaja, prezent z dużą etykietą, brzydki sweter świąteczny (21.12, `pose_memes_v11.py`,
   odrzucone przez Bartka jako za ostre), pudełko z grą, konsola przenośna, tablet graficzny + choinka (22.12, `pose_memes_v12.py`),
   bilet miesięczny + plecak, dyskietka, karton z etykietą, klaps filmowy (28.12, `pose_memes_v13.py`).
   Postacie użyte w danym tygodniu też rotuj (7.12: programista_poza_mocy, programista_customizator, programista_lotrzyk;
   30.11: npc1, programista_mysliciel, npc_weronika; 21.12: npc1, npc_weronika, boss_thinking; 28.12: programista_mysliciel, programista_lotrzyk, programista_customizator, npc_weronika na ofercie).
4. **Treść na rekwizycie** (ekran, kartka, rama) dokłada skrypt: `quad_of()` znajduje białą powierzchnię,
   `put_on_surface()` nakleja treść z perspektywą (dłonie zostają na wierzchu). Generator nie pisze tekstu.
5. **Postać bez wycinania**: zostaje na swoim jasnoszarym tle i jest wtapiana miękką maską (`photo()` z `pose_memes_v7.py`).
   Kolorowe tło, pasy i wzory nakładaj **po** postaci, maską omijającą postać (`mask_layer()` w v9).
6. **Każdy z trzech memów ma INNY układ i paletę**, także inny niż w poprzednich tygodniach. Przykłady z 7.12:
   - pon: postać po lewej, wiadomość od rekrutera po prawej, naklejka „98%”, podpis NA DOLE, lila + kropki;
   - czw: podpis wyrównany do lewej, pionowy pasek 9 kroków formularza po prawej, musztarda + linie zeszytu;
   - pt: „galeria”: lampa, snop światła na postać, morska ściana w pasy, muzealna tabliczka z opisem „dzieła”.
   Wcześniej (30.11, v8): koral u góry + dymki rozmowy; niebieski blueprint; zielony z dymkami.
   21.12 (v11, święta): lodowy błękit + śnieg, karta „Lista Mikołaja” z przekreśleniem; żurawina + złote konfetti, „lupa”
   (karta z powiększeniem etykiety); piernik/karmel + krzyżyki swetra, dymek „Ciocia” u góry, strzałka.
   28.12 (v13): turkus + tory, tablica odjazdów u góry, podpis na dole; fuksja + konfetti, szeroka karta patch notes, postać na dole;
   limonka + plusy, podpis w lewej kolumnie, okno folderu z paskami postępu. Nie powtarzaj tych układów.
7. **Zaznaczenia** (uwaga Bartka 7.12): elipsa NIE zawsze. Używaj jej rzadko i tylko gdy tekst/obiekt w całości
   mieści się w niej z zapasem. Częściej: podkreślenie markerem (`marker_underline()` w v9), strzałka, ramka, przekreślenie.
   Zmieniaj formę między memami.
8. **Naklejki, kółka, pigułki**: napis musi się mieścić w kształcie z marginesem (sprawdź szerokość tekstu względem cięciwy koła).
9. Poppins, 1080x1350, `workplays.it` w rogu (na jasnym tle ciemny kolor albo pigułka).
10. **Kontrola**: obejrzyj każdy mem w całości ORAZ w zbliżeniu (crop) na zaznaczenia, naklejki i tekst na rekwizycie.
    Nic uciętego, nic poza kształtem, tekst czytelny, brak „tofu” (emoji nie renderują się w Poppins, nie wstawiaj ich do grafik).

## OBOWIĄZUJE od 14.12.2026: pełny gradient + postać wycięta przez ElevenLabs (Bartek 7.12: „ta grafika jest teraz petarda!”)

Bartek: tło ma być pełne i spójne, bez szarej plamy i bez widocznego „brzydkiego wycięcia”.
Wzorzec: `templates/pose_memes_v10_test.py`, zatwierdzony przykład `media/2026-12-07/test-v10-pon-mem.png`. Ten sposób zastępuje wtapianie postaci na szarym tle z v9 (`photo()`), resztę zasad v9 (różne układy, palety, zaznaczenia) stosuj dalej.
1. Po wybraniu pozy: `creative_add_flow_asset_node` (generation_id wybranej pozy) → `creative_generate_image`
   model `birefnet-v2-bg-removal`, generations_count 1 (ok. 30 kredytów) → PNG z prawdziwą przezroczystością,
   zapis jako `assets/generated/RRRR-MM-DD/<poza>_alpha.png`.
2. Tło = pełny gradient na całą grafikę (trzy kolory po przekątnej) + wzór + miękka jasna poświata za postacią.
   Postać wklejana z alfą (bez `photo()` i bez szarego prostokąta), pod stopami miękki cień.
3. Treść na rekwizyt nadal przez `quad_of(oryginał)` + `put_on_surface(alpha_png, oryginał, ...)`.
4. Kontrola krawędzi w zbliżeniu (włosy, dłonie, rekwizyt): bez szarej obwódki.

## OBOWIĄZUJE od 28.12.2026: głowa postaci 1:1 z oryginału (uwaga Bartka: „trochę nie przypominają moich postaci”)

Generator przy opisie „new pose” rysuje twarz od nowa i gubi podobieństwo. Dlatego:
1. Referencja = oryginał z `assets/`, którego MINA pasuje do żartu (np. grymas: programista_mysliciel). Miny nie zmieniamy.
2. Prompt zaczyna się od „Edit this image. Keep the character's head EXACTLY as it is, pixel-faithful… Do not redraw or restyle
   the face, do not add outlines, do not change the expression. Only change the arms and what he holds…”, rekwizyt w całości poniżej brody.
3. Po birefnet: `templates/glowa_oryginal.py` wkleja prawdziwą głowę z `assets/` na nową pozę (wynik `*g.png`, `*g_alpha.png`).
4. Kontrola: nowa grafika obok oryginału. Wzorce: `media/2026-12-28/pon-mem-v2.png`, `pt-mem-v2.png`.
5. Oferta „klawisze” może mieć postać stojącą na klawiszu: `oferta_template.py … --postac <plik_alpha.png>` (przykład `wt-oferta-v2_*`).

## Filmiki (zasady Bartka 7.12.2026)

- Lektor: głos `SMZslKbe6NxyXm4cV782`, eleven_v3, 4 take'i, obniżenie o 2 półtony jak w umiejętności
  workplays-tiktok-mascot-video. Wzorcowy, zatwierdzony take: `media/2026-12-07/filmik/lektor_take1.mp3`
  (tempo i energia „take 1” = domyślne; tagi [excited] na start, [short pause] między blokami, [warmly] przy CTA).
- Każdy odcinek ma WYRAŹNIE INNY wygląd planszy niż poprzednie: inna paleta tła i akcentu, inna metafora/struktura scen.
  Dotychczas: 28.10 / 25.11 / 2.12 – granat + zieleń, osobna scena na każdy punkt (`render_portfolio.py`, `render_zmiana.py`);
  9.12 – śliwka + bursztyn, okno wideorozmowy, transkrypt 3 dymków + stoper (`render_osobie.py`).
  Następny: np. jasne tło / terminal / karta questu RPG / tablica kanban – byle nie powtórzyć.
- Maskotka OmniHuman: crop 960:820 (dłonie pojawiają się niżej), sprawdzić kafelki dołu kadru.

## Nowe logo i identyfikacja workplays.it (Bartek 23.12.2026)

- Zawsze nowe logo ze strony: `templates/logo_wp_on_dark.png` (biały napis, na ciemne tło),
  `templates/logo_wp_on_light.png` (czarny napis, na jasne tło), źródło `templates/logo_workplays_2026.svg`.
  `templates/logo_alpha.png` = nowe logo na ciemne tło (stare zostało jako `logo_alpha_2025.png`, nie używać).
- Kolory strony: tło jasne #f4f5f2, ciemne #0e0f0e / #101110, akcent miętowy #6ef08a, tekst pomocniczy #6a7067,
  badge widełek: tło #dcf5e0, tekst #105c26.
- Fonty strony: Familjen Grotesk (`templates/fonts/FamiljenGrotesk-VF.ttf`, waga 400–700), JetBrains Mono
  (etykiety), Anton (krój plakatowy). Do nowych szablonów używaj ich zamiast Poppins.

## Oferta i pytanie

- Oferta (zatwierdzone przez Bartka 23.12.2026: „super, korzystaj z tych szablonów”): dwa szablony, każdy jasny i ciemny, na zmianę.
  `python3 templates/oferta_template.py --url https://workplays.it/offer/<slug> --data <dzień publikacji> --lead "…" --niche "…" --out media/<data>/wt-oferta.png`
  Zapisuje `_4x5` (FB, IG), `_1x1` (LinkedIn), `_9x16` (TikTok). Render trwa do 3 min (3D), daj limit czasu 10 min.
  - **Rotacja jest automatyczna** (co tydzień następna wersja, liczona z `--data`): klawisze jasne (tydzień 28.12) → bilet ciemny
    (4.01) → klawisze ciemne (11.01) → bilet jasny (18.01) → od nowa. Ręcznie: `--styl klawisze|bilet --motyw jasny|ciemny`.
  - Klawisze: pomysł z nowego logo, które jest klawiszem. Widełki na klawiszach 3D, spacja = „Aplikuj na workplays.it”.
    Bilet: karta z perforacją i zielonym kuponem z widełkami, ikony z sekcji „Warunki” na stronie.
  - Dane (stanowisko, firma, logo, miasto, tryb, umowa, wymiar, widełki, termin) pobierają się same ze strony oferty.
    Nic nie dopisuj. Oferta musi mieć widełki. `--title` tylko do skrócenia nazwy (np. bez „(Fixed-Term Contract)”).
  - `--lead` (jedno zdanie, co się robi) i `--niche` (czym jest firma, 3–5 słów) widać tylko na bilecie; podawaj zawsze,
    wyłącznie z treści oferty. Obejrzyj każdy format przed wysłaniem.
  - Odrzucone przez Bartka jako „za bardzo Claude”: jasna karta z pastelowymi tagami i pigułkami oraz granatowa karta
    z poświatą i gradientowym paskiem (`--variant a|b|c`). Bez gradientów, poświat, rzędów pigułek, etykiet mono i „Nº”.
- Pytanie: plansza bez maskotki (`plansza_template.py`), za każdym razem inne tło/akcent (7.12: bordo [58,22,38] + łosoś [255,154,120]; 14.12: butelkowa zieleń + róż; 17.12: granat + żółty; 24.12: ciemny morski [14,58,66] + brzoskwinia [255,190,140]; 31.12: czekoladowy brąz [62,40,28] + jasny turkus [130,224,214]).

## Kolory i palety

Nie wracaj ciągle do granatu z zielenią. Rotuj palety (lila, musztarda, morski, koral, blueprint, butelkowa zieleń, brzoskwinia…)
i wzory (kropki, linie zeszytu, pasy tapety, kratka, dymki). Zielony WorkPlays (112, 238, 142) jako akcent, nie jako tło.
