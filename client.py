import zmq
import json

# ZeroMQ ayarları
context = zmq.Context()
socket = context.socket(zmq.REQ)  # REQ = Request (İstek)
socket.connect("tcp://localhost:5555")

print("Sunucuya bağlanıldı!")

def istek_gonder(komut, veri):
    """Sunucuya istek gönder ve yanıt al"""
    # İsteği hazırla
    istek = {"komut": komut}
    istek.update(veri)  # Ek verileri ekle
    
    # JSON'a çevir ve gönder
    istek_json = json.dumps(istek, ensure_ascii=False)
    socket.send_string(istek_json)
    
    # Yanıt bekle
    yanit_json = socket.recv_string() #string mesaj al
    yanit = json.loads(yanit_json)
    
    return yanit

# Menü
while True:
    print("\n" + "="*40)
    print("KÜTÜPHANE SİSTEMİ")
    print("="*40)
    print("1. Kitap Ara")
    print("2. Kitap Ekle")
    print("3. Kitap Ödünç Al")
    print("4. Tüm Kitapları Listele")
    print("5. Çıkış")
    print("="*40)
    
    secim = input("Seçim yapın (1-5): ")
    
    # 1. ARAMA
    if secim == "1":
        arama = input("Ne aramak istiyorsunuz? ")
        
        yanit = istek_gonder("arama", {"arama_terimi": arama})
        
        if yanit["basarili"]:
            print(f"\n✓ {yanit['mesaj']}")
            for kitap in yanit["sonuc"]:
                print(f"  - ID: {kitap['id']} | {kitap['baslik']} - {kitap['yazar']} [{kitap['durum']}]")
        else:
            print(f"\n✗ {yanit['mesaj']}")
    
    # 2. EKLEME
    elif secim == "2":
        baslik = input("Kitap başlığı: ")
        yazar = input("Yazar adı: ")
        
        yanit = istek_gonder("ekleme", {"baslik": baslik, "yazar": yazar})
        
        if yanit["basarili"]:
            print(f"\n✓ {yanit['mesaj']}")
            k = yanit["kitap"]
            print(f"  Eklenen: {k['baslik']} - {k['yazar']} (ID: {k['id']})")
        else:
            print(f"\n✗ {yanit['mesaj']}")
    
    # 3. ÖDÜNÇ ALMA
    elif secim == "3":
        kitap_id = int(input("Kitap ID'si: "))
        
        yanit = istek_gonder("odunc", {"kitap_id": kitap_id})
        
        if yanit["basarili"]:
            print(f"\n✓ {yanit['mesaj']}")
        else:
            print(f"\n✗ {yanit['mesaj']}")
    
    # 4. LİSTELEME
    elif secim == "4":
        yanit = istek_gonder("liste", {})
        
        if yanit["basarili"]:
            print(f"\n✓ {yanit['mesaj']}")
            print("\nTüm Kitaplar:")
            for kitap in yanit["kitaplar"]:
                print(f"  - ID: {kitap['id']} | {kitap['baslik']} - {kitap['yazar']} [{kitap['durum']}]")
        else:
            print(f"\n✗ {yanit['mesaj']}")
    
    # 5. ÇIKIŞ
    elif secim == "5":
        print("\nGüle güle!")
        break
    
    else:
        print("\n✗ Hatalı seçim!")
    
    input("\nDevam için Enter'a basın...")

# Bağlantıyı kapat
socket.close()
context.term()