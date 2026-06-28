print("=== PROGRAM DEMO BAHASA PALEMBANG ===")

print("Ayo kito belajar coding!")

print("")

nama = "Budi"

umur = 20

tinggi = 175

print("Nama:")

print(nama)

print("Umur:")

print(umur)

tahunLahir = (2026 - umur)

print("Tahun lahir:")

print(tahunLahir)

tinggiMeter = (tinggi / 100)

print("Tinggi (meter):")

print(tinggiMeter)

print("")

print("=== Pengecekan Umur ===")

if (umur >= 17):
    print("Dewaso")
else:
    print("Budak")

if (umur >= 60):
    print("Tuo")
else:
    if (umur >= 17):
        print("Dewaso")
    else:
        print("Budak")

lulus = True

remedi = False

if (lulus and (remedi == False)):
    print("Selamat, lulus dengan baik")
else:
    print("Perlu belajar lagi")

print("")

print("=== Ngiter 1 sampe 5 ===")

i = 1

while (i <= 5):
    print(i)
    i = (i + 1)

print("")

print("=== Perbandingan ===")

x = 10

y = 20

if (x > y):
    print("x lebih besar dari y")
else:
    if (x < y):
        print("x lebih kecil dari y")
    else:
        print("x sama dengan y")

if (x != y):
    print("x tidak sama dengan y")

print("")

print("=== SELESAI ===")

print("Terimo kasih telah menggunakan Bahasa Palembang!")