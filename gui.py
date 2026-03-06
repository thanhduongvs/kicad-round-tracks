# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'gui.ui'
##
## Created by: Qt User Interface Compiler version 6.10.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QCheckBox, QGridLayout, QHeaderView,
    QLabel, QLayout, QMainWindow, QMenuBar,
    QPushButton, QSizePolicy, QStatusBar, QTableView,
    QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(436, 398)
        icon = QIcon()
        icon.addFile(u"icon.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        MainWindow.setWindowIcon(icon)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.gridLayout_9 = QGridLayout(self.centralwidget)
        self.gridLayout_9.setObjectName(u"gridLayout_9")
        self.gridLayout_8 = QGridLayout()
        self.gridLayout_8.setObjectName(u"gridLayout_8")
        self.gridLayout_8.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.gridLayout_6 = QGridLayout()
        self.gridLayout_6.setObjectName(u"gridLayout_6")
        self.buttonClose = QPushButton(self.centralwidget)
        self.buttonClose.setObjectName(u"buttonClose")

        self.gridLayout_6.addWidget(self.buttonClose, 1, 0, 1, 1)

        self.buttonRun = QPushButton(self.centralwidget)
        self.buttonRun.setObjectName(u"buttonRun")

        self.gridLayout_6.addWidget(self.buttonRun, 1, 2, 1, 1)

        self.buttonUnround = QPushButton(self.centralwidget)
        self.buttonUnround.setObjectName(u"buttonUnround")

        self.gridLayout_6.addWidget(self.buttonUnround, 1, 1, 1, 1)

        self.checkCreate = QCheckBox(self.centralwidget)
        self.checkCreate.setObjectName(u"checkCreate")

        self.gridLayout_6.addWidget(self.checkCreate, 0, 0, 1, 1)

        self.checkNative = QCheckBox(self.centralwidget)
        self.checkNative.setObjectName(u"checkNative")

        self.gridLayout_6.addWidget(self.checkNative, 0, 1, 1, 1)

        self.checkIgnore = QCheckBox(self.centralwidget)
        self.checkIgnore.setObjectName(u"checkIgnore")

        self.gridLayout_6.addWidget(self.checkIgnore, 0, 2, 1, 1)


        self.gridLayout_8.addLayout(self.gridLayout_6, 2, 0, 1, 1)

        self.tableView = QTableView(self.centralwidget)
        self.tableView.setObjectName(u"tableView")

        self.gridLayout_8.addWidget(self.tableView, 1, 0, 1, 1)

        self.label = QLabel(self.centralwidget)
        self.label.setObjectName(u"label")

        self.gridLayout_8.addWidget(self.label, 0, 0, 1, 1)


        self.gridLayout_9.addLayout(self.gridLayout_8, 0, 0, 1, 1)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 436, 23))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Component Position", None))
        self.buttonClose.setText(QCoreApplication.translate("MainWindow", u"Close", None))
        self.buttonRun.setText(QCoreApplication.translate("MainWindow", u"Run", None))
        self.buttonUnround.setText(QCoreApplication.translate("MainWindow", u"Unround", None))
        self.checkCreate.setText(QCoreApplication.translate("MainWindow", u"create a new file", None))
        self.checkNative.setText(QCoreApplication.translate("MainWindow", u"use native fillets", None))
        self.checkIgnore.setText(QCoreApplication.translate("MainWindow", u"ignore junctions", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Always run DRC after rounding!", None))
    # retranslateUi

