# N4DSC08 - Home Assistant (RTU over TCP)

## Instalacja
1. Rozpakuj ZIP. Skopiuj folder `custom_components/n4dsc08` do katalogu `/config/custom_components/n4dsc08` w Home Assistant.
2. Uruchom ponownie Home Assistant.
3. Ustawienia > Urzadzenia i uslugi > Dodaj integracje > N4DSC08 RTU over TCP.
4. Podaj IP i port konwertera oraz adres slave (domyslnie 1).
5. Zmien interwal odczytu w Opcjach. Nazwy temperatur mozesz zmieniac w interfejsie encji HA.

## HACS
To paczka custom integration w strukturze zgodnej z HACS. Aby instalowac przez HACS, umiesc zawartosc ZIP w repozytorium GitHub, dodaj repozytorium w HACS jako Custom repository (typ Integration) i zainstaluj. ZIP sam w sobie nie jest repozytorium HACS.

## Funkcje
- 8 temperatur DS18B20, FC03, rejestry 160-167; skala 0.1 C; signed int16; 0x8000 = niedostepny.
- 8 korekcji temperatury: FC03/FC06, rejestry 192-199, jednostka 0.1 C.
- Tryb sond: rejestr 243, 0/1.
- Prog wykrywania anomalii: rejestr 244 (0-255).
- Interwal odczytu 5-3600 sekund.

## Wazne
- Konwerter musi dzialac w trybie transparentnego TCP/serial, nie jako bramka Modbus TCP z naglowkiem MBAP.
- Parametry RS485 ustaw w konwerterze: domyslnie 9600, 8N1.
- Wylacz automatyczne raportowanie N4DSC08 (rejestr 245 = 0); spontaniczne ramki moga kolidowac z odczytami.
- Nie uruchamiaj rownolegle innego mastera na tym samym polaczeniu TCP/RS485.
- Zmiany korekcji i ustawien sond zapisywane sa do urzadzenia.
- Wersja 1.0.0 jest implementacja do testow, nie byla zweryfikowana z fizycznym N4DSC08.
- Zaleznosc: pymodbus 3.11.4; dla innych wersji API moze sie roznic.
