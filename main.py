from PySide6 import QtCore, QtWidgets, QtGui
from deep_translator import GoogleTranslator
import asyncio
from qasync import QEventLoop, asyncSlot
import os


os.environ["QT_QPA_PLATFORMTHEME"] = "gtk3"


class MyWidget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        base_title = "Переводчик"
        self.setWindowTitle(base_title)
        self.text = QtWidgets.QLabel(
            f"<b>{base_title}</b>", alignment=QtCore.Qt.AlignCenter)
        size_text = 16

        self.textedit_ru = QtWidgets.QTextEdit()
        self.textedit_ru.setFont(
            QtGui.QFont(self.textedit_ru.font().family(), size_text))
        self.textedit_ru.setPlaceholderText(
            'Введите русский текст для перевода...')
        button_clear_ru = QtWidgets.QPushButton("Очистить")
        button_v_ru = QtWidgets.QPushButton("Вставить из буфера")

        self.textedit_en = QtWidgets.QTextEdit()
        self.textedit_en.setFont(
            QtGui.QFont(self.textedit_en.font().family(), size_text))
        self.textedit_en.setPlaceholderText(
            'Введите английский текст для перевода...')
        button_clear_en = QtWidgets.QPushButton("Очистить")
        button_v_en = QtWidgets.QPushButton("Вставить из буфера")

        self.text_info = QtWidgets.QLabel(alignment=QtCore.Qt.AlignCenter)
        self.button = QtWidgets.QPushButton("Перевести")
        self.button_clear = QtWidgets.QPushButton("Очистить все")
        self.button_exit = QtWidgets.QPushButton("Закрыть")

        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.addWidget(self.text)

        self.layout.addWidget(self.textedit_ru)
        buttons_ru = QtWidgets.QHBoxLayout()
        buttons_ru.addStretch()
        buttons_ru.addWidget(button_v_ru)
        buttons_ru.addWidget(button_clear_ru)
        self.layout.addLayout(buttons_ru)

        self.layout.addWidget(self.textedit_en)
        buttons_en = QtWidgets.QHBoxLayout()
        buttons_en.addStretch()
        buttons_en.addWidget(button_v_en)
        buttons_en.addWidget(button_clear_en)
        self.layout.addLayout(buttons_en)

        self.layout.addWidget(self.text_info)

        self.buttons_layout = QtWidgets.QHBoxLayout()
        self.buttons_layout.addWidget(self.button)
        self.buttons_layout.addWidget(self.button_clear)

        self.layout.addLayout(self.buttons_layout)
        self.layout.addWidget(self.button_exit)

        self.button.clicked.connect(self.magic)
        self.button_clear.clicked.connect(self.clear_text)
        self.button_exit.clicked.connect(self.exit)

        button_clear_ru.clicked.connect(
            lambda x: (
                self.textedit_ru.clear(),
                self.textedit_ru.setStyleSheet("")))
        button_clear_en.clicked.connect(
            lambda x: (
                self.textedit_en.clear(),
                self.textedit_en.setStyleSheet("")))
        button_v_ru.clicked.connect(
            lambda: self.textedit_ru.setText(
                QtWidgets.QApplication.clipboard().text()))
        button_v_en.clicked.connect(
            lambda: self.textedit_en.setText(
                QtWidgets.QApplication.clipboard().text()))

    @asyncSlot()
    async def magic(self):
        """Обработка введеных данных"""
        text_ru = self.textedit_ru.toPlainText().strip()
        text_en = self.textedit_en.toPlainText().strip()
        self.button.setEnabled(False)

        try:
            if text_ru and text_en:
                self.text_info.setText(
                    '<font color=red>Введите текст только в одно из полей</font>')
            elif len(text_ru) > 4000 or len(text_en) > 4000:
                self.text_info.setText(
                    '<font color=red>Текст слишком длинный, '
                    'не более 4000 символов. '
                    f'Сейчас: {len(text_en) or len(text_ru)}</font>')
            elif text_ru:
                self.text_info.setText('Перевод с ru на en')
                self.textedit_en.setText(
                    await asyncio.to_thread(translation, text_ru, 'ru'))
                self.textedit_en.setStyleSheet(
                    "QTextEdit { border: 2px solid #2ecc71; border-radius: 4px; }")
                self.textedit_ru.setStyleSheet("")
            elif text_en:
                self.text_info.setText('Перевод с en на ru')
                self.textedit_ru.setText(
                    await asyncio.to_thread(translation, text_en, 'en'))
                self.textedit_ru.setStyleSheet(
                    "QTextEdit { border: 2px solid #2ecc71; border-radius: 4px; }")
                self.textedit_en.setStyleSheet("")
            else:
                self.text_info.setText(
                    '<font color=red>Введите текст для перевода</font>')
        except Exception as e:
            self.text_info.setText(
                f'<font color=red>Ошибка сети: {str(e)}</font>')
        finally:
            self.button.setEnabled(True)

    @QtCore.Slot()
    def clear_text(self):
        """Очистака полей"""
        self.textedit_ru.clear()
        self.textedit_en.clear()
        self.text_info.clear()
        # Сбрасываем стили рамок к системным (по умолчанию)
        self.textedit_ru.setStyleSheet("")
        self.textedit_en.setStyleSheet("")

    @QtCore.Slot()
    def exit(self):
        """Выход"""
        self.close()


def translation(text, language='ru'):
    """Перевод текста"""
    if language == 'en':
        params = {'source': 'en', 'target': 'ru'}
    else:
        params = {'source': 'ru', 'target': 'en'}
    return GoogleTranslator(**params).translate(text)


if __name__ == "__main__":
    app = QtWidgets.QApplication([])

    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    widget = MyWidget()
    widget.resize(800, 600)
    widget.show()
    with loop:
        loop.run_forever()
