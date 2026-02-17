import sys
import os
import tempfile
import heapq
import ipaddress

# Размер блока для обработки (можно менять при необходимости)
CHUNK_SIZE = 200_000


def canonical_ipv6(address: str) -> str:
    """
    Приведение IPv6 к канонической форме:
    8 групп по 4 шестнадцатеричные цифры в нижнем регистре.
    """
    return ipaddress.IPv6Address(address.strip()).exploded.lower()


def write_chunk(chunk):
    temp = tempfile.NamedTemporaryFile(delete=False, mode='w', encoding='utf-8')
    for addr in chunk:
        temp.write(addr + '\n')
    temp.close()
    return temp.name


def split_and_sort(input_path: str):
    """
    Читает входной файл блоками, сортирует каждый блок
    и сохраняет во временные файлы.
    """
    temp_files = []
    chunk = []

    with open(input_path, 'r', encoding='utf-8') as infile:
        for line in infile:
            chunk.append(canonical_ipv6(line))

            if len(chunk) >= CHUNK_SIZE:
                chunk.sort()
                temp_file = write_chunk(chunk)
                temp_files.append(temp_file)
                chunk = []

        if chunk:
            chunk.sort()
            temp_file = write_chunk(chunk)
            temp_files.append(temp_file)

    return temp_files


def merge_and_count(temp_files, output_path):
    """
    Выполняет k-way merge отсортированных файлов
    и считает количество уникальных IPv6-адресов.
    """
    files = [open(f, 'r', encoding='utf-8') for f in temp_files]
    iterators = [map(str.strip, f) for f in files]

    merged = heapq.merge(*iterators)

    unique_count = 0
    prev = None

    for addr in merged:
        if addr != prev:
            unique_count += 1
            prev = addr

    for f in files:
        f.close()

    for f in temp_files:
        os.remove(f)

    with open(output_path, 'w', encoding='utf-8') as outfile:
        outfile.write(str(unique_count))


def count_unique_ipv6_external(input_path: str, output_path: str):
    temp_files = split_and_sort(input_path)
    merge_and_count(temp_files, output_path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python ipv6_external_counter.py input.txt output.txt")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    count_unique_ipv6_external(input_file, output_file)
