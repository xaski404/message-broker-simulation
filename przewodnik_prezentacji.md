# Przewodnik prezentacji — Message Broker Analytics

**Autorzy projektu:** Jakub Łaski, Tomasz Maleta  
**Czas prezentacji:** ok. 5–7 minut (para)

---

## Podział ról

| Kto | Czas | Zadanie |
|-----|------|---------|
| **Osoba A** | ~2–3 min | Cel, architektura, model M/M/c, wzory z konspektu |
| **Osoba B** | ~3–4 min | Demo na żywo + komentarz metryk |

Przed wejściem ustalcie jedno zdanie każdy na start — unikniecie mówienia naraz.

---

## Osoba A — co powiedzieć (po konspekcie)

### 1. Wstęp (30 s)

> „Projekt to symulacja przepustowości i opóźnień w rozproszonym systemie kolejkowym z brokerem wiadomości. Autorzy: Jakub Łaski i Tomasz Maleta.”

### 2. Problem (30 s)

> „Badamy, co się dzieje, gdy wiele klientów wysyła żądania do serwerów przez centralnego brokera — kiedy rosną opóźnienia, kiedy pojawiają się straty pakietów i gdzie powstaje wąskie gardło.”

### 3. Architektura (45 s)

> „Mamy klientów po lewej, brokera w środku i serwery po prawej. Wiadomość idzie: klient → broker → serwer → odpowiedź z powrotem do klienta. Zielone kropki to żądania, fioletowe — odpowiedzi.”

### 4. Model M/M/c (1 min)

> „Korzystamy z modelu M/M/c z teorii kolejek:
> - **M** — nadejścia jak proces Poissona (parametr λ),
> - **M** — czas obsługi wykładniczy,
> - **c** — liczba równoległych serwerów (Workers).
>
> W każdym kroku czasu dt prawdopodobieństwo nowego żądania od klienta to **P = λ · dt**. Kolejka brokera jest FIFO — gdy **L ≥ Q_max**, pakiet jest odrzucany. Opóźnienie liczymy jako **Delay = T_response − T_creation**.”

### 5. Parametry (30 s)

> „Użytkownik zmienia w locie: Message Rate, Processing Time, Max Queue Size i liczbę Workers — czyli skalowanie poziome.”

### Przekazanie

> „Teraz [imię kolegi] pokaże symulację.”

---

## Osoba B — scenariusz demo (krok po kroku)

**Przed startem:** backend + frontend włączone, status **Connected**, suwaki na domyślnych wartościach.

### Scenariusz 1 — przeciążenie ruchu (~1 min)

1. Zostaw Workers = 2, Queue = 30.
2. Podnieś **Message Rate** do ~4–5 /s.
3. Powiedz:

> „Przy dużym λ kolejka brokera rośnie — widać to w napisie Queue. Rosną Dropped i Latency, Throughput przestaje nadążać.”

### Scenariusz 2 — wolne serwery (~1 min)

1. Cofnij Message Rate do ~1.2.
2. Podnieś **Processing Time** do ~2.5–3 s.
3. Powiedz:

> „Dłuższy czas przetwarzania blokuje serwery — widać BUSY i pasek postępu. System wolniej opróżnia kolejkę.”

### Scenariusz 3 — scale-out (~1 min) — NAJWAŻNIEJSZY

1. Zostaw wysoki Processing Time albo znów podnieś Message Rate.
2. Zwiększ **Workers** z 2 do 5–6.
3. Powiedz:

> „Dodanie serwerów to skalowanie poziome — więcej równoległego przetwarzania, kolejka maleje, Throughput rośnie, mniej strat.”

### Scenariusz 4 — mały bufor (~45 s)

1. Ustaw **Max Queue Size** na 5–10 przy wyższym Message Rate.
2. Powiedz:

> „Mniejszy bufor szybciej powoduje Packet Drop — system jest mniej odporny na piki ruchu.”

### Zakończenie (20 s)

> „Podsumowując: λ obciąża broker, Processing Time obciąża serwery, Workers pozwalają skalować, a Q_max ogranicza bufor. Wszystko widać na żywo w metrykach.”

---

## Metryki — jednym zdaniem

| Metryka | Co powiedzieć |
|---------|----------------|
| **Generated** | ile żądań wyszło od klientów |
| **Delivered** | ile odpowiedzi wróciło do klientów |
| **Dropped** | ile pakietów odrzucił broker (przepełnienie kolejki) |
| **Latency** | średni czas całego cyklu |
| **Throughput** | ile zadań na sekundę system aktualnie przerabia |

---

## Pytania prowadzącego — gotowe odpowiedzi

**„Co to jest broker?”**  
Pośrednik — zbiera żądania od klientów i rozdziela je na serwery.

**„Dlaczego M/M/c?”**  
Bo mamy losowe nadejścia (Poisson), wykładniczy czas obsługi i wiele równoległych serwerów przy jednej kolejce.

**„Kiedy pakiet jest tracony?”**  
Gdy kolejka brokera ma już Q_max elementów i przychodzi kolejny pakiet.

**„Po co Workers?”**  
Żeby symulować scale-out — więcej maszyn = więcej równoległego przetwarzania.

**„Skąd λ?”**  
Z suwaka Message Rate — to intensywność generowania żądań w modelu.

**„Co to bottleneck?”**  
Najwolniejszy element — tu albo broker (kolejka), albo serwery (BUSY).

---

## Uruchomienie przed zajęciami

**Terminal 1 — backend:**
```powershell
cd c:\Users\askik\Desktop\symulacje\backend
python -m api.server
```

**Terminal 2 — frontend:**
```powershell
cd c:\Users\askik\Desktop\symulacje\frontend
npm run dev
```

Otwórz: **http://localhost:3000** (nie adres sieciowy, chyba że musisz pokazać z innego urządzenia).

---

## Checklist 5 min przed zajęciami

- [ ] Backend działa (`Application startup complete` w terminalu)
- [ ] Frontend działa (`npm run dev`)
- [ ] Strona: `http://localhost:3000`, status **Connected**
- [ ] Widać ruch pakietów na canvasie
- [ ] Ustalone: kto teoria, kto demo
- [ ] Przećwiczony scenariusz 3 (Workers 2 → 6)

---

## Gdy coś padnie na żywo

1. Odśwież stronę (F5).
2. Sprawdź, czy backend w terminalu nadal działa.
3. Jeśli nie — szybko: `cd backend` → `python -m api.server`.
4. Możecie powiedzieć: *„To pokazuje zależność od działającego backendu — w architekturze klient–serwer bez serwera symulacja nie działa.”*

---

## Wzory z konspektu (do ewentualnego pokazania na tablicy)

- Prawdopodobieństwo żądania: **P = λ · dt**
- Warunek odrzucenia: **L ≥ Q_max**
- Czas obsługi: **T_left = T_left − dt**
- Opóźnienie: **Delay = T_response − T_creation**
