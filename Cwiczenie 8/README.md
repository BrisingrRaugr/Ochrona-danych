# Cwiczenie 8: RSA i podpis cyfrowy

## Wymagania

- Python 3.13
- biblioteka `cryptography` (testowane na 50.0.2): `pip install cryptography`

Zadanie 1 nie korzysta z żadnej biblioteki zewnętrznej. Potęgowanie i faktoryzacja są napisane samodzielnie, a `pow(e, -1, phi)` służy tylko do odwrotności modulo.

## Uruchomienie

Skrypty trzeba uruchamiać z katalogu `Cwiczenie 8`. Pliki wejściowe są w `pliki-dla-studentow/`.

```
cd "Cwiczenie 8"
python zad1.py     # RSA na małych liczbach: faktoryzacja n, klucz d, odszyfrowanie
python zad2.py     # RSA-PSS: weryfikacja 4 dokumentów, własny podpis, test zmiany bajtu
python zad3.py     # RSA-OAEP + AES-256-GCM: odszyfrowanie paczka.bin, testy odrzucania, odpowiedz.bin
```

W konsoli Windows/Git Bash polskie znaki mogą się wyświetlać źle. Wtedy przed uruchomieniem ustaw `PYTHONIOENCODING=utf-8`.

## Pliki wynikowe

- `podpis.txt`, `podpis.txt.sig` (surowe 384 B, RSA-PSS/SHA-256/MGF1-SHA256/sól 32 B), `moj_klucz_publiczny.pem` (RSA 3072, SubjectPublicKeyInfo)
- `odpowiedz.bin`: format `L (2 B, big-endian) | RSA-OAEP(klucz AES-256) (L B) | nonce (12 B) | AES-256-GCM kryptogram + tag 16 B`, zaszyfrowany kluczem z `klucz_prowadzacego.pem`

`zad2.py` przy pierwszym uruchomieniu generuje parę kluczy, a przy kolejnych używa tego samego klucza z `moj_klucz_prywatny.pem`.
Klucze prywatne (własny i `pliki-dla-studentow/klucz_prywatny.pem`) są wykluczone w `.gitignore` i nie trafiają do repozytorium.
