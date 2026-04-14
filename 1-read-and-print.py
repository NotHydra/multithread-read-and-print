import threading
import queue
import time


def reader_thread(file_name: str, data_queue: queue.Queue) -> None:
    """Thread untuk membaca data dari file baris per baris."""

    print(f"[Reader] Mulai membaca file: {file_name}")
    try:
        with open(file_name, "r") as f:
            for line_num, line in enumerate(f, 1):
                data_queue.put((line_num, line.strip()))

                time.sleep(0.1) # Simulasi proses baca lambat (I/O latency)

    except FileNotFoundError:
        data_queue.put((0, f"ERROR: File '{file_name}' tidak ditemukan"))

    finally:
        data_queue.put(None) # Sinyal sentinel: pembacaan selesai

        print("[Reader] Selesai membaca file.")
        print()


def printer_thread(data_queue: queue.Queue) -> None:
    """Thread untuk menampilkan data ke layar."""

    print("[Printer] Menunggu data...")

    while True:
        data = data_queue.get()
        if data is None: # Terima sinyal sentinel
            break

        line_num, content = data

        print(f"[Printer] Baris {line_num:>3}: {content}")

    print("[Printer] Selesai menampilkan semua data.")
    print()


if __name__ == "__main__":
    filename = "data_sample.txt"

    # --- Buat file sampel ---
    print("=" * 55)
    print("PROGRAM DUA THREAD (READER & PRINTER)")
    print("=" * 55)
    print()

    print(f"Membuat file sampel '{filename}'...")

    with open(filename, "w") as f:
        for i in range(1, 11):
            f.write(f"Baris data ke-{i}: informasi penting #{i}\n")

    print(f"File '{filename}' berhasil dibuat (10 baris).")
    print()

    # --- Inisialisasi queue dan thread ---
    data_queue = queue.Queue()

    thread_reader = threading.Thread(
        target=reader_thread, args=(filename, data_queue), name="ReaderThread"
    )

    thread_printer = threading.Thread(
        target=printer_thread, args=(data_queue,), name="PrinterThread"
    )

    # --- Jalankan kedua thread ---
    start = time.time()

    thread_reader.start()
    thread_printer.start()

    thread_reader.join()
    thread_printer.join()

    elapsed = time.time() - start

    print(f"Total waktu eksekusi: {elapsed:.3f} detik")
    print()

    print("=" * 55)
