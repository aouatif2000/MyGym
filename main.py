import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from database import init_db
from login_window import LoginWindow
from main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))

    # Initialize DB
    init_db()

    # State
    login_win = None
    main_win = None

    def show_login():
        nonlocal login_win, main_win
        if main_win:
            main_win.close()
            main_win = None
        login_win = LoginWindow()
        login_win.login_success.connect(show_main)
        login_win.show()

    def show_main(user):
        nonlocal login_win, main_win
        if login_win:
            login_win.close()
            login_win = None
        main_win = MainWindow(user)
        main_win.logout_signal.connect(show_login)
        main_win.showMaximized()

    show_login()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
