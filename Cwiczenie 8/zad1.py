import time

PLIK = "pliki-dla-studentow/male_rsa.txt"


def potega_mod(podstawa, wykladnik, n):
    """Szybkie potegowanie modularne metoda kwadratow i mnozen."""
    wynik = 1 % n
    podstawa %= n
    while wykladnik > 0:
        if wykladnik & 1:
            wynik = wynik * podstawa % n
        podstawa = podstawa * podstawa % n
        wykladnik >>= 1
    return wynik


def faktoryzuj(n):
    """Dzielenie probne: 2, potem nieparzyste dzielniki do pierwiastka z n."""
    if n % 2 == 0:
        return 2, n // 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return d, n // d
        d += 2
    raise ValueError("n jest liczba pierwsza")


def wczytaj(sciezka):
    with open(sciezka, "rb") as f:
        tekst = f.read().decode("utf-8")
    wartosci = {}
    for wiersz in tekst.splitlines():
        if "=" in wiersz:
            klucz, wartosc = wiersz.split("=", 1)
            wartosci[klucz.strip()] = wartosc.strip()
    n = int(wartosci["n"])
    e = int(wartosci["e"])
    c = [int(x) for x in wartosci["c"].split(",")]
    return n, e, c


if __name__ == "__main__":
    print("== Testy potegowania ==")
    assert potega_mod(4, 13, 497) == 445
    for a, n in [(5, 7), (0, 2), (123, 1000), (2, 3)]:
        assert potega_mod(a, 0, n) == 1
    for a, b, n in [(7, 560, 561), (12345, 6789, 99991), (2, 100, 1000003)]:
        assert potega_mod(a, b, n) == pow(a, b, n)
    print("4^13 mod 497 =", potega_mod(4, 13, 497))
    print("a^0 mod n = 1: OK, porownanie z pow(): OK")

    n, e, c = wczytaj(PLIK)
    print(f"\nn = {n} ({n.bit_length()} bitow), e = {e}, blokow: {len(c)}")

    print("\n== Faktoryzacja ==")
    start = time.perf_counter()
    p, q = faktoryzuj(n)
    czas = time.perf_counter() - start
    assert p * q == n
    print(f"p = {p}\nq = {q}\np*q == n: {p * q == n}")
    print(f"Czas faktoryzacji: {czas:.3f} s")

    print("\n== Klucz prywatny ==")
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    print(f"phi(n) = {phi}\nd = {d}")
    print(f"(e*d) mod phi = {(e * d) % phi}")

    print("\n== Odszyfrowanie ==")
    bajty = b"".join(potega_mod(blok, d, n).to_bytes(4, "big") for blok in c)
    print(bajty.decode("utf-8"))
