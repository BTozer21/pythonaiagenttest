from functions.get_files_content import get_file_content

def main():
    result = get_file_content('calculator', 'lorem.txt')
    expected_suffix = f'[...File "lorem.txt" truncated at 10000 characters]'
    assert result.endswith(expected_suffix)

    print(f"  {get_file_content('calculator', 'main.py')}")
    print(f"  {get_file_content('calculator', 'pkg/calculator.py')}")
    print(f"  {get_file_content('calculator', '/bin/cat')}")
    print(f"  {get_file_content('calculator', 'pkg/does_not_exist.py')}")

if __name__ == "__main__":
    main()
