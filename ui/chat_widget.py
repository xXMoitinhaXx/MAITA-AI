from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QLineEdit, QPushButton, QSizePolicy, QScrollArea,
    QLabel, QFrame
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QTextCursor
import markdown
from agent.agent import Agent


# ─── Worker thread ────────────────────────────────────────────────────────────

class StreamWorker(QThread):
    token_received = pyqtSignal(str)
    finished = pyqtSignal()
    error_occurred = pyqtSignal(str)

    def __init__(self, agent: Agent, user_input: str):
        super().__init__()
        self.agent = agent
        self.user_input = user_input
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    def run(self):
        try:
            for token in self.agent.chat_stream(self.user_input):
                if self._cancelled:
                    break
                self.token_received.emit(token)
        except Exception as e:
            if not self._cancelled:
                self.error_occurred.emit(str(e))
        finally:
            self.finished.emit()


# ─── Message bubble ───────────────────────────────────────────────────────────

class MessageBubble(QFrame):
    def __init__(self, role: str, parent=None):
        super().__init__(parent)
        self.role = role
        self._alive = True
        self._raw = ""
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        role_label = QLabel("You" if self.role == "user" else "Agent")
        role_label.setFont(QFont("Inter", 10, QFont.Weight.Bold))
        role_label.setStyleSheet(
            "color: #7C3AED;" if self.role == "user" else "color: #059669;"
        )
        layout.addWidget(role_label)

        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setFont(QFont("Monospace", 10) if self.role == "assistant" else QFont("Sans Serif", 11))
        self.text_edit.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.text_edit.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.text_edit.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.text_edit.document().contentsChanged.connect(self._adjust_height)

        bg = "#F3F0FF" if self.role == "user" else "#F0FDF4"
        self.text_edit.setStyleSheet(f"""
            QTextEdit {{
                background: {bg};
                border: none;
                border-radius: 8px;
                padding: 8px;
                color: #1F2937;
            }}
        """)
        layout.addWidget(self.text_edit)
        self.setStyleSheet("MessageBubble { background: transparent; border: none; }")

    def append_token(self, token: str):
        if not self._alive:
            return
        self._raw += token
        self._render()

    def _render(self):
        try:
            html = markdown.markdown(
                self._raw,
                extensions=["fenced_code", "tables", "nl2br"]
            )
            self.text_edit.setHtml(f"""
                <style>
                    body {{ font-family: sans-serif; font-size: 11pt; color: #1F2937; }}
                    code {{ background: #E5E7EB; color: #7C3AED; padding: 2px 5px; border-radius: 4px; font-size: 10pt; font-family: monospace; }}
                    pre  {{ background: #2D2B3D; padding: 10px; border-radius: 6px; border-left: 3px solid #7C3AED; }}
                    pre code {{ background: none; color: #F3E8FF; font-size: 10pt; }}
                    p {{ margin: 4px 0; }}
                </style>
                {html}
            """)
            self._adjust_height()
        except RuntimeError:
            self._alive = False

    def set_text(self, text: str):
        if not self._alive:
            return
        self._raw = text
        self._render()

    def _adjust_height(self):
        try:
            doc_height = int(self.text_edit.document().size().height())
            self.text_edit.setFixedHeight(max(doc_height + 20, 40))
        except RuntimeError:
            pass

    def mark_dead(self):
        self._alive = False


# ─── Chat widget ──────────────────────────────────────────────────────────────

class ChatWidget(QWidget):
    def __init__(self, agent: Agent, parent=None):
        super().__init__(parent)
        self.agent = agent
        self._worker: StreamWorker | None = None
        self._current_bubble: MessageBubble | None = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setStyleSheet("background: #FAFAFA;")

        self.messages_container = QWidget()
        self.messages_container.setStyleSheet("background: #FAFAFA;")
        self.messages_layout = QVBoxLayout(self.messages_container)
        self.messages_layout.setContentsMargins(16, 16, 16, 16)
        self.messages_layout.setSpacing(12)
        self.messages_layout.addStretch()

        self.scroll_area.setWidget(self.messages_container)
        layout.addWidget(self.scroll_area, stretch=1)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: #E5E7EB; max-height: 1px;")
        layout.addWidget(sep)

        input_widget = QWidget()
        input_widget.setStyleSheet("background: #FFFFFF;")
        input_layout = QHBoxLayout(input_widget)
        input_layout.setContentsMargins(16, 12, 16, 12)
        input_layout.setSpacing(10)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Message the agent…")
        self.input_field.setFont(QFont("Sans Serif", 12))
        self.input_field.setStyleSheet("""
            QLineEdit {
                border: 1.5px solid #D1D5DB;
                border-radius: 8px;
                padding: 10px 14px;
                background: #F9FAFB;
                color: #111827;
            }
            QLineEdit:focus {
                border-color: #7C3AED;
                background: #FFFFFF;
            }
        """)
        input_layout.addWidget(self.input_field, stretch=1)

        self.send_button = QPushButton("Send")
        self.send_button.setFont(QFont("Sans Serif", 11, QFont.Weight.Medium))
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_button.setFixedSize(80, 42)
        self.send_button.setStyleSheet("""
            QPushButton {
                background: #7C3AED;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 600;
            }
            QPushButton:hover { background: #6D28D9; }
            QPushButton:pressed { background: #5B21B6; }
            QPushButton:disabled { background: #C4B5FD; }
        """)
        self.send_button.clicked.connect(self._send_message)
        input_layout.addWidget(self.send_button)

        layout.addWidget(input_widget)

    def _send_message(self):
        text = self.input_field.text().strip()
        if not text or self._worker is not None:
            return

        self.input_field.clear()
        self.send_button.setEnabled(False)

        self._add_bubble("user", text)
        self._current_bubble = self._add_bubble("assistant", "")

        self._worker = StreamWorker(self.agent, text)
        self._worker.token_received.connect(self._on_token)
        self._worker.error_occurred.connect(self._on_error)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _add_bubble(self, role: str, text: str) -> MessageBubble:
        bubble = MessageBubble(role)
        if text:
            bubble.set_text(text)
        count = self.messages_layout.count()
        self.messages_layout.insertWidget(count - 1, bubble)
        QTimer.singleShot(50, self._scroll_to_bottom)
        return bubble

    def _on_token(self, token: str):
        if self._current_bubble:
            self._current_bubble.append_token(token)
        self._scroll_to_bottom()

    def _on_error(self, error: str):
        if self._current_bubble:
            self._current_bubble.set_text(
                f"⚠️ Erro: {error}\n\nVerifica se o Ollama está a correr: ollama serve"
            )

    def _on_finished(self):
        # Keep a reference until the thread fully stops, then release
        worker = self._worker
        self._worker = None
        self._current_bubble = None
        self.send_button.setEnabled(True)
        self.input_field.setFocus()
        if worker is not None:
            worker.wait()  # block until thread exits cleanly

    def _scroll_to_bottom(self):
        sb = self.scroll_area.verticalScrollBar()
        sb.setValue(sb.maximum())

    def clear_chat(self):
        # Cancel any active stream before destroying widgets
        if self._worker is not None:
            self._worker.cancel()
            if self._current_bubble:
                self._current_bubble.mark_dead()
            self._current_bubble = None
            # Wait briefly for the worker to notice cancellation
            self._worker.wait(500)
            self._worker = None
            self.send_button.setEnabled(True)

        while self.messages_layout.count() > 1:
            item = self.messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
