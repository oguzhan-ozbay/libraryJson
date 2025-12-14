import zmq
import json

# Basit bir kitap listesi (veritabanı yerine)
kitaplar = [
    {"id": 1, "baslik": "Suç ve Ceza", "yazar": "Dostoyevski", "durum": "mevcut"},
    {"id": 2, "baslik": "1984", "yazar": "George Orwell", "durum": "mevcut"}
]

# ZeroMQ ayarları
context = zmq.Context()
socket = context.socket(zmq.REP)  # REP = Reply (Yanıt)
socket.bind("tcp://*:5555") #tüm portları dinle ama 5555 portundan gelicek cevabı bekle ona göre işlem yap

print("Sunucu başlatıldı. Port: 5555")
print("İstekler bekleniyor...")

while True: #sonsuz döngü ile sürekli mesaj beklesin
    # İstemciden mesaj al
    mesaj = socket.recv_string()
    print(f"\nGelen mesaj: {mesaj}")
    
    # JSON'u Python dictionarye çevir
    istek = json.loads(mesaj) 
    komut = istek["komut"]
    
    # ARAMA komutu
    if komut == "arama":
        arama = istek["arama_terimi"].lower() #küçük harfe çevirme
        sonuc = [] #boş liste
        
        for kitap in kitaplar:
            if arama in kitap["baslik"].lower() or arama in kitap["yazar"].lower():
                sonuc.append(kitap)
        
        yanit = { #yanıt dictionarysi
            "basarili": True,
            "sonuc": sonuc,
            "mesaj": f"{len(sonuc)} kitap bulundu"
        }
    
    # EKLEME komutu
    elif komut == "ekleme":
        yeni_id = len(kitaplar) + 1
        yeni_kitap = {
            "id": yeni_id,
            "baslik": istek["baslik"],
            "yazar": istek["yazar"],
            "durum": "mevcut"
        }
        kitaplar.append(yeni_kitap)
        
        yanit = {
            "basarili": True,
            "mesaj": "Kitap eklendi",
            "kitap": yeni_kitap
        }
    
    # ÖDÜNÇ ALMA komutu
    elif komut == "odunc":
        kitap_id = istek["kitap_id"]
        bulundu = False
        
        for kitap in kitaplar:
            if kitap["id"] == kitap_id:
                bulundu = True
                if kitap["durum"] == "mevcut":
                    kitap["durum"] = "odunc"
                    yanit = {
                        "basarili": True,
                        "mesaj": "Kitap ödünç verildi"
                    }
                else:
                    yanit = {
                        "basarili": False,
                        "mesaj": "Kitap zaten ödünçte"
                    }
                break
        
        if not bulundu:
            yanit = {
                "basarili": False,
                "mesaj": "Kitap bulunamadı"
            }
    
    # LİSTELEME komutu
    elif komut == "liste":
        yanit = {
            "basarili": True,
            "kitaplar": kitaplar,
            "mesaj": f"Toplam {len(kitaplar)} kitap"
        }
    
    # Bilinmeyen komut
    else:
        yanit = {
            "basarili": False,
            "mesaj": "Bilinmeyen komut"
        }
    
    # Yanıtı JSON'a çevir ve gönder
    yanit_json = json.dumps(yanit, ensure_ascii=False) 
    print(f"Gönderilen yanıt: {yanit_json}")
    socket.send_string(yanit_json)