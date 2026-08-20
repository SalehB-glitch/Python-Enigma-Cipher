for i in range(0, max(ord('9'), ord('z'), ord('Z'))+1):
    if chr(i).isalpha() or chr(i).isdigit():
         print(f"The ASCII number {i} represent the char '{chr(i)}'")