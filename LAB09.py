import json
import os
import random
import re

HOW_MANY_BOOK = 3
LINE = 128
PAGE = 64

pages = {}
page_number = 0
line_window = {}
line_number = 0
char_window = []

def clean_line(line):
    line = line.replace("-", " ")
    return " ".join(line.split()) + " "

def process_char(char):
    char_window.append(char)
    if len(char_window) == LINE:
        add_line()


def add_line():
    global line_number

    line_number += 1
    line = "".join(char_window)
    process_page(line, line_number)
    char_window.clear()


def process_page(line, line_num):
    line_window[line_num] = line
    if len(line_window) == PAGE:
        add_page()


def add_page():
    global line_number, page_number

    page_number += 1
    pages[page_number] = dict(line_window)
    line_window.clear()
    line_number = 0

def read_book(file_path):
    with open(file_path, "r", encoding="utf-8-sig") as book_file:
        for raw_line in book_file:
            line = clean_line(raw_line)
            if line.strip():
                for char in line:
                    process_char(char)
    if char_window:
        add_line()
    if line_window:
        add_page()

def process_books(*paths):
    for path in paths:
        read_book(path)



#process_books(
    #"books/anna_karenina.txt",
    #"books/great_gatsby.txt",
    #"books/pride&prejudice.txt",)

def generate_code_book():
    code_book = {}

    for page, lines in pages.items():
        for line_num, line in lines.items():
            for position, char in enumerate(line):
                reference = f"{page}-{line_num}-{position}"

                if char not in code_book:
                    code_book[char] = []
                code_book[char].append(reference)
    return code_book

def save(file_path, data):
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file)


def load(file_path, *key_books, reverse=False):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    process_books(*key_books)

    if reverse:
        save(file_path, pages)
        return pages

    code_book = generate_code_book()
    save(file_path, code_book)
    return code_book

def encrypt(code_book, message):
    cipher_parts = []

    for char in message:
        references = code_book[char]
        index = random.randrange(len(references))
        cipher_parts.append(references.pop(index))

    return " ".join(cipher_parts)

def decrypt(reverse_code_book, ciphertext):
    plaintext = []

    references = re.findall(r"\d+-\d+-\d+", ciphertext)
    for reference in references:
        page, line, position = reference.split("-")

        page_data = reverse_code_book.get(page)
        if page_data is None:
            page_data = reverse_code_book.get(int(page))

        line_data = page_data.get(line)
        if line_data is None:
            line_data = page_data.get(int(line))

        plaintext.append(line_data[int(position)])

    return "".join(plaintext)

def main_menu():
    print("""
1) Encrypt
2) Decrypt
3) Quit
""")
    return input("Make a selection [1, 2, 3]: ").strip()


def main():
    key_books = (
        "books/anna_karenina.txt",
        "books/great_gatsby.txt",
        "books/pride&prejudice.txt",
    )

    code_book_path = "code_books/otp_codebook.json"
    reverse_code_book_path = "code_books/otp_pages.json"

    code_book = load(code_book_path, *key_books)
    reverse_code_book = load(
        reverse_code_book_path,
        *key_books,
        reverse=True,
    )

    while True:
        choice = main_menu()

        if choice == "1":
            message = input("Enter a message to encrypt: ")
            print("Ciphertext:", encrypt(code_book, message))
        elif choice == "2":
            ciphertext = input("Enter ciphertext to decrypt: ")
            print("Plaintext:", decrypt(reverse_code_book, ciphertext))
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Please choose 1, 2, or 3.")

if __name__ == "__main__":
    main()
code_book = generate_code_book()
#print(f"Characters in codebook: {len(code_book)}")
#print(f"References for 'e': {len(code_book.get('e', []))}")
#print(f"Pages created: {len(pages)}")