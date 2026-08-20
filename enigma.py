import json
import argparse
import sys

class JSONFileException(Exception):
    pass

class Enigma:
    ALPHABET_SIZE = 26
    W1_MAX = 8

    def __init__(self, hash_map, wheels, reflector_map):
        self.hash_map = hash_map
        self.wheels = wheels.copy()
        self.reflector_map = reflector_map
        self.reverse_hash = {v: k for k, v in self.hash_map.items()}

    def encrypt(self, message):
        saved_wheels = self.wheels.copy()
        current_wheels = self.wheels.copy()
        encrypted_chars_count = 0
        encrypted_message = []

        for char in message:
            if char.islower() and char in self.hash_map:

                i = self.hash_map[char]
                W1, W2, W3 = current_wheels

                val = (2 * W1 - W2 + W3) % self.ALPHABET_SIZE
                i += val if val != 0 else 1
                i %= self.ALPHABET_SIZE
                c1 = self.reverse_hash[i]
                c2 = self.reflector_map[c1]
                i = self.hash_map[c2]

                val = (2 * W1 - W2 + W3) % self.ALPHABET_SIZE
                i -= val if val != 0 else 1
                i %= self.ALPHABET_SIZE
                c3 = self.reverse_hash[i]

                encrypted_message.append(c3)
                encrypted_chars_count += 1
            else:
                encrypted_message.append(char)

            # Advance wheels
            new_W1 = current_wheels[0] + 1
            current_wheels[0] = new_W1 if new_W1 <= self.W1_MAX else 1

            if encrypted_chars_count % 2 == 0:
                current_wheels[1] *= 2
            else:
                current_wheels[1] -= 1

            if encrypted_chars_count % 10 == 0:
                current_wheels[2] = 10
            elif encrypted_chars_count % 3 == 0 and encrypted_chars_count % 10 != 0:
                current_wheels[2] = 5
            else:
                current_wheels[2] = 0

        self.wheels = saved_wheels
        return ''.join(encrypted_message)

def load_enigma_from_path(path):
    try:
        with open(path, 'r') as f:
            config = json.load(f)
        return Enigma(config['hash_map'], config['wheels'], config['reflector_map'])
    except Exception as e:
        raise JSONFileException() from e

def main():
    # Custom parser to suppress default argparse behavior
    class CustomParser(argparse.ArgumentParser):
        def error(self, message):
            # Print ONLY the expected usage message
            print("Usage: python3 enigma.py -c <config_file> -i <input_file> -o <output_file>", file=sys.stderr)
            sys.exit(1)

    parser = CustomParser(
        usage="python3 enigma.py -c <config_file> -i <input_file> -o <output_file>",
        add_help=False
    )
    parser.add_argument('-c', '--config', required=True)
    parser.add_argument('-i', '--input', required=True)
    parser.add_argument('-o', '--output')

    try:
        args = parser.parse_args()
    except SystemExit:
        # Exit directly; the error() method already printed the message
        sys.exit(1)

    try:
        enigma = load_enigma_from_path(args.config)
        # In the main() function:
        with open(args.input, 'r') as f:
            # Do NOT strip lines—preserve empty lines as-is
            messages = [line.rstrip('\n') for line in f]  # Keep empty lines

        encrypted = [enigma.encrypt(msg) for msg in messages]

        # Write output with original line breaks
        if args.output:
            with open(args.output, 'w') as f:
                f.write('\n'.join(encrypted))
        else:
            print('\n'.join(encrypted))
    except Exception as e:
        print("The enigma script has encountered an error", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()



