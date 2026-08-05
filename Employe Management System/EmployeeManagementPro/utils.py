import re


def get_valid_string(prompt, required=True):
    """Takes string input from user. Keeps asking until a non-empty value is given."""
    while True:
        value = input(prompt).strip()
        if required and not value:
            print("Error: This field cannot be empty.")
        else:
            return value


def get_valid_email(prompt):
    """Takes email input and validates the format using regex."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    while True:
        email = get_valid_string(prompt)
        if re.match(pattern, email):
            return email
        print("Error: Invalid email format. Try again.")


def get_valid_integer(prompt, min_val=None, max_val=None):
    """Takes integer input with optional min/max range validation."""
    while True:
        value = get_valid_string(prompt)
        try:
            num = int(value)
            if min_val is not None and num < min_val:
                print(f"Error: Value must be at least {min_val}.")
            elif max_val is not None and num > max_val:
                print(f"Error: Value must be at most {max_val}.")
            else:
                return num
        except ValueError:
            print("Error: Please enter a valid integer.")


def get_valid_float(prompt, min_val=None):
    """Takes float input with optional minimum value validation."""
    while True:
        value = get_valid_string(prompt)
        try:
            num = float(value)
            if min_val is not None and num < min_val:
                print(f"Error: Value must be at least {min_val}.")
            else:
                return num
        except ValueError:
            print("Error: Please enter a valid number.")


def confirm_action(prompt):
    """Asks a yes/no question. Returns True for yes, False for no."""
    while True:
        choice = get_valid_string(prompt).lower()
        if choice in ['y', 'yes']:
            return True
        elif choice in ['n', 'no']:
            return False
        print("Please enter 'y' or 'n'.")
