import sys

def factorial(n):
    if n == 0:
        return 1
    else:
        return n * factorial(n - 1)

def main():
    if len(sys.argv) != 2:
        print("Incorrect argument - need a single argument with a value of 0 or more.")
    elif not sys.argv[1].isdigit():
        print("Incorrect argument - need a single argument with a value of 0 or more.")
    else:
        number = int(sys.argv[1])
        print(factorial(number))

if __name__ == "__main__":
    main()
    