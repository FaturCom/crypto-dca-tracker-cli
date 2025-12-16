import requests
import json
import os
import random
from datetime import datetime

DATA_FILE = "data.json"

# ---------- File I/O ----------

def load_data() -> list[dict[str, any]]:
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            else:
                return []
    except:
        return []
    
def save_data(data: list[dict[str, any]]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ---------- ID generation ----------

def generate_unique_id(data: list[dict[str, any]]) -> int:
    existing_id = {int(item["id"]) for item in data if "id" in item}
    while True:
        new_id = random.randint(100000, 999999)
        if new_id not in existing_id:
            return new_id

# ---------- CoinGecko helpers ----------

def fetch_current_price(coin_id: str, vs_currency: str) -> float:
    url = f"https://api.coingecko.com/api/v3/simple/price/?ids={coin_id}&vs_currencies={vs_currency}"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    jsond = res.json()
    if coin_id in jsond and vs_currency.lower() in jsond[coin_id]:
        price = jsond[coin_id][vs_currency.lower()]
        if price is None:
            raise ValueError("Price not found.")
        return float(price)
    raise ValueError("Price not returned by API.")

def fetch_historical_price(coin_id: str, vs_currency: str, date: str) -> float:
    try:
        d = datetime.strptime(date, "%Y-%m-%d")
        print(d)
    except:
        raise ValueError("Invalid date format. Use YYYY-MM-DD.")
    date_for_api = d.strftime("%d-%m-%Y")
    print(date_for_api)
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/history/?date={date_for_api}&localization=false"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    data = res.json()
    md = data.get("market_data")
    if not md:
        raise ValueError("No market data for this date.")
    
    prices = md.get("current_price", {})
    price = prices.get(vs_currency.lower())
    if price is None:
        raise ValueError(f"No price for {vs_currency} on that date.")
    return float(price)

def get_price(coin_id: str, vs_currency: str, date_str: str = None) -> float:
    if date_str and date_str.strip() != "":
        try:
            input_date = datetime.strptime(date_str, "%Y-%m-%d")
            
            if input_date > datetime.now():
                print("Tanggal di masa depan, menggunakan harga terkini")
                return fetch_current_price(coin_id, vs_currency)
            
            if (datetime.now() - input_date).days > 365:
                print("Data >365 hari, menggunakan harga terkini")
                return fetch_current_price(coin_id, vs_currency)
            
            return fetch_historical_price(coin_id, vs_currency, date_str)
            
        except ValueError as e:
            print(f"⚠️  {e}, menggunakan harga terkini")
            return fetch_current_price(coin_id, vs_currency)
    else:
        result = fetch_current_price(coin_id, vs_currency)
    
    return result

# ---------- validasi input ----------
def input_int(prompt: str, error_msg: str = "Tolong masukkan angka!") -> int:
    """Minta input integer sampai valid"""
    while True:
        try:
            value = int(input(prompt))
            return value
        except ValueError:
            print(f"❌ {error_msg}")

def input_float(prompt: str, error_msg: str = "Tolong masukkan angka!") -> float:
    """Minta input float sampai valid"""
    while True:
        try:
            value = float(input(prompt))
            return value
        except ValueError:
            print(f"❌ {error_msg}")

# ---------- CRUD method ----------
def add_tracker():
    """Membuat tracker baru"""
    clear_terminal()
    data = load_data()
    
    print("Jenis coin:\n1. Bitcoin (BTC)\n2. Ethereum (ETH)\n3. Solana (SOL)\n4. Dogecoin (DOGE)")
    coin_id = input_int("Pilih jenis coin (1-4): ", "Pilihan harus angka antara 1-4!")
    
    print("Jenis currency:\n1. USD\n2. JPY\n3. EUR\n4. IDR")
    currency = input_int("Pilih currency (1-4): ", "Pilihan harus angka antara 1-4!")
    
    amountInvested = input_float("Jumlah investasi: ", "Jumlah investasi harus angka!")
    date = input("Masukkan tanggal (optional): (yyyy-mm-dd): ").strip()
    
    match coin_id:
        case 1: coin_id = "bitcoin"
        case 2: coin_id = "ethereum"
        case 3: coin_id = "solana"
        case 4: coin_id = "dogecoin"
        case _:
            print("❌ Pilihan tidak ditemukan, default ke Bitcoin")
            coin_id = "bitcoin"
    
    match currency:
        case 1: currency = "usd"
        case 2: currency = "jpy"
        case 3: currency = "eur"
        case 4: currency = "idr"
        case _:
            print("❌ Pilihan tidak ditemukan, default ke USD")
            currency = "usd"
    
    priceAtBuy = get_price(coin_id, currency, date)
    id = generate_unique_id(data)
    quantityBought = amountInvested/priceAtBuy
    
    if not date or date == "":
        date = datetime.now().strftime("%Y-%m-%d")
    
    new_tacker = {
        "id": id,
        "coin": coin_id,
        "currency": currency,
        "amountInvested": amountInvested,
        "priceAtBuy": priceAtBuy,
        "quantityBought": quantityBought,
        "date": date
    }
    
    data.append(new_tacker)
    save_data(data)
    print(f"✅ Tracker berhasil ditambahkan dengan ID: {id}")

def read_tracker():
    """Menampilkan semua tracker dalam bentuk tabel"""
    clear_terminal()
    data = load_data()
    
    if not data:
        print("\nTidak ada data tracker.")
        return
    
    print("\n" + "="*90)
    print("📋 DAFTAR CRYPTO DCA TRACKER")
    print("="*90)
    
    # Header tabel
    print(f"{'ID':<8} {'Coin':<12} {'Currency':<10} {'Amount':<12} {'Price':<15} {'Quantity':<15} {'Date':<12}")
    print("-" * 90)
    
    # Data tabel
    for tracker in data:
        print(f"{tracker['id']:<8} "
              f"{tracker['coin']:<12} "
              f"{tracker['currency'].upper():<10} "
              f"{tracker['amountInvested']:<12.2f} "
              f"{tracker['priceAtBuy']:<15.2f} "
              f"{tracker['quantityBought']:<15.8f} "
              f"{tracker['date']:<12}")
    
    # Total summary
    print("=" * 90)
    total_invested = sum(t['amountInvested'] for t in data)
    total_coins = len(set(t['coin'] for t in data))
    print(f"📊 Total: {len(data)} transaksi | Total Investasi: {total_invested:,.2f} | Jumlah Coin: {total_coins}")

def update_tracker():
    """Update tracker - hanya field tertentu"""
    clear_terminal()
    
    data = load_data()
    if not data:
        print("Tidak ada data tracker.")
        return
    
    # 1. Tampilkan semua tracker
    read_tracker()
    
    # 2. Input ID (bisa kosong untuk keluar)
    id_input = input("\n🔢 Masukkan ID tracker (kosong untuk batal): ").strip()
    if id_input == "":
        print("Update dibatalkan.")
        return
    
    # 3. Cari tracker
    try:
        tracker_id = int(id_input)
    except:
        print("❌ ID harus angka")
        return
    
    tracker = None
    for t in data:
        if t['id'] == tracker_id:
            tracker = t
            break
    
    if not tracker:
        print(f"❌ Tracker ID {tracker_id} tidak ditemukan")
        return
    
    # 4. Tampilkan data saat ini
    clear_terminal()
    print(f"\nUPDATE TRACKER ID: {tracker_id}")
    print("="*40)
    print(f"Coin: {tracker['coin']}")
    print(f"Currency: {tracker['currency'].upper()}")
    print(f"Amount: {tracker['amountInvested']}")
    print(f"Date: {tracker['date']}")
    print(f"Price: {tracker['priceAtBuy']}")
    print(f"Quantity: {tracker['quantityBought']}")
    print("="*40)
    
    # 5. Pilih field yang diupdate
    print("\nPilih field yang akan diupdate:")
    print("1. Jumlah Investasi (Amount)")
    print("2. Currency")
    print("3. Coin")
    print("4. Tanggal (Date)")
    print("5. Batal")
    
    choice = input("Pilihan (1-3): ").strip()
    
    if choice == "1":
        # Update amount
        try:
            new_amount = input_float("Jumlah investasi baru: ", "Jumlah harus angka!")
            if new_amount <= 0:
                print("❌ Amount harus > 0")
            else:
                # Hitung quantity baru dengan harga tetap
                new_quantity = new_amount / tracker['priceAtBuy']
                tracker['amountInvested'] = new_amount
                tracker['quantityBought'] = new_quantity
                save_data(data)
                print(f"✅ Amount diupdate: {new_amount}")
        except:
            print("❌ Input tidak valid")
            
    elif choice == "2":
        currencies = ("usd", "jpy", "eur", "idr")
        new_currency = input("Currency baru (usd/jpy/eur/idr): ").strip().lower()

        if new_currency not in currencies:
            print("❌ Currency tidak valid")
            return

        # ambil harga coin di currency baru (tanggal lama)
        new_price = get_price(
            tracker["coin"],
            new_currency,
            tracker["date"]
        )
        
        print(new_price)

        # konversi otomatis berdasarkan quantity
        new_amount = tracker["quantityBought"] * new_price

        tracker["currency"] = new_currency
        tracker["amountInvested"] = new_amount
        tracker["priceAtBuy"] = new_price

        save_data(data)
        print(f"✅ Currency berhasil diupdate ke {new_currency.upper()}")
        
    elif choice == "3":
        coins = {
            "1": "bitcoin",
            "2": "ethereum",
            "3": "solana",
            "4": "dogecoin"
        }

        print("Pilih coin baru:")
        print("1. Bitcoin")
        print("2. Ethereum")
        print("3. Solana")
        print("4. Dogecoin")

        pick = input("Pilihan (1-4): ").strip()
        if pick not in coins:
            print("❌ Coin tidak valid")
            return

        new_coin = coins[pick]
        new_amount = input_float("Jumlah investasi baru: ")

        new_price = get_price(
            new_coin,
            tracker["currency"],
            tracker["date"]
        )

        tracker["coin"] = new_coin
        tracker["amountInvested"] = new_amount
        tracker["priceAtBuy"] = new_price
        tracker["quantityBought"] = new_amount / new_price

        save_data(data)
        print("✅ Coin & amount berhasil diupdate")

    
    elif choice == "4":
        # Update date
        new_date = input("Tanggal baru (YYYY-MM-DD): ").strip()
        
        if new_date:
            try:
                # Validasi format
                datetime.strptime(new_date, "%Y-%m-%d")
                
                # Ambil harga baru untuk tanggal itu
                new_price = get_price(tracker['coin'], tracker['currency'], new_date)
                
                # Hitung quantity baru dengan harga baru
                new_quantity = tracker['amountInvested'] / new_price
                
                # Update
                tracker['date'] = new_date
                tracker['priceAtBuy'] = new_price
                tracker['quantityBought'] = new_quantity
                
                save_data(data)
                print(f"✅ Date diupdate: {new_date}")
                print(f"   Price baru: {new_price}")
                
            except ValueError as e:
                print(f"❌ {e}")
    
    elif choice == "5":
        print("Update dibatalkan")
    
    else:
        print("❌ Pilihan tidak valid")

def delete_tracker():
    clear_terminal()
    data = load_data()
    
    if not data:
        print("📭 Tidak ada data tracker.")
        return
        
    read_tracker()
    
    try:
        pilih_tracker = input_int("\nMasukkan ID tracker: ", "ID harus angka!")
    except:
        print("❌ Input tidak valid")
        return
    
    for i, tracker in enumerate(data):
        if tracker["id"] == pilih_tracker:
            del data[i]
            save_data(data)
            print("✅ Tracker berhasil dihapus")
            return
    
    print("❌ Tracker tidak ditemukan")

def sorting_tracker():
    clear_terminal()
    data = load_data()
    
    if not data:
        print("📭 Tidak ada data untuk di-sort")
        return
    
    print("Sorting/Urutkan tracker:")
    print("1. Berdasarkan jumlah investasi")
    print("2. Berdasarkan coin")
    
    try:
        sorting = input_int("Masukkan pilihan (1-2): ", "Pilihan harus angka 1 atau 2!")
    except:
        print("❌ Input tidak valid")
        return
    
    if sorting == 1:  # Jumlah investasi
        print("\nUrutkan jumlah investasi:")
        print("1. Terkecil → Terbesar")
        print("2. Terbesar → Terkecil")
        
        try:
            pilihan = input_int("Masukkan pilihan (1-2): ", "Pilihan harus angka 1 atau 2!")
        except:
            print("❌ Input tidak valid")
            return
            
        if pilihan == 1:
            sorted_data = sorted(data, key=lambda x: x['amountInvested'])
        elif pilihan == 2:
            sorted_data = sorted(data, key=lambda x: x['amountInvested'], reverse=True)
        else:
            print("❌ Pilihan tidak valid")
            return
            
    elif sorting == 2:  # Coin
        sorted_data = sorted(data, key=lambda x: x['coin'])
    else:
        print("❌ Pilihan tidak valid")
        return
    
    # Tampilkan hasil
    print("\n" + "="*90)
    print("📊 HASIL SORTING")
    print("="*90)
    
    for tracker in sorted_data:
        print(f"{tracker['id']:<6} {tracker['coin']:<10} {tracker['currency']} {tracker['amountInvested']:<10.2f} {tracker['date']:<12}")

def search_tracker():
    clear_terminal()
    data = load_data()
    
    if not data:
        print("📭 Tidak ada data")
        return
    
    print("🔍 Cari tracker:")
    print("1. Berdasarkan ID")
    print("2. Berdasarkan jumlah investasi")
    
    try:
        search_type = input_int("Pilihan (1-2): ", "Pilihan harus angka 1 atau 2!")
    except:
        print("❌ Input tidak valid")
        return
    
    if search_type == 1:
        # Search by ID
        try:
            search_id = input_int("Masukkan ID tracker: ", "ID harus angka!")
        except:
            print("❌ Input tidak valid")
            return
        
        found = False
        print("\n" + "="*90)
        print("🔍 HASIL PENCARIAN (Berdasarkan ID)")
        print("="*90)
        
        for tracker in data:
            if tracker['id'] == search_id:
                print(f"{tracker['id']:<6} {tracker['coin']:<10} ${tracker['amountInvested']:<10.2f} {tracker['date']:<12}")
                found = True
                break
        
        if not found:
            print(f"❌ ID {search_id} tidak ditemukan")
    
    elif search_type == 2:
        # Search by amount invested
        try:
            search_amount = input_float("Masukkan jumlah investasi: ", "Jumlah harus angka!")
        except:
            print("❌ Input tidak valid")
            return
        
        currency = input("Masukkan currency (usd/jpy/eur/idr): ").lower()
        
        results = []
        for tracker in data:
            if (tracker['amountInvested'] == search_amount and 
                tracker['currency'] == currency):
                results.append(tracker)
        
        print(f"\n" + "="*90)
        print(f"🔍 HASIL PENCARIAN: ${search_amount} {currency.upper()}")
        print("="*90)
        
        if results:
            for tracker in results:
                print(f"{tracker['id']:<6} {tracker['coin']:<10} ${tracker['amountInvested']:<10.2f} {tracker['date']:<12}")
        else:
            print(f"❌ Tidak ditemukan dengan jumlah ${search_amount} {currency.upper()}")
    
    else:
        print("❌ Pilihan tidak valid")

def clear_terminal():
    """Membersihkan layar terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')

def main_menu():
    while True:
        clear_terminal()
        print("\n" + "="*50)
        print("💰 CRYPTO DCA TRACKER CLI")
        print("="*50)
        print("1. Tambah Tracker Baru")
        print("2. Lihat Semua Tracker")
        print("3. Cari Tracker")
        print("4. Urutkan Tracker")
        print("5. Update Tracker")
        print("6. Hapus Tracker")
        print("7. Keluar")
        print("="*50)
        
        try:
            choice = input("Pilih menu (1-7): ").strip()  # Kembali ke input biasa
        except:
            print("❌ Input tidak valid")
            input("Tekan Enter untuk melanjutkan...")
            continue
        
        if choice == "1":
            add_tracker()
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "2":
            read_tracker()
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "3":
            search_tracker()
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "4":
            sorting_tracker()
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "5":
            update_tracker()
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "6":
            delete_tracker()
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "7":
            clear_terminal()
            print("\nTerima kasih telah menggunakan Crypto DCA Tracker!")
            break
        else:
            print("❌ Pilihan tidak valid.")
            input("Tekan Enter untuk melanjutkan...")

if __name__ == "__main__":
    main_menu()