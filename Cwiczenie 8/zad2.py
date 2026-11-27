import glob
import os

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

KATALOG = "pliki-dla-studentow"
LOGIN = "BrisingrRaugr"
# Klucz prywatny trzymany lokalnie, wykluczony z repozytorium w .gitignore.
MOJ_PRYWATNY = "moj_klucz_prywatny.pem"
MOJ_PUBLICZNY = "moj_klucz_publiczny.pem"

PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32)


def czytaj(sciezka):
    with open(sciezka, "rb") as f:
        return f.read()


def zapisz(sciezka, dane):
    with open(sciezka, "wb") as f:
        f.write(dane)


def weryfikuj(klucz_publiczny, dane, podpis):
    try:
        klucz_publiczny.verify(podpis, dane, PSS, hashes.SHA256())
        return True
    except InvalidSignature:
        return False


def status(ok):
    return "OK" if ok else "BŁĄD"


def wczytaj_lub_utworz_klucz():
    if os.path.exists(MOJ_PRYWATNY):
        return serialization.load_pem_private_key(czytaj(MOJ_PRYWATNY), password=None)
    klucz = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    zapisz(MOJ_PRYWATNY, klucz.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    return klucz


if __name__ == "__main__":
    print("== Weryfikacja dokumentow ==")
    klucz_podpisu = serialization.load_pem_public_key(
        czytaj(os.path.join(KATALOG, "klucz_podpisu.pem")))
    for plik in sorted(glob.glob(os.path.join(KATALOG, "dokumenty", "*.txt"))):
        nazwa = os.path.basename(plik)
        try:
            ok = weryfikuj(klucz_podpisu, czytaj(plik), czytaj(plik + ".sig"))
            print(f"{nazwa}: {status(ok)}")
        except Exception as blad:  # np. brak pliku .sig - nie przerywamy
            print(f"{nazwa}: BŁĄD ({blad})")

    print("\n== Wlasny podpis ==")
    klucz = wczytaj_lub_utworz_klucz()
    publiczny = klucz.public_key()
    zapisz(MOJ_PUBLICZNY, publiczny.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ))
    print(f"Klucz RSA {publiczny.key_size} bitow")

    tresc = f"Laboratorium 8: {LOGIN}".encode("utf-8")
    zapisz("podpis.txt", tresc)
    podpis = klucz.sign(tresc, PSS, hashes.SHA256())
    zapisz("podpis.txt.sig", podpis)
    print(f"podpis.txt = {tresc!r}, podpis: {len(podpis)} B")

    # Weryfikacja na podstawie plikow z dysku i opublikowanego klucza publicznego.
    pub_z_pliku = serialization.load_pem_public_key(czytaj(MOJ_PUBLICZNY))
    dane = czytaj("podpis.txt")
    sig = czytaj("podpis.txt.sig")
    print("Weryfikacja przed zmiana:", status(weryfikuj(pub_z_pliku, dane, sig)))

    kopia = bytearray(dane)
    kopia[0] ^= 0x01  # zmiana jednego bajtu: 'L' -> 'M'
    zapisz("podpis_kopia.txt", bytes(kopia))
    print(f"Kopia: {bytes(kopia)!r}")
    print("Weryfikacja po zmianie: ",
          status(weryfikuj(pub_z_pliku, czytaj("podpis_kopia.txt"), sig)))
