import qrcode

BASE_URL = "http://10.50.204.14:5000"

for table in range(1, 6):
    link = f"{BASE_URL}/?table={table}"
    img = qrcode.make(link)
    img.save(f"qr_codes/table_{table}.png")
    print(f"Table {table} QR done")