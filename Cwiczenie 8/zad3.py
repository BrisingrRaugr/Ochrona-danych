import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KATALOG = "pliki-dla-studentow"
HASLO = b"Lab8-cwiczenie"
LOGIN = "BrisingrRaugr"

OAEP = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(), label=None)

NONCE = 12
TAG = 16


class BladFormatu(Exception):
    pass


def czytaj(sciezka):
    with open(sciezka, "rb") as f:
        return f.read()


def zapisz(sciezka, dane):
    with open(sciezka, "wb") as f:
        f.write(dane)


def rozbierz(dane, k):
    """Sprawdza format i zwraca (L, zaszyfrowany_klucz, nonce, kryptogram_z_tagiem)."""
    if len(dane) < 2:
        raise BladFormatu("plik krotszy niz 2 B naglowka")
    L = int.from_bytes(dane[:2], "big")
    if L != k:
        raise BladFormatu(f"L = {L}, a modul RSA ma {k} B")
    if len(dane) < 2 + L + NONCE + TAG:
        raise BladFormatu(f"plik ma {len(dane)} B, wymagane co najmniej {2 + L + NONCE + TAG} B")
    klucz_enc = dane[2:2 + L]
    nonce = dane[2 + L:2 + L + NONCE]
    kryptogram = dane[2 + L + NONCE:]
    return L, klucz_enc, nonce, kryptogram


def odszyfruj(dane, klucz_prywatny):
    k = (klucz_prywatny.key_size + 7) // 8
    L, klucz_enc, nonce, kryptogram = rozbierz(dane, k)
    klucz_aes = klucz_prywatny.decrypt(klucz_enc, OAEP)
    if len(klucz_aes) != 32:
        raise BladFormatu(f"klucz AES ma {len(klucz_aes)} B zamiast 32")
    # AESGCM.decrypt najpierw sprawdza tag; przy blednym rzuca InvalidTag
    # i nie zwraca zadnego fragmentu tekstu jawnego.
    jawny = AESGCM(klucz_aes).decrypt(nonce, kryptogram, None)
    return L, jawny


def zaszyfruj(tekst, klucz_publiczny):
    klucz_aes = AESGCM.generate_key(bit_length=256)  # os.urandom pod spodem
    nonce = os.urandom(NONCE)
    klucz_enc = klucz_publiczny.encrypt(klucz_aes, OAEP)
    kryptogram = AESGCM(klucz_aes).encrypt(nonce, tekst, None)  # tag na koncu
    return len(klucz_enc).to_bytes(2, "big") + klucz_enc + nonce + kryptogram


def proba(opis, dane, klucz_prywatny):
    try:
        L, jawny = odszyfruj(dane, klucz_prywatny)
        print(f"{opis}: OK (L = {L})")
        return jawny
    except InvalidTag:
        print(f"{opis}: ODRZUCONO - bledny tag GCM")
    except BladFormatu as blad:
        print(f"{opis}: ODRZUCONO - bledny format: {blad}")
    except ValueError as blad:
        print(f"{opis}: ODRZUCONO - blad RSA-OAEP: {blad}")
    return None


if __name__ == "__main__":
    prywatny = serialization.load_pem_private_key(
        czytaj(os.path.join(KATALOG, "klucz_prywatny.pem")), password=HASLO)
    paczka = czytaj(os.path.join(KATALOG, "paczka.bin"))

    print("== Odszyfrowanie paczka.bin ==")
    print(f"Rozmiar: {len(paczka)} B, L = {int.from_bytes(paczka[:2], 'big')}")
    jawny = proba("paczka.bin", paczka, prywatny)
    if jawny is None:
        raise SystemExit(1)
    tekst = jawny.decode("utf-8")
    print("-" * 40)
    print(tekst)
    print("-" * 40)
    # Slowo kontrolne jest w wierszu "Słowo kontrolne do odpowiedzi: XXX".
    slowo = next(w.split(":", 1)[1].strip() for w in tekst.splitlines()
                 if w.lower().startswith("słowo kontrolne"))

    print("\n== Testy odrzucania ==")
    L = int.from_bytes(paczka[:2], "big")
    zmieniona = bytearray(paczka)
    zmieniona[2 + L + NONCE] ^= 0x01  # pierwszy bajt kryptogramu
    zapisz("paczka_zmieniona.bin", bytes(zmieniona))
    proba("paczka_zmieniona.bin (1 bajt kryptogramu)", bytes(zmieniona), prywatny)
    zmieniony_tag = bytearray(paczka)
    zmieniony_tag[-1] ^= 0x80
    proba("paczka z ostatnim bajtem tagu zmienionym", bytes(zmieniony_tag), prywatny)
    proba("paczka ucieta do 100 B", paczka[:100], prywatny)
    proba("paczka ucieta do 1 B", paczka[:1], prywatny)

    print("\n== Tworzenie odpowiedz.bin ==")
    prowadzacy = serialization.load_pem_public_key(
        czytaj(os.path.join(KATALOG, "klucz_prowadzacego.pem")))
    odpowiedz = zaszyfruj(f"{slowo}\n{LOGIN}".encode("utf-8"), prowadzacy)
    zapisz("odpowiedz.bin", odpowiedz)
    print(f"odpowiedz.bin: {len(odpowiedz)} B, L = {int.from_bytes(odpowiedz[:2], 'big')}, "
          f"modul prowadzacego = {prowadzacy.key_size} bitow")
