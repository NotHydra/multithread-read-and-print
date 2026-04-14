import threading
import queue
import time


def reader_thread(
    file_name: str,
    start_line: int,
    end_line: int,
    data_queue: queue.Queue,
    thread_id: int,
) -> None:
    """Thread untuk membaca sebagian data dari file (berdasarkan rentang baris)."""

    print(
        f"[Reader-{thread_id}] Mulai membaca baris {start_line}-{end_line} dari file: {file_name}"
    )
    try:
        with open(file_name, "r") as f:
            for line_num, line in enumerate(f, 1):
                if line_num < start_line:
                    continue

                if line_num > end_line:
                    break

                data_queue.put((line_num, line.strip(), thread_id))

                time.sleep(0.1) # Simulasi proses baca lambat (I/O latency)

    except FileNotFoundError:
        data_queue.put((0, f"ERROR: File '{file_name}' tidak ditemukan", thread_id))

    finally:
        print(f"[Reader-{thread_id}] Selesai membaca baris {start_line}-{end_line}.")


def printer_thread(data_queue: queue.Queue, total_readers: int) -> None:
    """Thread untuk menampilkan data ke layar, mengumpulkan lalu mencetak terurut."""

    print("[Printer] Menunggu data dari semua reader thread...")
    print()

    collected: list[tuple[int, str, int]] = []
    finished_readers = 0

    while finished_readers < total_readers:
        data = data_queue.get()
        if data is None: # Terima sinyal sentinel dari satu reader
            finished_readers += 1

            continue

        collected.append(data)

    # Urutkan berdasarkan nomor baris agar output konsisten
    collected.sort(key=lambda x: x[0])

    for line_num, content, thread_id in collected:
        print(f"[Printer] Baris {line_num:>3} (Reader-{thread_id}): {content}")

    print()
    print("[Printer] Selesai menampilkan semua data.")
    print()


if __name__ == "__main__":
    file_name = "data_sample.txt"
    readers_amount = 4 # Jumlah reader thread

    # --- Buat file sampel ---
    print("=" * 60)
    print("PROGRAM MULTITHREAD (MULTIPLE READERS & PRINTER)")
    print("=" * 60)
    print()

    total_lines = 20

    print(f"Membuat file sampel '{file_name}' ({total_lines} baris)...")

    with open(file_name, "w") as f:
        for i in range(1, total_lines + 1):
            f.write(f"Baris data ke-{i}: informasi penting #{i}\n")

    print(f"File '{file_name}' berhasil dibuat ({total_lines} baris).")
    print()

    # --- Hitung rentang baris untuk setiap reader thread ---
    lines_per_reader = total_lines // readers_amount
    ranges: list[tuple[int, int]] = []

    for i in range(readers_amount):
        start = i * lines_per_reader + 1
        end = (i + 1) * lines_per_reader if i < readers_amount - 1 else total_lines

        ranges.append((start, end))

    print(f"File dibagi menjadi {readers_amount} bagian:")
    for idx, (start, end) in enumerate(ranges, 1):
        print(f"Reader-{idx}: baris {start}-{end}")

    print()

    # --- Inisialisasi queue dan thread ---
    data_queue: queue.Queue = queue.Queue()

    reader_threads = [
        threading.Thread(
            target=reader_thread,
            args=(file_name, start, end, data_queue, idx),
            name=f"ReaderThread-{idx}",
        )
        for idx, (start, end) in enumerate(ranges, 1)
    ]

    thread_printer = threading.Thread(
        target=printer_thread,
        args=(data_queue, readers_amount),
        name="PrinterThread",
    )

    # --- Jalankan semua thread ---
    start_time = time.time()

    for reader_thread_item in reader_threads:
        reader_thread_item.start()

    thread_printer.start()

    # Tunggu semua reader selesai, lalu kirim sentinel masing-masing
    for reader_thread_item in reader_threads:
        reader_thread_item.join()
        data_queue.put(None) # Sinyal sentinel per reader

    thread_printer.join()

    elapsed = time.time() - start_time

    print(f"Total waktu eksekusi: {elapsed:.3f} detik")
    print()
    print("=" * 60)
