import getpass
from model import PasswordManager

print("======PASSWORD MANAGER======")

if __name__ == "__main__":

    pm = PasswordManager()

    print("1. Register")
    print("2. Login")

    choice = input("Choose option: ")

    # REGISTER
    if choice == "1":

        if pm.get_userdata():

            if pm.check_strength():

                pm.save_user()

    # LOGIN
    elif choice == "2":

        pm.user_name = input("Enter username: ")

        entered_password = getpass.getpass("Enter password: ")

        if pm.verify_password(entered_password):

            while True:

                print("\n1. Save Password")
                print("2. View Passwords")
                print("3. Exit")

                option = input("Choose option: ")

                # SAVE PASSWORD
                if option == "1":

                    website = input("Website: ")
                    account_username = input("Account username: ")

                    website_password = getpass.getpass(
                        "Website password: "
                    )

                    pm.save_password_entry(
                        website,
                        account_username,
                        website_password
                    )

                # VIEW PASSWORDS
                elif option == "2":

                    entries = pm.get_saved_passwords()

                    print("\nSaved Password Entries:")

                    for entry in entries:

                        print(f"""
Website: {entry[0]}
Username: {entry[1]}
Password: {entry[2]}
""")

                elif option == "3":
                    break

                else:
                    print("Invalid option.")

    else:
        print("Invalid option.")