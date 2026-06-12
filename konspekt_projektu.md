# Symulacja przepustowości i opóźnień w rozproszonych systemach kolejkowych

**Autorzy:** Jakub Łaski, Tomasz Maleta

## Cel projektu

Celem projektu jest stworzenie symulacji modelującej przepływ i asynchroniczne przetwarzanie zadań w architekturze klient-serwer z centralnym brokerem wiadomości. Symulacja pozwoli badać wpływ różnych czynników na opóźnienia i straty pakietów w systemie rozproszonym. Użytkownik będzie mógł modyfikować parametry w czasie rzeczywistym, obserwując powstawanie zatorów (bottleneck) i zmiany w ogólnej przepustowości systemu.

## Model symulacji

Zaimplementowany algorytm zdarzeniowy (event-driven) pozwala na interaktywne sterowanie następującymi parametrami:

* **Częstotliwość żądań (Message Rate):** liczba wiadomości generowanych w jednostce czasu. Wysokie wartości symulują piki ruchu drastycznie obciążające kolejkę brokera.
* **Czas przetwarzania (Processing Time):** czas, na jaki serwer zostaje zablokowany podczas obsługi żądania. Dłuższy czas obniża zdolność systemu do odbierania nowych wiadomości.
* **Pojemność kolejki (Max Queue Size):** rozmiar centralnego bufora. Jego przekroczenie skutkuje bezpowrotnym zrzucaniem nowo nadchodzących pakietów (Packet Drop).
* **Liczba serwerów (Workers):** dostępne węzły obliczeniowe. Zwiększanie tej wartości w locie pozwala symulować skalowanie poziome (scale-out) i odciążanie bufora.

## Model matematyczny symulacji

Algorytm działania środowiska opiera się na matematycznym modelu **M/M/c** z teorii kolejek. Symulacja przeliczana jest w dyskretnych krokach czasowych z przyrostem dt:

1. **Generowanie żądań:** Prawdopodobieństwo wygenerowania nowej wiadomości przez pojedynczego klienta wynosi P = λ · dt, gdzie parametr λ odpowiada za globalną częstotliwość (Message Rate).
2. **Buforowanie (FIFO):** Przesłane pakiety trafiają w kolejności zgłoszeń do brokera. Jeśli L < Q_max — kolejkowanie; jeśli L ≥ Q_max — odrzucenie pakietu.
3. **Przetwarzanie (Serwer):** Dostępny serwer pobiera pakiet i przechodzi w stan zajętości na czas T_p. T_left = T_left − dt. Po zakończeniu — odpowiedź do klienta.
4. **Agregacja metryk:** Delay = T_response − T_creation; średnia latencja oraz przepustowość (zadania/s).
