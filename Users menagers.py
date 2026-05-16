import subprocess

choice = 0
login = False
current_user = None

def get_os_users():
    result = subprocess.run(
        ["net", "user"],
        capture_output=True, text=True
    )
    lines = result.stdout.splitlines()
    users = []
    capture = False
    for line in lines:
        if "---" in line:
            capture = not capture
            continue
        if capture and line.strip():
            users.extend(line.split())
    return users

def create_os_user(name, password):
    try:
        result = subprocess.run(
            ["net", "user", name, password, "/add"],
            check=True, capture_output=True, text=True
        )
        print(f"Output: {result.stdout}")
        print(f"OS user '{name}' created successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Failed to create OS user. Error:\n{e.stderr}")
        return False

def delete_os_user(name):
    try:
        result = subprocess.run(
            ["net", "user", name, "/delete"],
            check=True, capture_output=True, text=True
        )
        print(f"OS user '{name}' deleted successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Failed to delete OS user. Error:\n{e.stderr}")
        return False

def login_os_user(name, password):
    ps_verify = f"""
    Add-Type -AssemblyName System.DirectoryServices.AccountManagement
    $ct = [System.DirectoryServices.AccountManagement.ContextType]::Machine
    $pc = New-Object System.DirectoryServices.AccountManagement.PrincipalContext($ct)
    $pc.ValidateCredentials('{name}', '{password}')
    """
    verify = subprocess.run(
        ["powershell", "-Command", ps_verify],
        capture_output=True, text=True
    )
    if "False" in verify.stdout:
        print("Wrong password.")
        return False

    print(f"Credentials verified for '{name}'! Locking screen so you can switch users...")
    subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
    return True

print("Choose an option from:\n0.Print options\n1.Add user\n2.Delete user\n3.List users\n4.Login\n5.Exit")

while choice != 5:
    choice = int(input("Enter your choice: "))

    if choice == 0:
        print("Choose an option from:\n0.Print options\n1.Add user\n2.Delete user\n3.List users\n4.Login\n5.Exit")

    elif choice == 1:
        name = input("Enter user's name: ")
        password = input("Enter user's password: ")
        if name in get_os_users():
            print(f"User '{name}' already exists.")
        else:
            create_os_user(name, password)

    elif choice == 2:
        name_delete = input("Enter user's name to delete: ")
        if name_delete not in get_os_users():
            print(f"User '{name_delete}' does not exist.")
        else:
            delete_os_user(name_delete)

    elif choice == 3:
        users = get_os_users()
        if users:
            print("Users on this PC:")
            for user in users:
                print(f"  - {user}")
        else:
            print("No users found.")

    elif choice == 4:
        name_to_login = input("Enter user's name to login: ")
        password_to_login = input("Enter user's password: ")
        if name_to_login not in get_os_users():
            print("Username not found.")
        else:
            login_os_user(name_to_login, password_to_login)