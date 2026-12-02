import asyncio, os, sys


def is_word_to_remove(line: str, words_to_remove: list):
    for item in words_to_remove:
        if item in line:
            return False
    return True

async def main():
    try:
        if len(sys.argv) != 2:
            return

        file_path_from_args = sys.argv[1]

        file_path = file_path_from_args # input("File path: ")
        remove_duplicates = True # input("Remove duplicates (Y/N): ")
        words_to_remove = ['source', 'bin', 'exit;', 'commit -m', '-D'] # input("Remove all lines that contain the line: ")
        words_to_remove_env = os.environ.get("CLEAN_WORDS")

        if words_to_remove_env:
            words_to_remove.extend(words_to_remove_env.replace(' ', '').split(','))

        with open(file_path, 'r') as file:
            content = file.readlines()

        history = list()
        for item in content:
            if is_word_to_remove(item, words_to_remove):
                if item in history:
                    del history[history.index(item)]
                history.append(item)

        with open(file_path, 'w') as file:
            file.writelines(history)

        print(f'Lines removed: {content.__len__() - history.__len__()}')

    except Exception as e:
        print(e)

if __name__ == "__main__":
    asyncio.run(main())
